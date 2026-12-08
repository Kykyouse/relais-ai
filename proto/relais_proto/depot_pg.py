"""Adaptateur Postgres du port `Depot` (cf. depot.py).

Même contrat que `DepotMemoire`, mêmes tests : `contrat_depot.verifier()` tourne contre les
deux implémentations. Si l'un passe et l'autre pas, c'est l'adaptateur qui a tort.

Deux choix qui méritent d'être explicites :

* **Les identifiants sont générés en Python** (uuid4), pas par `default gen_random_uuid()`.
  Le domaine a besoin de l'id AVANT l'insert (`Rdv.depuis_hold(id=...)` construit l'objet,
  qui journalise sa création). Le défaut SQL reste, pour les insertions manuelles.

* **`rdvs_echus()` ne verrouille pas.** Un `FOR UPDATE SKIP LOCKED` supposerait de tenir
  une transaction ouverte pendant tout le traitement du worker, ce que le port n'exprime
  pas. Et ce n'est pas nécessaire à la correction : deux workers concurrents ne peuvent pas
  doubler un SMS (l'unicité de `cle_idempotence` est portée par la base) ni voler une
  décision à l'artisan (`Rdv.valider()` refuse un RDV échu). Au pire, deux entrées
  d'historique identiques. Le verrouillage est une optimisation à ajouter quand plusieurs
  workers tourneront pour de vrai, pas un prérequis de justesse.
"""
from __future__ import annotations

import datetime as dt
import uuid

from .depot import (Appel, CANAL_TELEPHONE, CANAUX, CodeConnexion, EvenementAgenda,
                    Introuvable, Lead, LigneAdmin, LigneArtisan, normaliser_numero)
from .messages import Brouillon, MessageSortant, StatutMessage
from .rdv import Rdv, StatutRdv, TERMINAUX

_NON_TERMINAUX = tuple(s.value for s in StatutRdv if s not in TERMINAUX)


def _json(valeur):
    """Enveloppe jsonb. Import tardif : psycopg n'est pas requis en mode mock."""
    from psycopg.types.json import Jsonb
    return Jsonb(valeur)


def options_dsn(dsn: str) -> dict:
    """Options de connexion déduites du DSN. Un pooler en mode TRANSACTION (port 6543) ne
    survit pas aux prepared statements que psycopg active de lui-même."""
    return {"prepare_threshold": None} if ":6543/" in dsn or dsn.rstrip("/").endswith(":6543") else {}


def hote_de(dsn: str) -> str:
    """`hote:port` d'un DSN, SANS aucun identifiant. Pour dire à l'opérateur sur quelle
    base il vient de tomber.

    R92 : séparer les bases dev et prod crée un piège que le repli directe → pooler rend
    silencieux. Passer `DATABASE_URL=<prod>` en ligne de commande sans passer AUSSI
    `DATABASE_URL_POOLER` laisse le pooler du `.env` — donc la DEV — dans l'environnement ;
    si la directe échoue (l'hôte Supabase est en IPv6), on bascule sur la dev en croyant
    être en prod. Le libellé « directe » ou « session pooler » ne le dit pas, l'hôte le dit.

    Fonction PURE et testée : elle est manipulée avec un DSN qui contient un mot de passe,
    et elle ne doit JAMAIS en rendre une miette — un message de diagnostic qui fuite un
    secret est pire que pas de message.
    """
    reste = dsn.split("://", 1)[-1]
    # tout ce qui précède le dernier « @ » est l'identifiant : on le jette sans le lire
    if "@" in reste:
        reste = reste.rsplit("@", 1)[1]
    return reste.split("/", 1)[0].split("?", 1)[0] or "(hôte illisible)"


def resoudre_connexion(candidats: list[tuple[str, str]], timeout: int = 8):
    """Essaie chaque `(libellé, dsn)` dans l'ordre et rend le premier qui répond, sous la
    forme `(dsn, options, libellé)`.

    **Partagé par TOUS les points d'entrée**, et c'est le point : ce repli n'existait
    d'abord que dans `run_depot_pg.py`. Le 24/08, l'hôte direct de Supabase a cessé de
    résoudre sur la machine de dév (il est en IPv6) — le lanceur de tests basculait
    tranquillement sur le pooler pendant que `worker.py` et `serveur.py` tombaient. Une
    logique de résilience qui ne vit que dans le harnais de test ne protège personne.
    """
    import psycopg
    echecs = []
    for nom, dsn in [(n, d) for n, d in candidats if d]:
        opts = options_dsn(dsn)
        try:
            psycopg.connect(dsn, connect_timeout=timeout, **opts).close()
        except Exception as exc:  # noqa: BLE001 — on veut le message tel quel
            echecs.append(f"{nom} ({type(exc).__name__})")
            continue
        return dsn, opts, (f"{nom} (après échec de {', '.join(echecs)})" if echecs else nom)
    raise RuntimeError(
        "aucune connexion Postgres ne répond. Essayés : "
        + (", ".join(echecs) or "aucun DSN fourni")
        + ". Renseigne DATABASE_URL et DATABASE_URL_POOLER (voir .env.example) — l'hôte "
          "direct de Supabase est en IPv6 et peut être injoignable selon le réseau.")


def candidats_env() -> list[tuple[str, str]]:
    """Les deux DSN attendus, dans l'ordre de préférence. Centralisé ici pour que les
    points d'entrée ne divergent pas sur les noms de variables."""
    import os
    return [("directe", os.environ.get("DATABASE_URL", "")),
            ("session pooler", os.environ.get("DATABASE_URL_POOLER", ""))]


class DepotPostgres:
    """Une connexion, autocommit, QUI SE ROUVRE quand elle est tombée (R102).

    Le 29/10, la production rendait 500 sur toute route touchant la base, depuis
    plusieurs jours, avec `psycopg.OperationalError: the connection is closed`. La
    connexion était ouverte UNE FOIS au démarrage et rien ne la rouvrait : le pooler
    Supabase ferme les sessions oisives, et trois semaines sans trafic ont suffi. À
    partir de là `self.cx.closed` reste vrai, `cursor()` lève avant même d'envoyer quoi
    que ce soit, et **le service ne peut plus guérir seul** — seul un redémarrage du
    conteneur le relevait, jusqu'à la coupure suivante.

    Ce que ce n'était PAS, et qu'il a fallu écarter : ni la base en pause (elle répondait
    depuis une machine de dév), ni des identifiants périmés. Une panne qui ressemble à
    un problème d'accès alors que c'est un problème de DURÉE DE VIE.

    La règle appliquée ici : **on rouvre toujours, on ne rejoue que les lectures.** Une
    lecture est sans effet, la rejouer ne coûte rien ; une écriture coupée en autocommit
    a pu être validée côté serveur sans que l'acquittement nous parvienne, et la rejouer
    insérerait deux fois. L'écriture échoue donc une fois et la suivante aboutit.

    Le 08/12, LE POOL EST ARRIVÉ (`psycopg_pool`). La connexion unique partagée par
    toutes les requêtes de l'API n'est plus : chaque opération emprunte la sienne, le
    pool écarte au prêt celles qui sont mortes, et le fuseau est posé sur chacune par
    `configure`. La règle ci-dessus survit telle quelle — on rejoue les lectures
    coupées en vol, jamais les écritures.
    """

    def __init__(self, dsn: str, **options):
        """`options` passe à chaque connexion du pool : `prepare_threshold=None` est
        nécessaire derrière un pooler en mode transaction, qui ne survit pas aux
        prepared statements que psycopg active de lui-même après quelques exécutions.
        """
        import psycopg  # import tardif : dépendance optionnelle
        self._psycopg = psycopg
        self._dsn = dsn
        self._options = options
        self._pool = self._ouvrir_pool()

    # LE POOL (08/12). Promis par la docstring de cette classe depuis le premier jour
    # (« un pool viendra avec l'API »), rendu survivable par R102, et enfin là. Ce qu'il
    # change par rapport à la connexion unique :
    #
    #   * l'API sert ses requêtes dans un pool de threads — deux écrans ouverts en même
    #     temps se partageaient UNE session Postgres, donc un curseur. Chaque opération
    #     emprunte désormais sa connexion et la rend ;
    #   * une connexion morte pendant la nuit est écartée AU PRÊT (`check`), pas
    #     découverte par la requête qui tombe dessus ;
    #   * `set time zone 'UTC'` est posé par `configure`, sur CHAQUE connexion neuve —
    #     le piège de R102, structurellement impossible à oublier ici.
    #
    # PETIT, EXPRÈS : min 1, max 4. Supabase gratuit plafonne à ~60 connexions pour
    # TOUT le projet, et l'API, le cron et les scripts en prennent chacun. Un pool de
    # vingt aurait l'air sérieux et ferait tomber le cron sur « too many clients ».
    TAILLE_MIN = 1
    TAILLE_MAX = 4

    def _ouvrir_pool(self):
        """Le seul endroit qui construit le pool — et la couture des tests (R102)."""
        from psycopg_pool import ConnectionPool
        return ConnectionPool(
            self._dsn, min_size=self.TAILLE_MIN, max_size=self.TAILLE_MAX,
            kwargs={"autocommit": True, **self._options},
            configure=self._configurer, check=ConnectionPool.check_connection,
            open=True, name="relais")

    @staticmethod
    def _configurer(cx) -> None:
        # Les colonnes sont en `timestamptz` (migration 007) : psycopg rend des instants
        # aware, exprimés dans le fuseau de la SESSION. On le fixe à UTC pour que le
        # domaine reçoive exactement ce qu'il a écrit, quel que soit le réglage du
        # serveur — sinon deux machines liraient la même ligne avec deux offsets.
        # Posé ICI, donc sur chaque connexion que le pool ouvre : une connexion qui
        # l'oublierait rendrait des instants décalés, une panne silencieuse (règle n°7).
        cx.execute("set time zone 'UTC'")

    def connexion(self):
        """Une connexion empruntée au pool, pour les scripts qui parlent SQL eux-mêmes
        (`semer_demo._effacer`, l'hôte affiché par `creer_admin`). À utiliser en
        `with` : elle retourne au pool à la sortie."""
        return self._pool.connection()

    def fermer(self) -> None:
        self._pool.close()

    # ---- outils ----
    @staticmethod
    def _id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    def _uuid(valeur, cle: str) -> str:
        """Un identifiant qui n'est même pas un UUID est introuvable par construction.

        Sans ce filtre, Postgres lèverait une erreur de cast là où le dépôt mémoire rend
        simplement `Introuvable` : deux comportements pour un même appel, et un 500 au
        lieu d'un 404 le jour où l'API passera directement un id fourni par le client.
        """
        try:
            uuid.UUID(str(valeur))
        except (ValueError, AttributeError, TypeError):
            raise Introuvable(cle) from None
        return str(valeur)

    def _lire(self, sql: str, params: tuple = ()) -> list[tuple]:
        """Une lecture, REJOUÉE une fois si la connexion tombe EN VOL (R102).

        Le pool écarte déjà au prêt une connexion marquée fermée (`check`). Reste la
        chute PENDANT l'envoi : psycopg marque alors la connexion fermée, le pool la
        jette au retour, et on rejoue sur une autre. Une lecture est sans effet, la
        rejouer ne coûte rien.
        """
        try:
            with self._pool.connection() as cx, cx.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
        except self._psycopg.OperationalError:
            with self._pool.connection() as cx, cx.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()

    def _un(self, sql: str, params: tuple, cle: str) -> tuple:
        lignes = self._lire(sql, params)
        if not lignes:
            raise Introuvable(cle)
        return lignes[0]

    def _plusieurs(self, sql: str, params: tuple = ()) -> list[tuple]:
        return self._lire(sql, params)

    def _executer(self, sql: str, params: tuple) -> int:
        """Une écriture. JAMAIS rejouée.

        En autocommit, une écriture coupée en vol a pu être validée côté serveur sans
        que l'acquittement nous parvienne : la rejouer insérerait deux fois. Le pool
        jette la connexion cassée au retour ; l'erreur remonte. Une écriture perdue et
        signalée vaut mieux qu'une écriture passée deux fois en silence.
        """
        with self._pool.connection() as cx, cx.cursor() as cur:
            cur.execute(sql, params)
            return cur.rowcount

    # ---- registre des artisans ----
    # L'ORDRE DOIT SUIVRE `LigneArtisan`, qui est construit par position (`*l`). `config`
    # est en dernier parce que le dataclass l'y a mis — une colonne insérée au milieu
    # décalerait silencieusement tous les champs suivants.
    _COLS_ARTISAN = ("id, nom_affiche, numero_relais, telephone, config_fichier, "
                     "token_sha256, etat_abonnement, config, mot_de_passe")

    def artisans(self) -> list[LigneArtisan]:
        return [LigneArtisan(*l) for l in self._plusieurs(
            f"select {self._COLS_ARTISAN} from artisan order by id")]

    def enregistrer_artisan(self, ligne: LigneArtisan) -> None:
        """UPSERT : la synchronisation depuis le registre fichier rejoue cet appel à
        chaque démarrage. `etat_abonnement` est volontairement mis à jour lui aussi —
        c'est ainsi qu'une ligne « a_reprendre » créée par la migration 008 redevient un
        artisan normal dès qu'on la reconnaît.

        Les colonnes normalisées sont écrites ICI, jamais calculées en SQL : il ne doit
        exister qu'une définition de « le même numéro » (cf. `normaliser_numero`). C'est
        l'écriture qui les maintient, la migration 011 n'ayant fait que reprendre
        l'existant une fois.
        """
        from psycopg.types.json import Jsonb
        self._executer(
            f"insert into artisan ({self._COLS_ARTISAN}, telephone_normalise, "
            "numero_relais_normalise) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
            "on conflict (id) do update set nom_affiche = excluded.nom_affiche, "
            "numero_relais = excluded.numero_relais, telephone = excluded.telephone, "
            "config_fichier = excluded.config_fichier, "
            "token_sha256 = excluded.token_sha256, "
            "etat_abonnement = excluded.etat_abonnement, "
            "config = excluded.config, "
            "mot_de_passe = excluded.mot_de_passe, "
            "telephone_normalise = excluded.telephone_normalise, "
            "numero_relais_normalise = excluded.numero_relais_normalise",
            (ligne.id, ligne.nom_affiche, ligne.numero_relais, ligne.telephone,
             ligne.config_fichier, ligne.token_sha256, ligne.etat_abonnement,
             Jsonb(ligne.config) if ligne.config is not None else None,
             ligne.mot_de_passe,
             normaliser_numero(ligne.telephone) or None,
             normaliser_numero(ligne.numero_relais) or None))

    def artisan_par_id(self, artisan_id: str) -> LigneArtisan | None:
        return self._un_ou_rien(
            f"select {self._COLS_ARTISAN} from artisan where id = %s", (artisan_id,))

    def artisan_par_token(self, empreinte: str) -> LigneArtisan | None:
        # Une empreinte vide ne cherche rien : sans ce garde, `token_sha256 is null`
        # ferait correspondre toutes les lignes de reprise de la migration 008.
        if not empreinte:
            return None
        return self._un_ou_rien(
            f"select {self._COLS_ARTISAN} from artisan where token_sha256 = %s",
            (empreinte,))

    def artisan_par_telephone(self, numero: str) -> LigneArtisan | None:
        lignes = self.artisans_par_telephone(numero)
        return lignes[0] if lignes else None

    def artisans_par_telephone(self, numero: str) -> list[LigneArtisan]:
        cible = normaliser_numero(numero)
        if not cible:
            return []
        return [LigneArtisan(*l) for l in self._plusieurs(
            f"select {self._COLS_ARTISAN} from artisan "
            "where telephone_normalise = %s order by id", (cible,))]

    def artisan_par_numero_relais(self, numero: str) -> LigneArtisan | None:
        cible = normaliser_numero(numero)
        if not cible:
            return None
        return self._un_ou_rien(
            f"select {self._COLS_ARTISAN} from artisan "
            "where numero_relais_normalise = %s", (cible,))

    def _un_ou_rien(self, sql: str, params) -> LigneArtisan | None:
        lignes = self._plusieurs(sql + " limit 1", params)
        return LigneArtisan(*lignes[0]) if lignes else None

    # ---- codes de connexion ----
    def poser_code_connexion(self, artisan_id: str, empreinte: str,
                             expire_a: dt.datetime, maintenant: dt.datetime,
                             telephone: str | None = None) -> None:
        """UPSERT sur `artisan_id` : demander un nouveau code ÉCRASE le précédent, et
        remet le compteur d'essais à zéro. Avec 6 chiffres, laisser vivre plusieurs codes
        donnerait autant de chances supplémentaires à qui devine."""
        self._executer(
            "insert into code_connexion (artisan_id, empreinte, cree_a, expire_a, "
            "essais, telephone) values (%s,%s,%s,%s,0,%s) "
            "on conflict (artisan_id) do update set empreinte = excluded.empreinte, "
            "cree_a = excluded.cree_a, expire_a = excluded.expire_a, essais = 0, "
            "telephone = excluded.telephone",
            (artisan_id, empreinte, maintenant, expire_a, telephone))

    def code_connexion(self, artisan_id: str) -> CodeConnexion | None:
        lignes = self._plusieurs(
            "select artisan_id, empreinte, cree_a, expire_a, essais, telephone "
            "from code_connexion where artisan_id = %s", (artisan_id,))
        return CodeConnexion(*lignes[0]) if lignes else None

    def consommer_essai_code(self, artisan_id: str) -> int:
        """`essais + 1` EN SQL et non depuis la valeur lue : deux tentatives concurrentes
        ne doivent pas consommer un seul essai à elles deux."""
        lignes = self._plusieurs(
            "update code_connexion set essais = essais + 1 where artisan_id = %s "
            "returning essais", (artisan_id,))
        return lignes[0][0] if lignes else 0

    def supprimer_code_connexion(self, artisan_id: str) -> None:
        self._executer("delete from code_connexion where artisan_id = %s", (artisan_id,))

    # ---- appels ----
    def ouvrir_appel(self, artisan_id: str, maintenant: dt.datetime,
                     appel_id: str | None = None,
                     config: dict | None = None,
                     canal: str = CANAL_TELEPHONE) -> Appel:
        # `appel_id` imposé : voir le port. La colonne est de type `uuid`, et
        # l'identifiant d'appel de la plateforme vocale en est un — `_uuid` refuse tout
        # ce qui n'en serait pas, plutôt que de laisser Postgres lever une erreur de cast.
        #
        # `config` est figée ICI et nulle part ailleurs : à l'ouverture, une fois. Écrite
        # plus tard, elle daterait d'après l'appel et ne dirait plus ce que l'agent savait
        # en le prenant — ce serait une donnée fausse portant le nom d'une preuve.
        # Même refus que le dépôt mémoire, AVANT d'atteindre la base : la contrainte
        # SQL dirait la même chose, mais dans un message Postgres que l'appelant ne
        # peut pas distinguer d'une panne. Les deux implémentations doivent échouer
        # de la même façon — c'est ce que la suite de contrat vérifie.
        if canal not in CANAUX:
            raise ValueError(f"canal inconnu : {canal!r} (connus : {CANAUX})")
        appel = Appel(id=self._uuid(appel_id, appel_id) if appel_id else self._id(),
                      artisan_id=artisan_id, debut_a=maintenant,
                      config_utilisee=config, canal=canal)
        self._executer(
            "insert into appel (id, artisan_id, debut_a, config_utilisee, canal) "
            "values (%s, %s, %s, %s, %s)",
            (appel.id, artisan_id, maintenant,
             _json(config) if config is not None else None, canal))
        return appel

    def enregistrer_etat(self, appel_id: str, etat: dict) -> None:
        appel_id = self._uuid(appel_id, appel_id)
        if not self._executer("update appel set etat_conversation = %s where id = %s",
                              (_json(etat), appel_id)):
            raise Introuvable(appel_id)

    def appel(self, appel_id: str) -> Appel:
        appel_id = self._uuid(appel_id, appel_id)
        ligne = self._un(
            "select id, artisan_id, debut_a, fin_a, lead_id, etat_conversation, "
            "config_utilisee, canal from appel where id = %s", (appel_id,), appel_id)
        return Appel(id=str(ligne[0]), artisan_id=ligne[1], debut_a=ligne[2],
                     fin_a=ligne[3], lead_id=str(ligne[4]) if ligne[4] else None,
                     etat_conversation=ligne[5], config_utilisee=ligne[6],
                     canal=ligne[7])

    def cloturer_appel(self, appel_id: str, lead_donnees: dict,
                       maintenant: dt.datetime) -> Lead:
        appel = self.appel(appel_id)          # lève Introuvable si absent
        if appel.fin_a is not None:
            raise ValueError(f"appel {appel_id} déjà clôturé")
        lead = Lead(id=self._id(), appel_id=appel_id, artisan_id=appel.artisan_id,
                    donnees=lead_donnees)
        self._executer(
            "insert into lead (id, appel_id, artisan_id, donnees) values (%s,%s,%s,%s)",
            (lead.id, appel_id, lead.artisan_id, _json(lead_donnees)))
        self._executer("update appel set fin_a = %s, lead_id = %s where id = %s",
                       (maintenant, lead.id, appel_id))
        return lead

    # une seule projection pour les deux lectures de lead : `debut_a` vient de la
    # jointure et doit être renseigné PARTOUT, sinon le champ devient un piège
    # (cf. le commentaire du dataclass `Lead`).
    _COLS_LEAD = ("l.id, l.appel_id, l.artisan_id, l.donnees, a.debut_a, a.fin_a, "
                  "a.canal from lead l join appel a on a.id = l.appel_id")

    @staticmethod
    def _lead_de_ligne(l) -> Lead:
        return Lead(id=str(l[0]), appel_id=str(l[1]), artisan_id=l[2],
                    donnees=l[3], debut_a=l[4], fin_a=l[5], canal=l[6])

    def lead(self, lead_id: str) -> Lead:
        lead_id = self._uuid(lead_id, lead_id)
        return self._lead_de_ligne(self._un(
            f"select {self._COLS_LEAD} where l.id = %s", (lead_id,), lead_id))

    def leads(self, artisan_id: str, limite: int = 50) -> list[Lead]:
        """Les appels d'un artisan, le plus récent d'abord. Cf. le port pour le POURQUOI.

        Jointure sur `appel` pour trier par `debut_a` — une colonne `timestamptz`, pas la
        chaîne ISO rangée dans le blob `donnees`. `limite` est bornée ici plutôt que
        laissée à l'appelant : une page qui demande dix mille lignes est un défaut, et le
        dépôt est le dernier endroit où l'on peut refuser d'en fabriquer un.
        """
        limite = max(1, min(int(limite), 500))
        return [self._lead_de_ligne(l) for l in self._plusieurs(
            f"select {self._COLS_LEAD} where l.artisan_id = %s "
            "order by a.debut_a desc, l.id desc limit %s", (artisan_id, limite))]

    def compter_appels(self, artisan_id: str) -> int:
        return self._plusieurs(
            "select count(*) from appel where artisan_id = %s",
            (artisan_id,))[0][0]

    def marquer_lead_alerte(self, lead_id: str, motif: str,
                            maintenant: dt.datetime) -> None:
        lead_id = self._uuid(lead_id, lead_id)
        alerte = {"motif": motif, "horodatage": maintenant.isoformat(timespec="seconds")}
        # jsonb_set ne crée pas la clé sur un objet vide de façon fiable : on fusionne,
        # ce qui écrase une alerte précédente — le comportement voulu (la dernière compte).
        if not self._executer(
                "update lead set donnees = donnees || %s where id = %s",
                (_json({"alerte": alerte}), lead_id)):
            raise Introuvable(lead_id)

    # ---- RDV ----
    _COLS_RDV = ("id, lead_id, artisan_id, creneau, duree_min, urgence, statut, "
                 "expire_a, cree_a, notifie_a, decide_a, historique, "
                 "confirmation_sha256, issue, issue_montant_eur, issue_le")

    @staticmethod
    def _rdv_de_ligne(l: tuple) -> Rdv:
        return Rdv(id=str(l[0]), lead_id=str(l[1]), artisan_id=l[2], creneau=l[3],
                   duree_min=l[4], urgence=l[5], statut=StatutRdv(l[6]), expire_a=l[7],
                   cree_a=l[8], notifie_a=l[9], decide_a=l[10], historique=l[11],
                   confirmation_sha256=l[12], issue=l[13], issue_montant_eur=l[14],
                   issue_le=l[15])

    def creer_rdv(self, *, lead_id: str, hold: dict, lead_donnees: dict, cfg: dict,
                  maintenant: dt.datetime) -> Rdv:
        lead = self.lead(lead_id)
        rdv = Rdv.depuis_hold(hold, id=self._id(), lead_id=lead_id,
                              artisan_id=lead.artisan_id, lead=lead_donnees,
                              cfg=cfg, maintenant=maintenant)
        self._executer(
            f"insert into rdv ({self._COLS_RDV}) values "
            "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (rdv.id, rdv.lead_id, rdv.artisan_id, _json(rdv.creneau), rdv.duree_min,
             rdv.urgence, rdv.statut.value, rdv.expire_a, rdv.cree_a, rdv.notifie_a,
             rdv.decide_a, _json(rdv.historique), rdv.confirmation_sha256,
             rdv.issue, rdv.issue_montant_eur, rdv.issue_le))
        return rdv

    def rdv(self, rdv_id: str) -> Rdv:
        rdv_id = self._uuid(rdv_id, rdv_id)
        return self._rdv_de_ligne(
            self._un(f"select {self._COLS_RDV} from rdv where id = %s",
                     (rdv_id,), rdv_id))

    def sauver_rdv(self, rdv: Rdv) -> None:
        self._uuid(rdv.id, rdv.id)
        if not self._executer(
                "update rdv set statut = %s, expire_a = %s, notifie_a = %s, "
                "decide_a = %s, historique = %s, creneau = %s, "
                "confirmation_sha256 = %s, issue = %s, issue_montant_eur = %s, "
                "issue_le = %s where id = %s",
                (rdv.statut.value, rdv.expire_a, rdv.notifie_a, rdv.decide_a,
                 _json(rdv.historique), _json(rdv.creneau),
                 rdv.confirmation_sha256, rdv.issue, rdv.issue_montant_eur,
                 rdv.issue_le, rdv.id)):
            raise Introuvable(rdv.id)

    def rdvs_en_attente(self, artisan_id: str) -> list[Rdv]:
        return [self._rdv_de_ligne(l) for l in self._plusieurs(
            f"select {self._COLS_RDV} from rdv where artisan_id = %s "
            "and statut = any(%s) order by expire_a", (artisan_id, list(_NON_TERMINAUX)))]

    def rdvs_echus(self, maintenant: dt.datetime) -> list[Rdv]:
        return [self._rdv_de_ligne(l) for l in self._plusieurs(
            f"select {self._COLS_RDV} from rdv where statut = any(%s) "
            "and expire_a <= %s order by expire_a",
            (list(_NON_TERMINAUX), maintenant))]

    def rdvs_entre(self, artisan_id: str, du: str, au: str) -> list[Rdv]:
        # Le créneau vit dans un `jsonb` : on compare sa date en TEXTE, ce qui est exact
        # parce qu'elle est écrite en ISO (AAAA-MM-JJ) — le seul format où l'ordre
        # lexicographique et l'ordre chronologique coïncident.
        return [self._rdv_de_ligne(l) for l in self._plusieurs(
            f"select {self._COLS_RDV} from rdv where artisan_id = %s "
            "and creneau->>'date' between %s and %s "
            "order by creneau->>'date', creneau->>'de'", (artisan_id, du, au))]

    # ---- agenda propre de l'artisan (migration 013) ----
    _COLS_EVT = "id, artisan_id, jour, de, a, titre, type"

    @staticmethod
    def _evt_de_ligne(l) -> EvenementAgenda:
        # `jour` est une colonne `date` : psycopg rend un objet date, que le domaine
        # manipule en ISO comme partout ailleurs.
        return EvenementAgenda(id=str(l[0]), artisan_id=l[1], jour=l[2].isoformat(),
                               de=l[3], a=l[4], titre=l[5], type=l[6])

    def evenements_entre(self, artisan_id: str, du: str,
                         au: str) -> list[EvenementAgenda]:
        return [self._evt_de_ligne(l) for l in self._plusieurs(
            f"select {self._COLS_EVT} from evenement_agenda where artisan_id = %s "
            "and jour between %s and %s order by jour, de", (artisan_id, du, au))]

    def creer_evenement(self, ev: EvenementAgenda) -> EvenementAgenda:
        ident = ev.id or self._id()
        self._executer(
            f"insert into evenement_agenda ({self._COLS_EVT}) "
            "values (%s,%s,%s,%s,%s,%s,%s)",
            (ident, ev.artisan_id, ev.jour, ev.de, ev.a, ev.titre, ev.type))
        return self._evt_de_ligne(self._un(
            f"select {self._COLS_EVT} from evenement_agenda where id = %s",
            (ident,), ident))

    def modifier_evenement(self, artisan_id: str, ev_id: str, **champs) -> bool:
        # Les colonnes autorisées sont une LISTE BLANCHE, jamais les clés reçues : ce
        # sont des noms de colonnes interpolés dans du SQL, et la seule protection qui
        # tienne est de n'en accepter aucune qu'on n'ait écrite soi-même.
        permis = [c for c in ("jour", "de", "a", "titre", "type") if c in champs]
        if not permis:
            return False
        try:
            ev_id = self._uuid(ev_id, ev_id)
        except Introuvable:
            return False
        sets = ", ".join(f"{c} = %s" for c in permis)
        return bool(self._executer(
            f"update evenement_agenda set {sets} where id = %s and artisan_id = %s",
            tuple(champs[c] for c in permis) + (ev_id, artisan_id)))

    def supprimer_evenement(self, artisan_id: str, ev_id: str) -> bool:
        try:
            ev_id = self._uuid(ev_id, ev_id)
        except Introuvable:
            return False
        # L'ARTISAN EST DANS LA CLAUSE, pas seulement l'identifiant : sinon connaître un
        # id suffirait à effacer l'agenda de quelqu'un d'autre.
        return bool(self._executer(
            "delete from evenement_agenda where id = %s and artisan_id = %s",
            (ev_id, artisan_id)))

    def rdv_par_confirmation(self, empreinte: str) -> Rdv:
        if not empreinte:
            raise Introuvable("jeton vide")
        return self._rdv_de_ligne(self._un(
            f"select {self._COLS_RDV} from rdv where confirmation_sha256 = %s",
            (empreinte,), "jeton de confirmation inconnu"))

    # ---- file sortante ----
    _COLS_MSG = ("id, cle_idempotence, destinataire, canal, cible, texte, statut, "
                 "cree_a, envoye_a, essais, derniere_erreur, envoyer_apres, reference, "
                 "artisan_id, cout")

    @staticmethod
    def _msg_de_ligne(l: tuple) -> MessageSortant:
        return MessageSortant.from_dict({
            "id": str(l[0]), "cle_idempotence": l[1], "destinataire": l[2], "canal": l[3],
            "cible": l[4], "texte": l[5], "statut": l[6],
            "cree_a": l[7].isoformat(), "envoye_a": l[8].isoformat() if l[8] else None,
            "essais": l[9], "derniere_erreur": l[10],
            "envoyer_apres": l[11].isoformat() if l[11] else None, "reference": l[12],
            "artisan_id": l[13], "cout": l[14]})

    def enfiler_message(self, brouillon: Brouillon,
                        maintenant: dt.datetime) -> tuple[MessageSortant, bool]:
        """INSERT ... ON CONFLICT DO NOTHING : c'est la BASE qui refuse le doublon, pas
        un test applicatif — deux workers concurrents peuvent tenter le même insert."""
        nouvel_id = self._id()
        cree = self._executer(
            f"insert into message_sortant ({self._COLS_MSG}) "
            "values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
            "on conflict (cle_idempotence) do nothing",
            (nouvel_id, brouillon.cle_idempotence, brouillon.destinataire.value,
             brouillon.canal.value, brouillon.cible, brouillon.texte,
             StatutMessage.A_ENVOYER.value, maintenant, None, 0, None, None, None,
             brouillon.artisan_id, None))
        ligne = self._un(
            f"select {self._COLS_MSG} from message_sortant where cle_idempotence = %s",
            (brouillon.cle_idempotence,), brouillon.cle_idempotence)
        return self._msg_de_ligne(ligne), bool(cree)

    def messages(self, statut: StatutMessage | None = None) -> list[MessageSortant]:
        if statut is None:
            return [self._msg_de_ligne(l) for l in self._plusieurs(
                f"select {self._COLS_MSG} from message_sortant order by cree_a, id")]
        return [self._msg_de_ligne(l) for l in self._plusieurs(
            f"select {self._COLS_MSG} from message_sortant where statut = %s "
            "order by cree_a, id", (statut.value,))]

    # ---- sessions ----
    def creer_session(self, empreinte: str, artisan_id: str, expire_a: dt.datetime,
                      maintenant: dt.datetime, appareil: str | None = None) -> None:
        # ON CONFLICT : une reconnexion sur le même appareil réécrit sa session au lieu
        # d'en empiler une seconde
        self._executer(
            "insert into session_artisan (empreinte, artisan_id, cree_a, expire_a, "
            "appareil) values (%s,%s,%s,%s,%s) on conflict (empreinte) do update set "
            "expire_a = excluded.expire_a, appareil = excluded.appareil",
            (empreinte, artisan_id, maintenant, expire_a, appareil))

    def artisan_de_session(self, empreinte: str, maintenant: dt.datetime) -> str:
        """L'expiration est appliquée EN SQL : impossible d'oublier de la vérifier."""
        ligne = self._un(
            "select artisan_id from session_artisan where empreinte = %s "
            "and expire_a > %s", (empreinte, maintenant), "session inconnue ou périmée")
        return ligne[0]

    def supprimer_session(self, empreinte: str) -> None:
        self._executer("delete from session_artisan where empreinte = %s", (empreinte,))

    # ---- comptes d'exploitation (migration 012) ----
    _COLS_ADMIN = "id, identifiant, mot_de_passe, nom, actif"

    def admins(self) -> list[LigneAdmin]:
        return [LigneAdmin(*l) for l in self._plusieurs(
            f"select {self._COLS_ADMIN} from admin order by id")]

    def enregistrer_admin(self, ligne: LigneAdmin) -> None:
        self._executer(
            f"insert into admin ({self._COLS_ADMIN}) values (%s,%s,%s,%s,%s) "
            "on conflict (id) do update set identifiant = excluded.identifiant, "
            "mot_de_passe = excluded.mot_de_passe, nom = excluded.nom, "
            "actif = excluded.actif",
            (ligne.id, ligne.identifiant, ligne.mot_de_passe, ligne.nom, ligne.actif))

    def admin_par_identifiant(self, identifiant: str) -> LigneAdmin | None:
        # `and actif` est DANS la requête : un compte désactivé doit être introuvable, et
        # le filtre appartient au dépôt — un appelant qui l'oublierait une seule fois
        # rouvrirait un compte révoqué.
        if not identifiant:
            return None
        lignes = self._plusieurs(
            f"select {self._COLS_ADMIN} from admin where identifiant = %s and actif",
            (identifiant,))
        return LigneAdmin(*lignes[0]) if lignes else None

    def creer_session_admin(self, empreinte: str, admin_id: str,
                            expire_a: dt.datetime, maintenant: dt.datetime,
                            appareil: str | None = None) -> None:
        self._executer(
            "insert into session_admin (empreinte, admin_id, cree_a, expire_a, "
            "appareil) values (%s,%s,%s,%s,%s) on conflict (empreinte) do update set "
            "expire_a = excluded.expire_a, appareil = excluded.appareil",
            (empreinte, admin_id, maintenant, expire_a, appareil))

    def admin_de_session(self, empreinte: str, maintenant: dt.datetime) -> str:
        """Expiration ET compte actif appliqués EN SQL, par une jointure : impossible
        d'oublier l'un des deux. Désactiver un admin doit fermer ses sessions du même
        geste — un compte révoqué dont le cookie ouvre encore les portes n'est pas
        révoqué."""
        ligne = self._un(
            "select s.admin_id from session_admin s join admin a on a.id = s.admin_id "
            "where s.empreinte = %s and s.expire_a > %s and a.actif",
            (empreinte, maintenant), "session admin inconnue ou périmée")
        return ligne[0]

    def supprimer_session_admin(self, empreinte: str) -> None:
        self._executer("delete from session_admin where empreinte = %s", (empreinte,))

    def marquer_message_envoye(self, message_id: str, maintenant: dt.datetime,
                               reference: str | None = None,
                               cout: int | None = None) -> None:
        message_id = self._uuid(message_id, message_id)
        if not self._executer(
                "update message_sortant set statut = %s, envoye_a = %s, reference = %s, "
                "cout = %s where id = %s",
                (StatutMessage.ENVOYE.value, maintenant, reference, cout, message_id)):
            raise Introuvable(message_id)

    def marquer_message_echec(self, message_id: str, erreur: str,
                              maintenant: dt.datetime,
                              definitif: bool = False) -> None:
        """`essais` incrémenté EN SQL (`essais + 1`) et non depuis la valeur lue : deux
        expéditeurs concurrents ne doivent pas se marcher dessus sur le compteur."""
        message_id = self._uuid(message_id, message_id)
        if definitif:
            sql = ("update message_sortant set essais = essais + 1, derniere_erreur = %s, "
                   "statut = %s where id = %s")
            params = (erreur, StatutMessage.ECHEC.value, message_id)
        else:
            sql = ("update message_sortant set essais = essais + 1, derniere_erreur = %s "
                   "where id = %s")
            params = (erreur, message_id)
        if not self._executer(sql, params):
            raise Introuvable(message_id)

    def noter_passage_worker(self, maintenant: dt.datetime) -> None:
        # `on conflict do update` : une seule ligne, jamais un historique. Voir la
        # migration 010 pour le pourquoi.
        self._executer(
            "insert into jalon (cle, instant) values ('worker', %s) "
            "on conflict (cle) do update set instant = excluded.instant",
            (maintenant,))

    def colonnes_du_schema(self) -> "dict[str, set[str]] | None":
        """Ce que la base porte VRAIMENT, lu dans `information_schema`.

        Une seule requête, sur le schéma `public` : `/sante` est appelé souvent, et un
        contrôle qui coûterait cher finirait désactivé le jour où il gênerait — donc le
        jour où il servirait.
        """
        tables: dict[str, set[str]] = {}
        for table, colonne in self._lire(
                "select table_name, column_name from information_schema.columns "
                "where table_schema = 'public'"):
            tables.setdefault(table, set()).add(colonne)
        return tables

    def dernier_passage_worker(self) -> dt.datetime | None:
        lignes = self._plusieurs("select instant from jalon where cle = 'worker'")
        return lignes[0][0] if lignes else None

    def differer_message(self, message_id: str, envoyer_apres: dt.datetime) -> None:
        message_id = self._uuid(message_id, message_id)
        if not self._executer(
                "update message_sortant set envoyer_apres = %s where id = %s",
                (envoyer_apres, message_id)):
            raise Introuvable(message_id)

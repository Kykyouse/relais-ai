# Relais — guide pour Claude (Code ou Cowork)

Agent IA qui répond aux appels manqués des artisans (renvoi conditionnel), qualifie la demande,
réserve un RDV que l'artisan valide en 1 tap avant confirmation SMS au client.
Cible V1 : plombiers/chauffagistes FR. Solo dev : Geoffrey (binôme Claude) ; marketing : son cousin.

## À lire avant toute session

1. `docs/journal.md` — commencer par le bloc **« ÉTAT AU … »** en tête (où-on-en-est,
   à REMPLACER en fin de session) ; les entrées datées en dessous sont le pourquoi.
2. `docs/script-conversation-v1.md` — la machine à états S0–S11 et les 9 invariants. Source de vérité.
3. `docs/config-artisan-v1.md` — schéma de config (le LLM ne sait RIEN hors config).
   ⚠️ Depuis le 21/09 la config VIT EN BASE (`artisan.config`, migration 011) et
   s'édite dans `/admin`. Les `config/*.json` sont des MODÈLES. Ce qui répond à
   « qu'est-ce que l'agent savait pendant CET appel ? » n'est plus l'historique git
   mais `appel.config_utilisee`, figée à l'ouverture de l'appel.

## Commandes

```bash
cd proto
pip install -r requirements.txt     # anthropic, python-dotenv (inutiles en mock)
python run_scenario.py              # suite de non-régression (mock, sans clé, ~3 s) — 125 tests
                                    # « sans BASE » est désormais VÉRIFIÉ, pas promis (R93) :
                                    # la suite importait `serveur.py` — le câblage de prod,
                                    # qui ouvre une connexion Postgres à l'import — et
                                    # s'interrompait sans verdict quand la base tombait.
python run_llm_eval.py --mock       # plomberie de l'éval appelant-simulé (sans clé)
python run_extract_eval.py [--mock] [--only plus_tot]
                                    # tests unitaires d'EXTRACTION : (phrase + contexte)
                                    # → action attendue du menu (actions.py). C'est ICI
                                    # qu'on encode les tournures, jamais dans le moteur.
                                    # --mock ne mesure QUE la plomberie. Sort 2 si les
                                    # appels ont échoué : « ça n'a pas marché » ne doit
                                    # pas se lire comme « le modèle n'a pas compris ».
                                    # Couvre les ACTIONS (menu de S5) et les FAITS
                                    # (veut_humain, telephone_rappel) sur trois contextes
                                    # (S1 accueil, S4 identité, S5 créneaux — le
                                    # contexte fait partie du cas).
                                    # 09/09 : 68/70 avec Haiku. Les 2 échecs sont des
                                    # violations MESURÉES du modèle sur le numéro
                                    # (8 chiffres rendus en 10, 12 rendus en 10) —
                                    # renforcer le prompt n'y change rien, seul le
                                    # contrôle de `_numero_suspect` protège.
python run_llm_eval.py [--n 3] [--only T05]   # éval LLM réel → evals/results-*.json
                                    # 19 personas, dont 5 tirés d'appels vocaux RÉELS
                                    # RELAIS_MODEL = l'agent, RELAIS_MODEL_APPELANT
                                    # = l'appelant simulé (à garder FIXE pour comparer)
                                    # RELAIS_MODEL_EXTRACTEUR / _FORMULEUR : les deux
                                    # rôles se règlent séparément (défaut : RELAIS_MODEL).
                                    # Mesuré le 01/09 sur run_extract_eval : Haiku et
                                    # Sonnet à 36/36, p50 1,05 s contre 2,62 s et p95
                                    # 2,1 s contre 7,0 s → l'extracteur reste HAIKU.
                                    # Le banc est au plafond : il ne peut pas justifier le
                                    # changement, il ne prouve pas que Sonnet n'aiderait
                                    # jamais. À rejouer quand le banc grossit.
python apercu_local.py [--motdepasse X] [--port 8000]
                                    # sert le SITE VITRINE en local, SANS BASE.
                                    # `uvicorn serveur:app` exige Postgres et meurt
                                    # sans lui ; la vitrine, elle, ne lit rien en
                                    # base — faire dependre son apercu de Supabase
                                    # etait un accident de cablage (meme esprit que
                                    # R93). Avec --motdepasse : le portail d'apercu.
                                    # Seme AUSSI un artisan de demo et son
                                    # historique (meme demo que semer_demo.py,
                                    # jouee en memoire) : le lanceur affiche le
                                    # mobile et le mot de passe pour entrer dans
                                    # /app. Sans ca, « montrer le produit »
                                    # s'arretait a la page de vente.
                                    # Tout vit en memoire : pour REGARDER, pas servir.
python chat.py [--mock]             # conversation interactive (tu joues l'appelant)
python explore.py                   # banc d'essai libre (cas A–F)
uvicorn serveur:app --port 8000     # API HTTP (DATABASE_URL, RELAIS_WEBHOOK_SECRET,
                                    #           RELAIS_BASE_URL)
                                    # ⚠️ PAS de --reload : un `git pull` n'a AUCUN effet
                                    # sur le processus en cours. Redémarrer uvicorn après
                                    # chaque changement — le tunnel, lui, n'a rien à voir.
curl localhost:8000/sante           # ⚠️ UNE MIGRATION EN ATTENTE EST UN BLOQUANT DE
                                    # DÉPLOIEMENT, pas une tâche de suite : le 29/10, du
                                    # code lisant `rdv.issue` est parti en prod sans la
                                    # migration 015 — cron mort 2 h, et tout écran montrant
                                    # un RDV en 500. On MIGRE, PUIS on déploie (additif :
                                    # l'ancien code survit à la colonne, l'inverse non).
                                    # `/sante` le dit désormais : `schema.manquant` liste
                                    # les colonnes absentes (R104, dérivé des .sql), et il
                                    # RÉPOND MÊME BASE MORTE (`base.joignable`).
                                    # dit la RÉVISION qui tourne vraiment (R65) ET le
                                    # DERNIER PASSAGE DU WORKER (R86) : « il_y_a_min »
                                    # répond à « le cron tourne-t-il ? » en dix secondes.
                                    # À travers le tunnel aussi : si les deux diffèrent,
                                    # c'est le routage ; si les deux sont vieilles,
                                    # uvicorn n'a pas été redémarré.
python worker.py [--a-vide]         # un passage : expiration puis expédition (cron).
                                    # En mode journal il IMPRIME ce qui serait
                                    # parti (R84). ⚠️ Le code de CONNEXION, lui,
                                    # part tout de suite depuis l'API : il
                                    # s'affiche dans la console d'UVICORN, pas
                                    # dans celle du worker. Seule son empreinte
                                    # est en base — le clair ne se récupère pas.
                                    # RELAIS_SMS=journal (défaut, rien ne part) | ovh
python semer_artisans.py [--ecrire] # ecrit config/artisans.json dans la table `artisan`
                                    # (blanc par defaut). ⚠️ INUTILISABLE EN PRODUCTION :
                                    # ses jetons sont des jetons de DEV documentes en clair
                                    # dans le depot. Pour la prod, voir creer_admin.py puis
                                    # la page /admin.
python creer_admin.py --identifiant <nom> [--ecrire] [--env-file ../.env.prod]
                                    # cree le compte d'ADMINISTRATION. Resout l'oeuf et la
                                    # poule : la page /admin est protegee par un compte
                                    # d'admin, donc le premier nait en ligne de commande.
                                    # Mot de passe affiche UNE fois (empreinte scrypt seule).
                                    # `--desactiver` ferme le compte ET ses sessions.
python semer_demo.py [--ecrire] [--effacer] --telephone <mobile> [--env-file …]
                                    # un artisan `demo-nelyo` + un historique d'appels
                                    # JOUE PAR LE VRAI MOTEUR (transcripts, scores et
                                    # categories reels). Pour montrer le produit.
                                    # ⚠️ Le RDV urgent expire au bout de 2 h par
                                    # construction : avant une demo, RAFRAICHIR —
                                    # `--ecrire --rafraichir` remet des RDV a valider
                                    # sur le compte existant (T29). `--effacer` puis
                                    # `--ecrire` SUPPRIME le compte : mot de passe et
                                    # sessions perdus. N'ajoute rien s'il en reste.
python configurer_assistant_vapi.py [--ecrire] [--url https://…] [--relever]
                                    # pousse config/assistant-vapi.json sur l'assistant
                                    # VOCAL (blanc par defaut : montre l'ECART champ par
                                    # champ). Sa config est VERSIONNEE depuis le 09/09 —
                                    # avant, elle ne vivait que dans le tableau de bord
                                    # Vapi, et `endCallPhrases` y est reste EN ANGLAIS
                                    # deux semaines pendant qu'on cherchait pourquoi
                                    # personne ne raccrochait.
                                    # ⚠️ --url exige une URL PUBLIQUE et refuse le reste :
                                    # RELAIS_BASE_URL sert AUSSI aux liens SMS et vaut
                                    # souvent une adresse LAN, injoignable depuis Vapi.
                                    # ⚠️ urllib sans User-Agent = 403 Cloudflare (1010),
                                    # qui ressemble a une mauvaise cle et n'en est pas.
python envoyer_un_sms.py <num> [--envoyer]   # premier envoi REEL, a la main
                                    # (blanc par defaut : n'envoie rien)
python run_depot_pg.py [--migrer] [--autoriser-truncate]   # contrat du port Depot
                                    # contre un vrai Postgres. DATABASE_URL (directe) puis
                                    # DATABASE_URL_POOLER en repli. Tronque les tables :
                                    # exige un marqueur en base, posé 1 fois. Sort 2 si rien testé.
                                    # Affiche l'HÔTE atteint (R92) : « directe » ne dit pas
                                    # sur QUELLE base on est tombé, et ce script tronque.
python run_depot_pg.py --declarer-production   # sur la base de PROD, UNE fois : pose
                                    # `relais_production`, et ce script refusera desormais
                                    # de la preparer — aucun drapeau ne le fera changer
                                    # d'avis (R92). `--migrer` reste possible sur elle :
                                    # migrer la prod est legitime, la tronquer non.
                                    # ⚠️ Toujours passer les DEUX variables ensemble pour
                                    # viser une autre base — sinon le pooler du .env (la
                                    # dev) reste dans l'environnement et le repli IPv6 y
                                    # ramene en silence.
```

Clé API : fichier `.env` à la racine (voir `.env.example`). JAMAIS commité, JAMAIS dans le code.

## Règles non négociables

1. **Le LLM ne décide jamais ce qui ENGAGE** : transitions, prix, créneaux, promesses
   viennent du contrôleur (`engine.py`) et des listes blanches de la config.
   **Mais c'est le LLM qui COMPREND** (décidé le 01/09, après R68/R70/R71 : trois défauts
   nés de listes de mots-clés dans le contrôleur qui tenaient lieu de compréhension).
   Chaque état expose un menu d'actions FERMÉ (`actions.py`) ; l'extracteur reçoit le
   contexte et rend UNE action de ce menu, ou `pas_clair` ; le contrôleur valide contre le
   menu et les invariants, puis exécute. **Le contrôleur ne fait plus de correspondance de
   texte** — pas un `in`, pas une liste de tournures. Les mots-clés vivent dans `MockLLM`,
   qui est un harnais de test, et les mille formulations dans `run_extract_eval.py`.
   Une tournure ratée en appel réel devient une ligne d'éval, JAMAIS une ligne de moteur.
   **Le CONTENU d'une contrainte suit la même règle depuis R83** : le modèle remplit
   une structure au vocabulaire fermé (`actions.valider_contrainte` — des NOMS :
   « jeudi », « demain », « matin », « soir »), le contrôleur la valide puis la
   CONVERTIT en jours, dates et moments. La conversion reste au code (règle n°7 :
   un jour relatif se résout contre l'horloge de l'appel, en heure de pendule).
   `engine.py` ne contient plus AUCUNE liste de mots-clés de disponibilité — elles
   vivent dans `MockLLM`, qui est un harnais de test.
2. **Toute sortie passe par `guards.check_output`** — ne jamais contourner `_say()`.
   **Et les garde-fous ne voient pas tout : ils vérifient un contenu INTERDIT, jamais la
   FIDÉLITÉ à l'instruction.** Le 02/09, le formuleur a transformé « redonnez-moi le bon
   numéro ? » en « quel est votre problème avec votre plomberie ? » — formellement
   irréprochable, conversationnellement désastreux. D'où la frontière (R76) : **demander
   un CHAMP précis (commune, code postal, numéro, confirmation) est VERBATIM ; RÉPONDRE à
   ce que l'appelant vient de dire reste au formuleur.** Une question qui vise une donnée
   n'a rien à gagner d'une reformulation, et tout à y perdre.
   Vaut aussi pour l'écrit : les SMS passent par `guards` avant d'entrer en file (`messages.py`).
   **Le contrôleur ÉNONCE les faits, le formuleur DEMANDE** (R63) : une réplique formulée
   ne peut contenir ni chiffre, ni jour, ni nom propre hors liste blanche. Ce qui énonce un
   fait est `verbatim=True` ; ce qui pose une question est laissé au modèle.
   **Et le transcript est ce que l'appelant a ENTENDU** (R89) : `_say` est le seul
   écrivain côté agent. Un ajout manuel « pour être sûr que ça figure au dossier »
   ne protège personne — il ferait affirmer au dossier ce qu'un garde-fou vient de
   remplacer, c'est-à-dire mentir précisément là où la panne compte.
2bis. **Ce qu'on PROMET doit être tenable, sur TOUS les chemins.** Sans numéro, aucune
   promesse de rappel et un lead marqué `injoignable` — jamais `a_rappeler` ni
   `prioritaire` (R79 pour la fin d'appel sans RDV, R87 pour l'escalade et le danger gaz).
   Une catégorie doit dire à l'artisan ce qu'il peut FAIRE : « prioritaire » sans numéro
   l'envoie chercher un téléphone qui n'existe pas. La règle a été posée deux fois parce
   qu'un seul des deux chemins l'avait reçue — **quand une règle de ce genre arrive, la
   chercher sur tous les chemins qui terminent un appel**, pas seulement sur celui du bug.
   L'éval le vérifie comme un invariant de verdict, sur les 19 personas, et non comme un
   `attendu` par persona.

3. **Aucun changement de prompt ou d'engine sans rejouer `run_scenario.py` en entier.**
4. **Chaque bug trouvé devient un test R<n>** dans `run_scenario.py` avant d'être corrigé
   (le commentaire du test dit qui l'a trouvé et quoi).
5. Annonce IA en ouverture (AI Act art. 50) et téléphone confirmé avant tout RDV : intouchables.
5bis. **Jamais de repli « on vous rappelle » tant que l'appelant coopère.** Une CONTRAINTE
   (« pas le samedi ») coopère autant qu'un silence : elle ne consomme pas le quota de
   l'invariant n°6, qui borne la NÉGOCIATION — le nombre de fois où l'on fait défiler le
   calendrier devant quelqu'un qui dit non. Une contrainte ne fait pas défiler le
   calendrier, elle le RESSERRE (R72). Une
   incompréhension déclenche une CLARIFICATION, pas un abandon. Le 01/09, deux « le plus
   vite possible » d'un client pressé et coopérant ont suffi à convertir une réservation
   en rappel à faire. `pas_clair` fait répéter, puis reprend le fil en reproposant ; le
   repli reste borné par l'invariant n°6, qui borne la NÉGOCIATION, pas l'écoute.
6. Textes agent et code commentés en **français** (produit FR, équipe FR).
7. **Un horodatage est un INSTANT en UTC ; une heure écrite dans la config est une heure de
   PENDULE** (`temps.py`). Jamais de `datetime.now()` hors `api.py`/`worker.py`, jamais
   d'arithmétique sur un aware en heure locale, et toute règle qui parle d'heures convertit
   d'abord (`temps.en_local`). Verrouillé par R25.

## Architecture (proto/)

`rdv.py` cycle de vie du RDV (tampon→validé/refusé/expiré, horloge injectée) · `depot.py` port de
persistance + implémentation mémoire · `depot_pg.py` adaptateur Postgres (**pool** `psycopg_pool` min 1 / max 4 depuis le
08/12 — petit exprès, Supabase gratuit plafonne à ~60 connexions pour tout le projet ;
le fuseau UTC est posé par `configure` sur chaque connexion ; lectures coupées en vol
rejouées, écritures jamais — R102 ; les scripts parlent SQL via `depot.connexion()`) · `expiration.py` worker
(effets idempotents AVANT le changement d'état) · `messages.py` file sortante, templates fermés.
`contrat_depot.py` : suite de contrat jouée contre les DEUX implémentations du port.
`api.py` façade HTTP (deux portes d'auth : secret webhook pour la plateforme vocale,
token porteur pour l'app artisan) · `registre.py` artisans + numéros Relais, chargé depuis
la **table `artisan`**, CONFIG COMPRISE depuis la migration 011 — les `config/*.json`
sont devenus des MODÈLES ; deux implémentations, `Registre` (liste, pour les tests) et
`RegistreBase` (lu en base à chaque recherche, en production) ·
`confirmation.py` jetons du lien de validation client (empreinte seule en base) ·
`envoi.py` plage de silence + réessais + port fournisseur (aucun câblé : `EnvoyeurJournal`) ·
`pages.py` pages HTML (client + boîte de validation artisan + espace artisan + **site
vitrine**, sans JS ni ressource externe). Depuis le 17/12 il n'y a plus qu'UN habillage :
`_SOCLE_NELYO` est défini EN TÊTE du fichier et TOUTES les feuilles en héritent — pages du
client (`_STYLE_CLIENT`, sans logo : le client ne connaît que son artisan), connexion
(`_page_sas`), administration (T27/T28). Depuis le 29/10 le style est en TROIS morceaux :
`_SOCLE_NELYO` (jetons, polices, reset, boutons, avatar, bulles) que `_STYLE_NELYO`
(espace) et `_STYLE_VITRINE` (page publique) prolongent — **une feuille par audience
aurait dérivé en silence**, personne ne regardant les deux pages côte à côte.
⚠️ La vitrine est la SEULE page indexable, et la seule qui s'adresse à quelqu'un qui
n'a pas encore payé : **ce qu'elle affirme n'a droit à aucune preuve inventée** (T19
interdit nommément les témoignages et moyennes de la maquette v5) ·
`apercu.py` le RIDEAU devant la vitrine : `RELAIS_VITRINE_MOTDEPASSE` (dans
l'environnement, jamais dans le code) met `/` derrière un mot de passe unique et partagé.
**Son ABSENCE est le mode public** — le jour du lancement on supprime la variable, rien à
redéployer. Un seul réglage commande le rideau ET le `noindex`/`robots.txt` : fermée mais
référencée, ou ouverte mais `noindex`, sont les deux pannes silencieuses qu'on évite
ainsi (T20). Le rideau ne garde QUE `/` ·
`session.py` sessions artisan par cookie (**90 jours**, persistant : l'artisan ne se
reconnecte pas à chaque visite) · `/app/compte` l'écran où il pose SON mot de passe —
l'ancien exigé pour en changer (le cookie prouve la session, pas l'identité), les autres
sessions survivent, et le code SMS reste la porte de secours (T24). ⚠️ Déclarer toute
route `/app/<mot>/…` AVANT `/app/{rdv_id}/{action}`, sinon le mot tombe dans `{rdv_id}`
et finit en 404 — piège rencontré deux fois (`issue` le 26/10, `compte` le 29/10) · `vapi.py` adaptateur de la plateforme
vocale (traduit, ne décide rien ; porte aussi le format de fil SSE — lire son en-tête
avant de toucher au chantier voix) · `sonde_voix.py` sonde de diagnostic de l'étape 0
(hors produit, éteinte par défaut : `RELAIS_SONDE_VOIX`) · `sonde_dispo.py` sonde des
TOURNURES DE TEMPS : une ligne par tour disant ce que l'appelant a dit, ce que
l'extracteur en a retenu et ce que le contrôleur en a tiré — de quoi distinguer
« le LLM a laissé tomber » de « notre code est sourd » (hors produit, éteinte par
défaut : `RELAIS_SONDE_DISPO`) · `connexion.py` code SMS à 6 chiffres (empreinte
seule, essais comptés, un seul code vivant) · `serveur.py` câblage de production ·
`worker.py` un passage des workers de fond. **L'API ne décide jamais** — corollaire
backend de la règle n°1 : elle transporte et persiste, le métier reste dans engine/rdv.

`admin.py` le compte d'EXPLOITATION : mot de passe scrypt (bibliothèque standard, les
paramètres voyagent avec l'empreinte), cookie et durée propres — sujet DISTINCT de
l'artisan. Le mot de passe et non le code SMS parce qu'en production `RELAIS_SMS=journal` :
un code d'admin atterrirait dans les journaux de l'hébergeur ·
`registre.valider_config` ce qui empêcherait une config de servir un appel — exigences
DÉRIVÉES du modèle `dupont.json`, jamais listées à la main (dix-huit chemins sont lus sans
`.get` dans le moteur, et une liste écrite à la main vieillit en silence) ·
`engine.formule_accueil` ce que l'appelant entend en PREMIER, fonction pure appelée
par `open()` — extraite le 24/09 pour que l'écran « Assistant IA » MONTRE la phrase
réelle plutôt qu'une copie, qui divergerait en silence (T17) ·
`actions.py` le MENU d'actions fermé par état, la validation, et le bout de prompt qui le
décrit — une seule source pour ce que le modèle peut proposer et ce que le code accepte ·
`engine.py` contrôleur déterministe S0–S11, et `lead_de_formulaire` qui fait entrer une
demande ÉCRITE par le même chemin (mêmes slots, même zone, même score — jamais un lead
fabriqué à la main) · `llm.py` extracteur+formuleur (Anthropic/Mock/Resilient,
dégradation gracieuse : jamais muet) · `guards.py` invariants en code · `scoring.py` lead + score 0–5 (⚠️ le barème est bâti autour d'un CRÉNEAU RÉSERVÉ : une
demande venue du formulaire plafonne donc à 2, urgence ou non — d'où le badge « Urgence »
à l'écran, qui ne dépend pas du score) · `produit.py` config PRODUIT — nom visible
(**Nelyo**) et expéditeur SMS unique (**nelyo**), contraintes AF2M vérifiées au
démarrage ; « Relais » reste le nom de CODE (repo, modules, tables) ·
`calendar_stub.py` règles agenda — et depuis R98 il REFUSE les plages déjà prises :
l'API lui passe `occupes` (RDV qui occupent + agenda propre de l'artisan), il ne
connaît toujours pas le dépôt, ce qui permettra de le remplacer par une lecture
Google/Outlook sans rien changer ailleurs ·
`temps.py` instants UTC vs heures de pendule (règle n°7), **et depuis le 29/10 les
PÉRIODES d'écran** : `fenetre()` résout « Ce mois / 3 mois / 12 mois / Tout » et la plage
libre en deux dates de pendule — un seul chemin de calcul, les raccourcis ne sont que des
préréglages ; `dans_fenetre()` est le pont pour un INSTANT (`Lead.debut_a`), là où
`Rdv.creneau["date"]` se compare directement. ⚠️ `DEFAUT = "tout"` et NON « Ce mois »
comme la maquette : un chantier se déclare APRÈS coup, donc celui de fin de mois se
déclare le mois suivant, et « Ce mois » affichait 0 € à qui venait de saisir son montant
(T21). À lire avant de toucher à une échéance · `version.py` la révision qui tourne
(`RELAIS_VERSION`, puis git, puis « inconnue ») — **module sans effet à l'import,
délibérément** : il vivait dans `serveur.py`, et l'éprouver y importait le câblage de
production, donc ouvrait une connexion Postgres (R93) · `nombres.py` nombres PRONONCÉS en toutes
lettres → chiffres (code postal, téléphone ; déterministe, jamais confié au LLM) ·
`communes.py` table des communes + normalisation, partagée par le contrôleur ET les
garde-fous · `config/dupont.json` persona de test de bout en bout ·
`config/assistant-vapi.json` la config de l'assistant VOCAL (voix, langue, ce qui fait
RACCROCHER, barge-in) — versionnée, poussée par `configurer_assistant_vapi.py`.

Pièges connus : les modèles à réflexion adaptative (Sonnet 5) comptent leurs tokens de réflexion
dans `max_tokens` (mettre large) et renvoient des ThinkingBlocks (ne lire que les blocs `text`,
cf. `_texte_de`). Timeout API court (10 s) : au téléphone on dégrade vite plutôt que d'attendre.

## Bases dev et prod (depuis le 09/09)

**Deux bases Supabase distinctes.** Le `.env` local pointe la DEV ; les variables de Render
pointent la PROD. Aucun code ne connaît cette distinction — c'est deux jeux de valeurs, et
c'est voulu : un `RELAIS_ENV` de plus serait une chose à se tromper en plus.

Ce qui protège n'est donc pas un nom mais **deux marqueurs posés DANS les bases** :
`relais_base_de_test` (consentement au truncate) et `relais_production` (refus définitif).
Si les deux sont présents, **la production gagne**. Pour viser une base autre que celle du
`.env`, passer les DEUX variables ensemble :

```bash
DATABASE_URL="…" DATABASE_URL_POOLER="…" python run_depot_pg.py --migrer --declarer-production
```

(les points d'entrée qui touchent la base chargent le `.env` SANS `override` : la ligne de
commande gagne. `chat.py` et `run_llm_eval.py` font l'inverse, mais ne touchent pas la base.)

## Hébergement — EN LIGNE depuis le 20/09

**<https://nelyo-api.onrender.com>** — `curl .../sante` dit la révision qui tourne ET le
dernier passage du cron. C'est la première chose à faire quand quelque chose semble faux.

⚠️ **`/sante` peut légitimement retarder sur `main`, et ce n'est PAS un échec de
déploiement.** Les deux services ont `rootDir: proto` : Render ne redéploie que si des
fichiers SOUS ce répertoire changent. Un commit qui ne touche que `docs/` ou `CLAUDE.md`
ne redémarre rien — c'est voulu (la doc n'a pas à couper le service). Donc avant de
conclure à une panne de déploiement, regarder si le commit touchait `proto/`.

`render.yaml` (racine) déclare les DEUX services : `nelyo-api` (web, uvicorn) et
`nelyo-worker` (cron, `*/10 * * * *`), **tous deux sur la branche `main`**. Arbitrage du
09/09 : **Render plutôt que Fly**, et le motif est le CRON — Fly ne planifie nativement
qu'à l'heure, donc il faudrait embarquer un ordonnanceur, alors que Render a le cron comme
type de service et que `worker.py` reste UN PASSAGE. Lire l'en-tête du fichier avant d'y
toucher : il porte les raisons de chaque réglage (palier payant obligatoire sinon le
conteneur s'endort et le premier tour de l'appel meurt ; `PYTHON_VERSION` épinglée en
3.13.15 parce que le défaut de Render est passé à 3.14 ; pas de `healthCheckPath` sur
`/sante`, qui interroge la base — un hoquet Supabase ne doit pas faire redémarrer l'app).

⚠️ **La table `artisan` de la PROD est vide, et doit le rester tant qu'il n'y a pas
d'onboarding.** `semer_artisans.py` est INUTILISABLE en production : les jetons de
`config/artisans.json` sont des jetons de dév documentés en clair dans le dépôt. Un
artisan réel entre avec un jeton GÉNÉRÉ. Depuis R94, une table vide n'empêche plus l'API
de démarrer — le nom du produit ne dépend plus d'avoir un client.

**Ce qui est en dur dans le fichier plutôt qu'en `sync: false` l'est exprès** :
`RELAIS_SMS=journal` (passer à `ovh` envoie de vrais SMS — ça doit être un commit qu'on
relit) et `RELAIS_MODEL` (une décision mesurée se versionne).

## Workflow git

Monorepo, branche `wip` pour l'encours, commit+push à chaque fin de session (2 machines).
`docs/` évolue dans les mêmes commits que le code qu'il spécifie.

**`main` DÉPLOIE, `wip` FABRIQUE** (20/09). Render se synchronise sur `main` : mettre en
production est un `git checkout main && git merge --ff-only wip && git push`, c'est-à-dire
un geste qu'on relit. Sans cette séparation, la sauvegarde de fin de session déploierait le
travail laissé à moitié sur l'autre machine.

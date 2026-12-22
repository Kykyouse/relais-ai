# Journal du projet Relais

> 3 lignes par session : fait / décidé / prochaine étape. Toute nouvelle conversation
> (Claude ou humaine) redémarre en lisant ce fichier + `docs/`.

---

# ÉTAT AU 22/12/2026 — à lire en premier

> **Ce bloc se REMPLACE, il ne s'empile pas.** Les entrées datées plus bas sont le journal
> chronologique (le pourquoi des décisions) ; ce bloc-ci est le où-on-en-est.

## En une phrase

Le produit s'appelle **NELYO** et **il tourne en ligne** :
<https://nelyo-api.onrender.com>, cron compris, sur une base de production séparée.
Depuis le 21/09 **un artisan s'inscrit sans commit ni redéploiement** : sa config vit en
base et s'édite dans `/admin`. La compréhension est au LLM sous contrat fermé, mesurée à
**68/70** au banc d'extraction et **57/57** en éval réelle ×3 ; **126 tests** de
non-régression. Il reste **un seul mur** : aucun numéro n'est joignable depuis la France.

> ⚠️ **ÉTAT RÉEL DE LA PRODUCTION AU 29/10 : à vérifier avant de rien croire du
> paragraphe ci-dessus.** Ce jour-là, toutes les routes touchant la base rendaient 500
> depuis plusieurs jours — connexion Postgres morte et jamais rouverte (R102, entrée
> datée). Le correctif est **commité sur `wip`, donc PAS déployé** : `main` sert encore
> le code fautif. Pour relever la prod tout de suite : *Manual Deploy → Restart service*
> sur `nelyo-api`. Pour qu'elle ne retombe plus : fusionner `wip` dans `main`.
> **Et `/sante` ne le dira pas** — il tombait AVEC la panne qu'il est censé signaler
> (dette ci-dessous). `curl .../connexion` répond 200 même base morte : ce n'est pas une
> preuve que le produit va bien.

Depuis le 26/10 le projet est **piloté depuis Claude Cowork** : le dépôt se lit et s'écrit
par le pont fichiers, et la suite de non-régression tourne dans son environnement cloud —
**107/107 rejoués le 26/10**, possible uniquement parce que R93 a rendu la suite
indépendante de toute clé et de toute base. Claude Code redevient un exécutant ponctuel,
sur ordre de mission écrit. Reste sur les machines de Geoffrey : `git` (commit/push),
les évals LLM réelles (la clé API ne voyage pas) et `run_depot_pg` (Supabase).

## Ce qui tourne (rejoué le 26/10 — y compris dans le cloud Cowork)

```bash
cd proto
python run_scenario.py                              # 126 tests, ~3 s — sans clé NI BASE (R93)
python run_extract_eval.py [--mock] [--only …]      # banc d'EXTRACTION : 68/70, p50 1131 ms
python run_llm_eval.py [--mock] [--n 3]             # éval appelant-simulé (19 personas)
python run_depot_pg.py [--migrer]                   # contrat du port contre Supabase
python creer_admin.py --identifiant <nom> [--ecrire] # le compte d'ADMINISTRATION
python semer_demo.py --telephone <num> [--ecrire]   # un artisan de démo + son historique
uvicorn serveur:app --port 8000                     # API HTTP (JAMAIS --reload)
python worker.py [--a-vide]                         # expiration + expédition (un passage)

curl https://nelyo-api.onrender.com/sante           # LA PROD : révision + dernier cron
```

⚠️ Sous un shell dont la console est en cp1252 (Git Bash sous Windows), préfixer
`PYTHONIOENCODING=utf-8` : sinon l'affichage plante sur les cadres Unicode, et un plantage
d'affichage ressemble à un échec de test.

## L'HÉBERGEMENT, fait le 20/09

| Quoi | Où |
|---|---|
| API + pages | `nelyo-api`, Render Frankfurt, palier `starter`, branche **`main`** |
| Cron | `nelyo-worker`, `*/10 * * * *`, **vérifié en ligne** (`il_y_a_min: 0`) |
| Base de PROD | Supabase `zovieyaqzqrfeztghjah`, **eu-central-1**, marqueur `relais_production` |
| Base de DEV | Supabase `gxoozjgpldnwhgpzdxes`, eu-west-1, marqueur `relais_base_de_test` |
| Révision déployée | `/sante` rend le SHA complet, alimenté par `RENDER_GIT_COMMIT` |

**`main` est ce qui tourne, `wip` est ce qu'on fabrique.** Render se synchronise sur `main` :
la mise en production est un merge qu'on relit, pas un `git push` de fin de session. C'est
le même raisonnement que `RELAIS_SMS=journal` en dur dans `render.yaml`.

⚠️ **La table `artisan` de la prod est VIDE, et c'est voulu.** Les jetons de
`config/artisans.json` sont des jetons de DÉV documentés en clair dans le dépôt : les semer
en production publierait des identifiants. Le premier artisan réel entrera par un parcours
d'onboarding, ou à la main avec un jeton généré — jamais par `semer_artisans.py`.

⚠️ **Plan gratuit Supabase = deux projets actifs.** Créer la base de prod a mis la dév **en
pause** (DNS qui ne résout plus, pooler qui répond `tenant/user not found`). Bouton
« Restore » dans le tableau de bord. Depuis R93, ça ne bloque plus `run_scenario.py`.

## Où en est chaque brique

| Brique | État | Vérifié contre |
|---|---|---|
| Agent conversationnel S0–S11, garde-fous, dégradation | ✅ | 97 tests mock + 32 convs LLM réelles + 13 appels vocaux |
| Compréhension confiée au LLM sous menu fermé (`actions.py`) | ✅ | banc d'extraction 68/70, p50 1131 ms, agent **Haiku 4.5** |
| Contraintes de disponibilité structurées (R83) | ✅ | banc, dont les 3 cas de portée de la négation |
| Cycle de vie du RDV, expiration, sérialisation de l'état | ✅ | mock + usage réel |
| Port `Depot` + adaptateur Postgres | ✅ | Supabase réel, contrat identique aux deux implémentations |
| API HTTP, 2 portes d'auth, 1 tour = 1 requête | ✅ | mock + **en ligne** |
| File sortante, plage de silence (21 h–8 h), réessais | ✅ | mock + usage réel |
| Adaptateur OVH | ✅ | SMS réellement reçu le 24/08 (`ovh:802084252`) |
| Connexion artisan par code SMS, boîte de validation, session | ✅ | mock + parcours réel bout en bout (R84) |
| Validation client par lien à un tap + page HTML sans JS | ✅ | mock + **page servie en ligne** (`/c/…` → « Lien expiré · Nelyo ») |
| Instants UTC vs heures de pendule (règle n°7) | ✅ | mock + migration 007 |
| Observabilité : révision déployée + dernier passage du worker | ✅ | **`/sante` en ligne**, R65 + R86 |
| Ce qu'on promet, on peut le tenir (R79 + R87) | ✅ | mock + invariant du verdict de l'éval, 19 personas |
| Adaptateur de la plateforme vocale (Vapi) | ✅ | mock + appels vocaux réels, RDV créés en base |
| **Hébergement : API publique + cron supervisé** | ✅ **20/09** | **`/sante` à travers l'URL publique** |
| **Entrée téléphonique depuis la France** | ⏳ **22/12** | compte Twilio payant, profil de conformité DÉPOSÉ, en relecture — le numéro s'achète après (entrée du 22/12) |
| **Onboarding : page d'admin, config éditable** | ✅ **21/09** | T13 + 2 mutations, et parcours réel en production |
| **Config en base + instantané sur l'appel** | ✅ **21/09** | migrations 011/012, vérifiées contre la prod |
| **Mode support : l'admin voit l'espace d'un artisan** | ✅ **21/09** | T14 + 2 mutations ; lecture seule STRUCTURELLE |
| **Espace artisan : la maquette appliquée** | ✅ **22/09** | jetons, typo et composants de `docs/maquette/` ; aucun composant absent |
| **Agenda PROPRE de l'artisan** | ✅ **22/09** | T15 ; migration 013, et ce qu'il inscrit bloque l'agent |
| **Anti-double-réservation** | ✅ **22/09** | R98 + mutation ; c'était un défaut EN PRODUCTION |
| **Trois portes vers la session artisan** (code SMS, mot de passe, lien) | ✅ **23/09** | T16 ; l'artisan s'enregistre dans son appareil et ne se reconnecte plus |
| **Écran « Assistant IA » : ce que la machine dit, mot pour mot** | ✅ **24/09** | T17 + 4 mutations ; l'accueil affiché EST `formule_accueil(cfg)` |
| **Écran Statistiques + issue de chantier (CA déclaré)** | ✅ **26/10** | T18 + contrat dépôt ; migration 015 (à appliquer : dev puis prod) |
| **Site vitrine : la page publique, servie sur `/`** | ✅ **29/10** | T19 + R101 ; rendue et REGARDÉE en 390/768/1280, clair et sombre |
| **Portail d'aperçu devant la vitrine** | ✅ **29/10** | T20 ; `RELAIS_VITRINE_MOTDEPASSE` — son ABSENCE = page publique |
| **Statistiques : période (Ce mois / 3 / 12 / Tout + plage libre)** | ✅ **29/10** | T21 ; défaut « Tout », parce que le CA se déclare APRÈS le chantier |
| **Agenda : mini-calendrier mensuel** | ✅ **29/10** | T22 ; feuilleter les mois ne déplace pas la semaine |
| **Canal FORMULAIRE : « Demandes » multi-canal** | ✅ **29/10** | T23 + migration 016 ; capte un prospect SANS numéro FR |
| **Qualification par SMS d'une demande écrite** | ❌ | suspendue à la RÉCEPTION de SMS (questions OVH) |
| **Mentions légales + confidentialité** (`/mentions-legales`) | ✅ **08/12** | T19 ; identité lue dans `config/produit.json` (extrait RNE du 20/11), hors portail |
| **Espace artisan sur téléphone** | ✅ **17/12** | T26 ; regardé à 390 et 320 px, bureau inchangé — **en ligne depuis le 17/12** (`1682293`) |
| **Retours d'Adélan : dimanche à l'agenda, rouge/vert/bleu, rail latéral, cloche** | ✅ **19/12** | T30 ; regardé à 390, 320 et 1280 px — **sur `wip`, pas déployé** |
| **Facturation (code)** | ❌ | rien de commencé |
| Éval LLM réelle, 19 personas × 3 | ✅ 57/57 le 09/09 | à rejouer après R94 |

## Le fait structurant de la période (01–02/09) : le curseur a bougé

R68, R70, R71 : trois défauts nés d'une liste de mots-clés dans `engine.py` qui tenait lieu
de compréhension. Geoffrey a tranché — on arrête d'allonger la liste. Depuis :

- chaque état expose un **menu d'ACTIONS fermé** (`actions.py`), l'extracteur rend UNE
  action ou `pas_clair`, le contrôleur valide contre le menu et les invariants ;
- le **contenu** d'une contrainte suit la même règle (R83) : le modèle remplit une structure
  au vocabulaire de NOMS (« jeudi », « matin »), le code convertit en jours et dates ;
- `engine.py` ne fait plus **aucune** correspondance de texte ;
- **une tournure ratée en appel réel devient une ligne d'éval, jamais une ligne de moteur.**

Corollaire mesuré : « Haiku est trop bête » était faux. Sur les tournures qui avaient cassé
le produit, Haiku fait le plein ; le défaut était à 100 % dans le contrat.

## Le fait structurant du 20/09 : les défauts d'INSTALLATION

R93 et R94 ont une propriété commune, et elle vaut plus que les deux correctifs :
**toute machine qui a déjà servi les masque.** Une suite qui exigeait secrètement une base ;
un nom de produit qui dépendait d'avoir au moins un client. Aucun des deux ne pouvait
apparaître ici — nos machines ont une base et des artisans depuis des semaines. Ils
attendaient la première installation, c'est-à-dire le moment où personne n'a encore d'outil
de diagnostic en face.

**Conséquence de méthode : répéter le démarrage d'un environnement NEUF est un test**, et
c'est celui que rien d'autre ne remplace. Les deux défauts sont tombés en important
`serveur.py` avec l'environnement de production, en local, avant de confier quoi que ce soit
à Render.

Deuxième leçon, de R94 : **un commentaire ne s'exécute pas.** La règle violée était écrite,
correcte, trois lignes au-dessus du code qui la contredisait.

## La maquette v5 (octobre) et l'écart qu'elle ouvre

`docs/maquette/nelyo-maquette.html` a bougé en octobre (5 versions, pilotées en Cowork) :

- « Appels » devient **« Demandes »**, multi-canal : appels / formulaire du site / emails
  (colonne Canal, filtres, qualification par SMS pour un prospect venu du formulaire) ;
- le **CA récupéré** devient la métrique reine (puis : RDV récupérés, chantiers gagnés,
  valeur moyenne d'un chantier, taux de transformation) — chiffres mis en COHÉRENCE
  interne le 25/10 (18 750 € = 9 chantiers × 2 083 €, funnel 158→106→24→22→9) ;
- **page d'accueil publique complète**, structure inspirée du concurrent monstandard.ai
  (analysé le 25/10) : démo à écouter / appeler / être rappelé, section ROI comparative,
  témoignages chiffrés, bloc confiance (UE, IA annoncée, « vous gardez la main »,
  « jamais de prix inventé »), FAQ, bandeau final. La maquette S'OUVRE sur le site
  vitrine ; « Se connecter » entre dans l'app, « Se déconnecter » en sort ;
- **agenda** : calendrier mensuel interactif (clic sur une date → la semaine se recale) ;
- **statistiques** : sélection libre de période « du … au … » (calendrier de plage),
  les raccourcis Ce mois / 3 mois / 12 mois / Tout ne sont que des préréglages.

**L'écart à trancher avant de coder les statistiques** : la décision du 22/09 dit
« aucun chiffre inventé — le produit s'arrête au rendez-vous validé et n'apprend jamais
si le chantier a eu lieu ni ce qu'il a rapporté ». La maquette v5 fait du CA récupéré la
métrique reine. Les deux ne tiennent ensemble qu'avec une brique nouvelle : **l'artisan
confirme le chantier gagné et son montant** (carte « Chantier gagné ? » après le RDV,
montant optionnel). Sans elle, l'écran Statistiques mentirait avec aplomb — exactement
ce que T17 interdit. À décider : cette brique, ou une métrique reine qui s'arrête au
RDV validé.

Veille au passage : monstandard.ai vend 197–497 €/mois + setup 297–997 € + minutes
comptées ; le « 149 € tout compris, illimité, sans setup » de Nelyo est un angle frontal.
Eux ont le transfert d'urgences en direct (à évaluer pour la V2) et un blog SEO
(« standard téléphonique plombier » — sujet pour le cousin).

## Ce qui est encore un double (et non un manque caché)

- **Voix, entrée téléphonique** : l'adaptateur est écrit et éprouvé, des appels réels ont
  produit de vrais RDV. Mais le numéro provisionné est un gratuit Vapi « US national use » :
  un mobile français reçoit une tonalité occupée. Il faut un numéro **Twilio** (entrant
  international) importé dans Vapi, et le registre `artisan` mis à jour — sans ça,
  `artisan_de_l_appel` ne trouve pas le numéro composé et **l'appel meurt en silence**.
- **Réception SMS** : n'existe pas. Trois questions à poser à OVH avant d'écrire une ligne
  (coût des entrants, traitement du STOP, polling ou callback).
- **`CalendarStub`** : applique les vraies règles d'agenda sans calendrier branché. Ce n'est
  **pas** un cas dégradé — c'est le cas de l'artisan sans agenda numérique.
- **Pas de push** : la relance artisan est mise en file, jamais délivrée.
- ~~**Onboarding**~~ — **réglé le 21/09.** `/admin` crée un artisan avec un jeton généré
  et une config éditée en base. `semer_artisans.py` reste inutilisable en production (ses
  jetons sont publics) et n'a plus de raison d'y servir.
- **`EnvoyeurJournal` est le défaut** (`RELAIS_SMS=journal`, en dur dans `render.yaml`) :
  rien ne part, mais depuis R84 tout ce qui partirait est IMPRIMÉ en entier.
- **Plateforme, ce qui manque encore** : tableau de bord et statistiques, facturation
  (la colonne `etat_abonnement` existe, rien ne la fait bouger), agenda, site vitrine. La
  config est éditable depuis le 21/09, mais par l'ADMIN — pas encore par l'artisan.
  Arbitrage du 20/09 maintenu : c'est un mur de SCALE, pas de fonctionnement.

## Décisions verrouillées

- **Le LLM ne décide jamais ce qui ENGAGE** — **mais c'est lui qui COMPREND**, dans un
  vocabulaire que nous possédons.
- **L'artisan valide toujours** (pas d'auto-validation en V1), annonce IA en ouverture,
  téléphone confirmé avant tout RDV.
- **Un numéro que la plateforme nous donne est une PROPOSITION, pas une confirmation** (R81).
- **Demander un CHAMP est verbatim ; RÉPONDRE à quelqu'un reste au formuleur** (R76).
- **Jamais de repli « on vous rappelle » tant que l'appelant coopère** (R72).
- **Une décision terminale ne se prend jamais sur une donnée non relue** (R54).
- **Dater ce qui tourne est une DONNÉE, pas un raisonnement** (R65, R86) — et c'est ce qui
  a rendu la vérification du déploiement immédiate le 20/09.
- **Ne dire que ce qui est SÛR** (R79, R85).
- **Pas de streaming des sorties gardées.**
- **Délais de validation : 24 h / 2 h en heures réelles. L'échéance fait foi, pas le passage
  du worker.**
- **Un horodatage est un INSTANT en UTC ; une heure de config est une heure de PENDULE.**
- **SMS strictement sortant**, confirmation client possible en vocabulaire fermé (OUI/NON).
- **Expéditeur SMS UNIQUE, déclaré sous NOTRE société.**
- **Deux portes d'authentification distinctes**, et **l'API ne décide jamais**.
- **Un banc qui compte une bonne réponse comme une faute est pire qu'un banc absent.**
- **`main` déploie, `wip` fabrique** (20/09).
- **Ce qui doit être éprouvable sans base ne connaît pas de base** (R93, 20/09) : le câblage
  de production n'entre jamais dans le processus de test.
- **La CONFIG vit en base, et chaque appel garde la sienne** (21/09). Ce qui répond à
  « qu'est-ce que l'agent savait pendant CET appel ? » n'est plus l'historique git mais
  `appel.config_utilisee`, figée à l'ouverture. Les `config/*.json` sont des MODÈLES.
- **Un formulaire supprime la relecture humaine ET la suite de tests** : tout ce qu'il
  écrit doit être validé côté serveur, et les exigences se DÉRIVENT du modèle plutôt que de
  se lister à la main — une liste écrite à la main vieillit en silence.
- **L'ADMIN est un sujet distinct de l'artisan** : sa table, sa session, son cookie, son
  mot de passe. Ce n'est pas un client du produit, c'est celui qui le tient.
- **Le mode support est en LECTURE SEULE, et structurellement** (T14) : l'identité
  d'emprunt n'entre pas dans `artisan_authentifie`. Le refus ne vient pas d'une
  vérification qu'on pourrait oublier d'écrire, mais de ce que cette identité n'existe
  pas sur le chemin des actions. Agir un jour sera une décision séparée, avec ses
  propres garanties (qui est notifié, comment l'historique l'enregistre).
- **L'ESPACE ARTISAN N'EST PAS LA PAGE CLIENT** (21/09). Le client voit une page, une
  fois, sur un téléphone ; l'artisan revient tous les jours, souvent sur un PC, et doit
  pouvoir s'orienter. Deux enveloppes distinctes — un gabarit partagé en trahit un.
- **`docs/maquette/nelyo-maquette.html` EST LA CIBLE VISUELLE** (22/09), pas une
  inspiration : jetons, typographie, composants et navigation en sont repris tels quels.
  Deux écarts assumés — polices AUTO-HÉBERGÉES (un chargement Google transmet l'IP de
  chaque artisan ET de chaque client à un tiers) et pas de JavaScript (chaque vue est
  une URL). **Et aucun chiffre inventé** : la maquette montre « 4 850 € récupérés »,
  « ×32 votre abonnement », « 38 % de conversion » — le produit s'arrête au rendez-vous
  validé et n'apprend jamais si le chantier a eu lieu ni ce qu'il a rapporté.
- **NELYO EST UN AGENDA À PART ENTIÈRE** (22/09). Google et Outlook sont une
  synchronisation optionnelle, jamais la condition. L'artisan sans agenda numérique est
  le cas COURANT, et c'est lui qui n'a aucun autre filet — c'est pourquoi
  l'anti-double-réservation vit chez nous (R98) et que l'artisan peut inscrire ses
  propres engagements (T15).
- **`OCCUPENT` n'est pas le complément de `TERMINAUX`** (R98) : un RDV VALIDÉ est
  terminal et occupe sa plage ; un refusé ou un expiré la rend.

## Dettes et décisions ouvertes

1. **Les deux échecs permanents du banc (68/70)** sont des violations DÉTERMINISTES du
   modèle sur le numéro. Renforcer le prompt n'y change rien — mesuré. Seul
   `_numero_suspect` protège.
2. **Petites dettes de conversation**, toutes vues en appel réel : dire quelque chose quand
   une contrainte ne change rien ; la phrase de clarification mal formée (« saisi. demain
   entre… ») ; la commune jamais prononcée quand seul le code postal a validé la zone.
3. **Consignés, non corrigés** : le push artisan dit « client prévenu » alors que le SMS
   n'est qu'en file ; `rdv.creneau` ne porte pas `label_parle`.
4. **Premier calendrier à brancher** — tranché par les interviews terrain du cousin. L'OAuth
   Google est volontairement non lancé.
5. **`FOR UPDATE SKIP LOCKED`** quand plusieurs workers tourneront.
6. **Worker de rattrapage** pour les RDV décidés dont le SMS n'a pas été mis en file.
7. **Couvrir `appel_muet` (S9)** — la dernière des six issues que personne n'emprunte.
8. **Rejouer l'éval ×3 après R94.** La dernière mesure (57/57) date du 09/09, avant R93/R94.
9. **La série `T<n>` désigne DEUX choses** et le sait : les personas d'éval
   (`run_llm_eval.py` : `T17_commune_deformee`) et les écrans du produit
   (`run_scenario.py` : `T17_page_assistant`). La collision est antérieure à
   aujourd'hui — T13 à T16 la portent déjà — et elle n'a aucun effet à l'exécution
   (deux fichiers, deux registres). Elle coûte à la LECTURE : « T16 » ne désigne pas
   la même chose selon la phrase. Renommer la série des écrans (`E<n>` ?) est un
   geste mécanique, à faire d'un coup ou pas du tout.
10. **Séquence externe, côté cousin** : INPI/marque → domaine (candidat `nelyo-ia.*`, **pas
   acheté**) → structure & Kbis → Sender ID OVH (~72 h). Le jour du domaine propre,
   renseigner `RELAIS_BASE_URL` sur `nelyo-api` : le repli `RENDER_EXTERNAL_URL` s'efface
   tout seul.
11. ~~« CA récupéré » vs « aucun chiffre inventé »~~ — **tranché et codé le 26/10**
   (Geoffrey : « fais la brique ») : le CA est une DÉCLARATION de l'artisan (migration
   015, T18). Reste à ÉTENDRE : période « du … au … » de la maquette, et un rappel
   doux (push/SMS) quand des RDV passés attendent leur déclaration.

## Prochaine étape

1. **Un numéro joignable depuis la France** — désormais **le seul mur**. Acheter chez
   Twilio, importer dans Vapi, pointer l'assistant sur
   `https://nelyo-api.onrender.com/voix/vapi/chat/completions`
   (`configurer_assistant_vapi.py --url …`, qui exige une URL publique — elle existe enfin),
   et inscrire le numéro dans la table `artisan`. Le compte Twilio portera le dossier ARCEP.
2. ~~Un premier artisan en production~~ — **fait le 21/09** : `/admin` le crée, jeton
   généré et config en base.
3. **Finir le chantier voix** : `endCallPhrases`, barge-in (`stopSpeakingPlan`), latence
   mesurée sur un appel complet à travers Render (et non plus un tunnel).
4. **Rejouer l'éval ×3** (dette n°8).
5. Puis, par valeur décroissante : les petites dettes de conversation, la plateforme
   (onboarding, dashboard, facturation, agenda), `appel_muet`, le worker de rattrapage.
6. ~~Trancher l'écart « CA récupéré »~~ — **fait le 26/10** (voir l'entrée datée) :
   appliquer la migration 015 en dev (`run_depot_pg --migrer`) puis en prod au
   prochain déploiement. ⚠️ **TOUJOURS PAS APPLIQUÉE au 29/10** : la base de DEV
   (`ucqtisaagmxbtulbzzqn`) est EN PAUSE — DNS qui ne résout plus sur l'hôte direct,
   `tenant/user not found` sur le pooler. C'est le symptôme connu du plan gratuit à
   deux projets actifs. Bouton « Restore » dans Supabase, puis `--migrer`.
7. **RELEVER LA PRODUCTION** — la plus urgente. Le correctif R102 est sur `wip` ;
   `main` sert encore le code qui ne rouvre jamais sa connexion. Dans l'ordre :
   *Restart service* sur `nelyo-api` (immédiat), puis fusionner `wip` dans `main`.
8. **`/sante` doit survivre à la panne qu'il surveille.** Il rendait un 500 nu, sans
   un mot sur la cause, exactement quand il fallait qu'il parle. Il doit TOUJOURS
   répondre, en disant que la base est injoignable plutôt qu'en mourant avec elle.
9. ~~Le pool de connexions~~ — **fait le 08/12** (`psycopg_pool`, min 1 / max 4,
   fuseau posé par `configure`, R102 rejoué contre un faux pool, et contrat ✅ contre
   la base de dév restaurée).
   R102 rend la connexion unique survivable, pas concurrente : deux requêtes simultanées
   se partagent encore la même session Postgres. À faire avant le premier trafic réel.
10. ~~Le site vitrine~~ — **fait le 29/10**. ~~Mentions légales~~ — **faites le
   08/12**, la micro-entreprise existant depuis le 16/11. Restaient deux choses
   que le code ne pouvait pas trancher, et qui conditionnent sa MISE EN AVANT :
   les **mentions légales** (raison sociale, SIRET, hébergeur — obligatoires pour un
   site qui présente une offre commerciale, d'où un pied de page sans liens morts
   plutôt qu'un gabarit à trous), et le fait que **la page vend un service dont
   l'entrée téléphonique française n'existe pas encore** (dette n°1). La page est
   servie ; diffuser son adresse est une décision qui attend ces deux-là.

En parallèle, à préparer sans coder : la **réception SMS** (révision OUI/NON), une fois les
trois questions OVH tranchées.

### Le contrat Vapi, tel que mesuré (à ne pas re-supposer)

| Fait | Conséquence |
|---|---|
| **`call.id`** : UUID à la racine, stable sur tout l'appel | La clé existe : l'adaptateur est une traduction de formats vers `/webhooks/appel/{id}/tour`. |
| `"stream": true` — **une réponse d'un bloc reçoit 200 et n'est JAMAIS prononcée** | SSE obligatoire. Gardes sur le texte ENTIER, puis un seul morceau + `[DONE]`. |
| `Authorization: Bearer`, aucun en-tête personnalisé | `RELAIS_WEBHOOK_SECRET` va dans le champ « API Key » de Vapi. |
| Vapi appelle `POST <url>/chat/completions` | Déclarer le suffixe, pas l'URL nue. |
| Tout l'historique est renvoyé à chaque tour, message système compris | **L'ignorer entièrement** : notre état vit dans le dépôt, le prompt vient de notre moteur. |
| **Aucun `firstMessage`** côté tableau de bord | L'annonce IA doit sortir de NOTRE moteur (règle n°5). |
| Un appel WEB ne porte aucun numéro appelant — mesuré | La proposition du numéro (R81) ne vaut que sur un appel téléphonique réel. |
| `metadata.assistantTurnInterrupted`, `startSpeakingPlan.waitSeconds = 0.4` | Barge-in détectable ; 0,4 s de silence toléré. |

Le mode d'emploi des sondes et le détail de la récolte du 25/08 sont dans les entrées
datées ; l'en-tête de `vapi.py` porte le format de fil SSE. **Les lire avant de toucher au
chantier voix.**


---

## 22/12 — Twilio : compte payant et profil de conformité déposé

**Fait** (par Geoffrey, dans la console Twilio). Le compte d'essai ne donnait pas accès
aux enregistrements réglementaires : il a été passé en payant (premier rechargement de
20 $, un solde prépayé et non un abonnement), puis le **profil de conformité** exigé
avant tout achat de numéro a été créé et soumis. **En relecture** : 2 à 5 jours ouvrés
d'après Twilio, plutôt début janvier avec les fêtes. Le suivi est dans Trust Hub.

**Ce qui a été déclaré — à redonner À L'IDENTIQUE si Twilio redemande un dossier pour
le numéro lui-même :**

| Champ | Valeur | Pourquoi |
|---|---|---|
| Type de profil | **Business** | « verified business documentation » : on a l'extrait RNE et le SIREN. « Individual » vise l'usage sans justificatif d'entreprise |
| Friendly name | Nelyo | étiquette interne au compte, pas vérifiée |
| Business title / Job position | Owner | entreprise individuelle |
| Business identity | **Direct customer** | le numéro reste le NÔTRE, reçoit des appels RENVOYÉS, et les SMS partent sous l'expéditeur unique « nelyo » (25/08). « ISV » imposerait un dossier par artisan |
| Legal business name | LETON Geoffrey Kevin Devy | mot pour mot la ligne « Nom, Prénom(s) » de l'extrait RNE du 20/11 — les TROIS prénoms |
| Registration ID type | registrationNumber | ni SIREN ni SIRET dans la liste ; `CompanyNumber` est britannique, `CorporateIdentityNumber` indien |
| Registration number | 132936402 | le SIREN, sans espaces |
| Industry / Company type | Technology / Sole Proprietorship | APE 6201Z ; entreprise individuelle |
| Website | `https://nelyo-api.onrender.com/mentions-legales` | voir ci-dessous |

**Décidé : l'adresse donnée est celle des MENTIONS LÉGALES, pas la racine.** La racine
est derrière le portail d'aperçu — un relecteur y verrait « Aperçu privé » et un mot de
passe. Ouvrir la vitrine pour l'occasion la rendrait indexable (T20 lie les deux) alors
qu'elle vend une offre que personne ne peut encore joindre, et que `contact@nelyo.fr`
n'était pas relevé au 08/12. Les mentions légales, elles, sont publiques (T19) et sont
la seule page qui relie « Nelyo » au nom et au SIREN du dossier. D'où le commit
`f410d31` : l'éditeur s'y lit désormais « LETON Geoffrey Kevin Devy », comme sur
l'extrait. **Si Twilio refuse en demandant un vrai site, c'est là qu'on ouvrira la
vitrine.**

**TVA — pas tranché, à voir avec le SIE.** Micro-entreprise en franchise en base : pas
de numéro intracommunautaire, le champ est resté vide et l'upgrade passe sans. Mais une
entreprise française qui achète un service à un prestataire d'un autre État de l'UE
(Twilio facture depuis l'Irlande) est en principe tenue d'en demander un et de déclarer
elle-même la TVA sur ces achats, franchise ou non. Coût identique dans les deux cas
(20 %, non récupérable) ; c'est une question de conformité, pas d'argent. À demander
par la messagerie de l'espace professionnel, puis à saisir dans Billing Preferences.

**Prochaine étape, quand le profil est approuvé :**

1. acheter un numéro français **local ou national (09), PAS un mobile** — Twilio réserve
   les 06/07 aux échanges entre personnes et y interdit les appels automatisés ;
2. l'importer dans Vapi, pointer l'assistant dessus (`configurer_assistant_vapi.py`) ;
3. l'inscrire dans la table `artisan` — sans ça `artisan_de_l_appel` ne trouve pas le
   numéro composé et l'appel meurt en silence ;
4. un appel réel depuis un mobile français : le premier de bout en bout depuis la
   France, et la fin du « seul mur ».

Regarder au passage la recharge automatique du solde : sans elle, un solde à zéro coupe
le numéro.

---

## 19/12 — Les retours d'Adélan sur l'espace artisan (T30)

**Fait** (sur `wip`, PAS déployé). Adélan a utilisé l'espace sur son téléphone et
envoyé onze remarques. Cinq sont faites, verrouillées par **T30** et regardées à 390,
320 et 1280 px :

- **le dimanche existe à l'agenda.** C'était un défaut, pas un goût : le formulaire
  ACCEPTAIT un chantier le dimanche, la semaine s'arrêtait au samedi, et le bloc
  n'apparaissait nulle part. Sept jours ; le dimanche reste hachuré « fermé » ;
- **rouge = urgence, vert = validé, bleu = en attente de validation**, à l'agenda.
  L'urgence est une classe EN PLUS (`e-urg`) : elle prend la couleur, le trait garde
  le statut (pointillé = en attente) ;
- **pas de mode sombre sous 941 px** — dans le SOCLE, donc pour toutes les pages ;
- **l'activité récente derrière une cloche**, sur téléphone (`<details>`, pas de JS) ;
- **la navigation mobile est un rail d'icônes sur le côté** (54 px), plus une barre
  en bas. À 320 px il reste 238 px de contenu : les champs de date passent à un par
  ligne.

**Pas fait, et pourquoi — à trancher avec Adélan.** « Pouvoir désactiver
l'assistant comme sur PC », « Facturation pareil », « Assistant IA / Statistiques à
l'identique du PC » : le site réel sert le MÊME balisage au téléphone et au bureau,
donc rien n'y diffère. Ce qu'il compare est très probablement la MAQUETTE v5, qui
porte un interrupteur « Assistant actif », des boutons « Modifier » et une page
Facturation remplie de données fictives. Aucun des trois n'existe dans le produit, sur
aucun écran — décisions des 22/09, 24/09 (T17) et 26/10 (T18). L'interrupteur n'est
pas de l'affichage : il faut décider ce qu'entend l'appelant quand l'assistant est
coupé.

**Interprétations à confirmer.** Urgence ET validé = rouge à trait plein (la couleur
suit l'urgence). Le mode sombre est retiré sur téléphone pour TOUTES les pages (vitrine
et pages du client comprises), pas seulement l'espace. Le code couleur n'a été appliqué
qu'à l'agenda — l'accueil et Demandes gardent le leur.

**Le soir : la vitrine respire** (sur `wip`, PAS déployé). Geoffrey, en montrant
monstandard.ai : « le leur est plus épuré et ça respire plus ». Seule la MISE EN PAGE
de `/` a changé — les textes, que T19 garde, n'ont pas bougé : fond blanc, titres
centrés, 104 px d'air par section (56 avant), cartes sans ombre, boutons en pilule,
les deux bandeaux marine (preuve, calcul) passés en clair, FAQ en lignes, pictogrammes
au trait à la place des emojis. Repris de leur page : le rythme et la structure. PAS
repris : leurs textes, leurs photos, et ce que T19 interdit chez nous (vidéos, extrait
audio, ligne de démo, « jusqu'à 2 600 € récupérables »). Regardé à 1280 et 390 px.

---

## 17/12 — L'espace artisan sur téléphone, regardé à 390 px (T26)

**Fait.** Chaque écran de `/app` capturé dans un cadre de 390 px puis de 320 px (aperçu
local + Chrome sans tête ; un cadre et non une fenêtre, Chrome refusant de descendre
sous 500 px de large). Six défauts, verrouillés par **T26** :

- **deux impasses** : « Mon compte » et « Se déconnecter » vivaient dans la barre
  latérale, que le bloc responsive masque — sur téléphone on ne pouvait ni changer son
  mot de passe ni sortir. L'avatar du haut est devenu un lien, et la page porte la sortie
  (`.sortie`, masquée tant que la barre latérale existe) ;
- **Demandes** : sous 640 px une demande est une CARTE (même balisage, le tableau passe
  en `display:block` et la ligne en grille à zones). Les colonnes sont désignées par
  leur classe (`c-motif`, `c-commune`…) et plus par leur rang ;
- tuiles en 2 × 2, boutons à hauteur de doigt, « Valider » sur toute la largeur, champs
  à 16 px (sinon iOS zoome au focus), fil d'activité sur deux lignes ;
- **Agenda** : la semaine PASSE DEVANT le mini-calendrier, un jour vide tient sur une
  ligne, les champs d'ajout sont enfin habillés (ils n'avaient aucune règle, bureau
  compris), et « 14 déce » devient « 14 déc. » (`MOIS_COURTS_FR`).

**Décidé.** Le calendrier après la semaine, sur téléphone — l'inverse du choix du 29/10.
Motif : on ouvre l'agenda pour savoir ce qu'on a aujourd'hui, et le calendrier en tête
mettait le RDV du jour sous le pli. À confirmer par Geoffrey à l'usage.

**Suite le même jour (T27).** Les motifs ne s'affichent plus en clé brute :
`pages.libelle_prestation` (« devis_sdb » → « Devis salle de bain ») sert Demandes,
l'agenda, les statistiques ET « Assistant IA », qui avait son propre `replace` — une
clé hors table retombe sur sa forme lisible, un texte libre n'est pas touché. La
connexion, l'écran du code et « Action impossible » quittent l'ancien habillage pour la
carte Nelyo (`_page_sas`, feuille du portail) ; `_page_app` n'a plus d'appelant et
disparaît. Au passage, T16 lisait l'INTRODUCTION à la place du message d'erreur (même
classe `raisons`, placée avant) : l'erreur a sa classe `refus`, et le verrou verrouille.

**Fin de journée (T28) : un seul habillage.** Geoffrey : « aligne ». Les pages du
client (`/c/…`) et `/admin` quittent la feuille d'avant-maquette. `_SOCLE_NELYO` remonte
EN TÊTE de `pages.py` et toutes les feuilles en héritent ; `_STYLE` et `_STYLE_APP`
disparaissent, et avec eux deux blocs de mode sombre écrits à la main (le socle le
porte). La page du client garde le nom de SON artisan en tête et Nelyo en simple
signature — pas de logo du produit au-dessus de l'artisan. Les noms de classes de
l'admin n'ont pas bougé. Une maquette mobile partageable (canevas Design, six écrans)
a été faite le même jour à partir du rendu réel.

**Pas touché, vu au passage.** Six onglets en bas dont « Facturation », qui est une
page à venir.

**Déployé le 17/12 en fin de journée.** `main` ← `wip` en avance rapide, six commits
dont le pool de connexions (R102, `cea863f`) qui attendait depuis le 08/12. Aucune
migration. `/sante` rend `1682293`, base joignable, schéma à jour ; `/connexion` sert
la carte Nelyo. Le bloc d'alerte du 29/10 en tête de ce fichier est donc PÉRIMÉ sur
son point principal (le correctif est en ligne) — à retirer à la prochaine réécriture
du bloc d'état.

**La démo se rafraîchit (T29).** `semer_demo.py --ecrire --rafraichir` rejoue les
appels qui réservent sur le compte de démo EXISTANT, contre sa config en base, sans
écrire la ligne `artisan` — avant, rafraîchir voulait dire supprimer le compte (mot
de passe et sessions perdus). N'ajoute rien tant qu'il reste des RDV à valider. Fait
une première fois à la main sur la prod le 17/12 : deux RDV frais sur `demo-nelyo`.

**Prochaine étape.** Regarder sur un vrai téléphone, en ligne.

## 08/12 — La micro-entreprise existe : les mentions légales, et ce qui s'achète sans argent

Cinq semaines sans session. Geoffrey revient avec l'extrait RNE : entreprise individuelle
immatriculée le 16/11/2026, SIREN 132 936 402, siège à Juvisy-sur-Orge. C'est ce qui
bloquait les mentions légales depuis le 29/10 — « des informations que le dépôt n'a pas et
qu'on n'invente pas ».

D'abord, la production : saine après cinq semaines (`ok`, base joignable, schéma à jour,
cron à l'heure). R102 a tenu — c'est la première période d'inactivité longue depuis la
panne du 29/10, et la connexion s'est rouverte seule. Un détail réparé au passage : le
« déploie » du 29/10 avait fusionné sans pousser (le push avait expiré), `main` était en
retard d'un commit. Poussé.

**`/mentions-legales`** : éditeur, SIREN/SIRET, siège, directeur de publication,
hébergeur (Render, serveurs à Francfort ; données Supabase, Francfort), et une section
confidentialité. Trois décisions :

- **l'identité vit dans `config/produit.json`**, sous `editeur`, et `produit.charger`
  refuse un éditeur incomplet. Rien n'est tapé dans la page — une mention légale à trous
  passerait pour une vraie ;
- **la page est HORS du portail d'aperçu**. Une obligation ne se cache pas derrière un mot
  de passe, et quelqu'un qui reçoit un SMS de Nelyo doit pouvoir lire qui l'envoie sans
  avoir été invité. T19 le vérifie avec un rideau tiré ;
- **la confidentialité ne promet que ce que le produit fait**. Pas de durée de
  conservation chiffrée : le code n'en applique aucune, et l'écrire affirmerait un
  effacement qui n'a pas lieu. Données dans l'UE, suppression et export sur demande —
  c'est ce que la vitrine promet déjà. Pas de numéro de TVA : franchise en base. Pas de
  CGV : il n'y a pas encore de contrat à faire signer.

Le contact (`contact@nelyo.fr`) passe aussi dans la config produit, et TOUS les boutons
pointent dessus — vitrine, portail, formulaire, mentions légales. Il n'existe toujours
pas : le domaine n'est pas acheté, et Geoffrey n'a pas de fonds pour l'instant.

### Le pool de connexions, enfin

Promis par la docstring de `DepotPostgres` depuis le premier jour, rendu survivable par
R102 le 29/10, là le 08/12 : `psycopg_pool.ConnectionPool`, **min 1 / max 4**. Petit
exprès — Supabase gratuit plafonne à une soixantaine de connexions pour TOUT le projet,
et l'API, le cron et les scripts en prennent chacun ; un pool de vingt aurait l'air
sérieux et ferait tomber le cron sur « too many clients ».

Ce qu'il change : l'API sert ses requêtes dans un pool de threads, et deux écrans ouverts
en même temps se partageaient UNE session Postgres — donc un curseur. Chaque opération
emprunte désormais la sienne. Une connexion morte pendant la nuit est écartée **au prêt**
(`check`), pas découverte par la requête qui tombe dessus. Et `set time zone 'UTC'` est
posé par `configure` sur chaque connexion neuve : le piège de R102 devient
structurellement impossible à oublier.

La règle de R102 survit telle quelle — on rejoue les lectures coupées en vol, jamais les
écritures — et R102 est rejoué contre un **faux pool** injecté par la couture
`_ouvrir_pool`, qui réduit `ConnectionPool` à ses trois garanties. Les deux verrous
mordent toujours (sans `configure`, sans rejeu).

`depot.cx` n'existe plus ; les scripts qui parlaient SQL eux-mêmes (`semer_demo._effacer`,
l'hôte affiché par `creer_admin`) passent par `depot.connexion()`, qui emprunte et rend.

**Éprouvé contre un vrai Postgres** une fois la base de dév restaurée : contrat du port
✅, worker d'expiration ✅, via le pooler Supabase. C'est le passage qui avait attrapé la
clé étrangère le 29/10 ; le pool l'a franchi du premier coup.

### Ce qui s'avance sans débourser, et ce qui attend

Geoffrey : « j'ai pas accès à quelconque fonds actuellement ». L'inventaire honnête :

| Gratuit, à faire maintenant | Coût réel |
|---|---|
| Compte Twilio + dossier réglementaire français (pièce d'identité, justificatif, RNE) — la validation prend des jours, le numéro s'achète après | 0 € jusqu'à l'achat du numéro (~1,35 $/mois) |
| Demande de Sender ID « nelyo » chez OVH (Kbis/RNE) — ~72 h de validation | 0 € (les crédits SMS existent déjà) |
| Les trois questions OVH sur la réception de SMS | 0 € |
| Une boîte de contact temporaire (une adresse existante) à la place de `contact@nelyo.fr` | 0 € |
| Côté code : le pool de connexions, la page de login honnête, T26 pour le rappel de déclaration | 0 € |

Ce qui attend l'argent : le domaine (~10 €/an), le numéro Twilio (~1,35 $/mois puis
~0,15 $/min tout compris), l'éval LLM ×3 (quelques euros de clé API), la marque INPI.

---

## 29/10 (fin) — `main` déployé, et la période des statistiques

### La mise en production

`main` fusionné et poussé : **révision `6777138` en ligne**, worker à l'heure, racine à
200. Sont partis d'un coup R102 (la connexion qui se rouvre), la vitrine, le portail
d'aperçu, et T18 + R100 de Fable qui n'avaient jamais quitté `wip`.

Avant ça, le redémarrage manuel du service avait bien relevé la prod — Geoffrey a cru
que non parce que `/sante` continuait d'afficher `6abaa63` : un *restart* relance le
processus, il ne change pas le code servi. **La révision déployée et l'état de santé
sont deux questions distinctes, et `/sante` répond aux deux ; encore faut-il lire la
bonne ligne.**

⚠️ **La vitrine est en ligne et PUBLIQUE** : `RELAIS_VITRINE_MOTDEPASSE` n'est pas posée
côté Render. Le portail existe, il n'est pas armé. Et les mentions légales manquent
toujours.

### La période des statistiques (T21) — où le défaut comptait plus que le filtre

Première des trois nouveautés de la maquette v5 reprises (ordre choisi par Geoffrey :
période → mini-calendrier → Demandes). Quatre raccourcis et une plage libre, résolus par
`temps.fenetre` en **deux dates de pendule** : les raccourcis ne sont que des
préréglages, il n'y a donc qu'un seul chemin de calcul. La plage libre est un formulaire
GET à deux `input type="date"` — la maquette ouvrait un calendrier en JavaScript, et
l'espace artisan n'en a pas (écart assumé n°2) ; le sélecteur natif fait le même travail,
et chaque période reste une URL qu'on peut mettre en favori.

**Le vrai sujet n'était pas le filtre, c'était son défaut.** La maquette met « Ce mois ».
Appliqué tel quel, **T18 est tombé** — et pas par accident de test : sa pendule avance de
30 jours entre le chantier et la consultation, ce qui est le déroulé normal. On borne sur
la date du CRÉNEAU, et un chantier se déclare après coup : tout chantier de fin de mois se
déclare au mois suivant. L'artisan qui venait de saisir « 1 480 € » rouvrait l'écran et
lisait **0 €** — sur la seule page qui répond à « qu'est-ce que ça me rapporte ? », juste
après le geste qu'elle existe pour encourager. D'où `temps.DEFAUT = "tout"`.

C'est la deuxième fois en deux jours qu'un test attrape une décision de produit plutôt
qu'un bug de code. La maquette n'avait pas tort : ses données sont fictives et datées
d'aujourd'hui, et « Ce mois » est le bon défaut pour un tableau de bord dont les chiffres
sont toujours récents. Elle ne pouvait pas savoir que la déclaration est décalée.

Deux autres décisions, prises en écrivant :

- **La liste « Chantier gagné ? » ignore la période**, et l'écran le dit (« toutes
  périodes confondues »). Ce n'est pas un chiffre, c'est une TÂCHE : la restreindre
  cacherait les chantiers les plus anciens, donc exactement ceux qu'on a oublié de
  déclarer. Sans la mention, elle contredirait le total juste au-dessus et on
  chercherait l'erreur dans les chiffres.
- **Une saisie fautive se voit.** Dates inversées ou illisibles : retour au défaut ET un
  message. Inverser en silence serait une politesse mensongère — l'écran afficherait une
  période que personne n'a demandée, avec l'air d'avoir obéi.

Le piège de règle n°7 est dans les APPELS, pas dans les RDV : `creneau["date"]` est déjà
une date de pendule et se compare directement, mais `Lead.debut_a` est un INSTANT.
`temps.dans_fenetre` fait le pont, et T21 le verrouille avec le seul cas qui mord — un
appel du 1ᵉʳ septembre à 00 h 30 à Paris, daté du 31 août en UTC. Compté brut, il change
de mois. Vérifié en remettant la comparaison UTC : le test tombe, en nommant la règle.

Vu au rendu (390 et 1280 px) : avec « Tout », les champs de date affichaient les bornes
sentinelles `01/01/2000` → `31/12/2100`, ce qui donnait l'air d'une plage demandée — et
un clic sur « Appliquer » l'aurait figée. Vidés.

**Suite : 114/114.**

### Le mini-calendrier de l'agenda (T22) — et le découplage qui fait tout

Deuxième des trois nouveautés. Dans la maquette, cliquer une date recale la semaine ;
ici chaque jour est un `<a href="?semaine=<ce jour>">` et le contrôleur en déduit son
lundi. Même geste, mais l'état vit dans l'URL : le bouton « précédent » fonctionne, et
un agenda mis en favori rouvre là où on l'avait laissé.

**L'invariant qui compte n'est pas le calendrier, c'est le DÉCOUPLAGE mois / semaine.**
Les flèches ◀ ▶ feuillettent les mois et emportent `semaine=` avec elles. Sans ça,
jeter un œil à décembre ramènerait l'agenda à aujourd'hui — on perdrait ce qu'on était
en train de regarder pour avoir voulu regarder plus loin, et c'est le genre de perte
qu'on n'attribue jamais au bouton qui l'a causée. T22 le vérifie en retirant
`semaine=` des flèches : le test tombe.

La pastille « journée occupée » compte **les deux sources** — un RDV qui occupe et un
bloc inscrit par l'artisan. N'en compter qu'une ferait passer un jour plein pour un jour
libre, c'est-à-dire exactement l'erreur que l'agenda propre (T15) existe pour empêcher.

Six rangs, toujours : un mois de 31 jours ouvert un dimanche n'entre pas dans cinq, et
un calendrier qui change de hauteur selon le mois fait sauter la page sous le curseur.

### R103 — les libellés de formulaire se plaçaient à la largeur disponible

Trouvé en regardant la page Agenda, pour une autre raison. Dans « Ajouter à mon
agenda », « Intitulé » était à CÔTÉ de son champ, « Jour » au-dessus, « De » à côté :
selon la place restante dans la colonne de grille. `.ajout label{margin:0 0 3px}`
n'avait pas de `display`, et s'appuyait sur `details.horaire label{display:block;…}`,
écrite pour un bloc voisin qui ne l'atteint pas. Un `label` est `inline` par défaut.

Troisième exemplaire de la même famille en deux jours (R100 la mise en page, R101 la
couleur, R103 le flux), et troisième fois que seul un RENDU pouvait le montrer. La
règle : toute règle visant `label` déclare son `display`.

**Et R103 a failli ne rien garder.** Sa première version lisait la feuille avec
`(?:^|\})([^{}]+)\{([^{}]*)\}` — un motif qui capture le corps, donc **consomme
l'accolade fermante** : la règle suivante n'avait plus son `}` d'amorce et une règle sur
deux était sautée. Le test passait sans rien regarder, et `.ajout label` était justement
dans la moitié ignorée. Découvert en vérifiant que le test TOMBE quand on retire le
correctif — le réflexe qui a servi trois fois aujourd'hui. (R100 et R101 utilisent le
même motif mais s'arrêtent au `{` : eux ne consomment rien et restent justes.) Le
découpage se fait désormais sur `}`.

**Suite : 116/116.**

### Le canal FORMULAIRE (T23, migration 016) — la seule des trois qui change ce que le produit peut faire

Troisième et dernière nouveauté de la maquette v5. « Appels » devient **« Demandes »**,
avec une colonne Canal, et une demande peut désormais entrer par un formulaire public
plutôt que par un appel. C'est la seule des trois qui ne soit pas cosmétique :
**capter un prospect n'exige plus un numéro joignable depuis la France**, qui est le
dernier mur du produit. Un artisan peut recevoir des demandes qualifiées sans ligne
vocale.

**Le lead est fabriqué par le MÊME code.** `engine.lead_de_formulaire` remplit les slots
qu'une conversation remplit — `_resoudre_commune` pour le code postal, `_zone_de` pour la
zone, `_numero_fr` pour le téléphone — et `scoring` les note. Rien n'est recalculé : un
lead écrit à la main aurait été une seconde définition du prospect, qui diverge sans
prévenir. C'est la leçon que `semer_demo.py` écrit depuis septembre, et dans laquelle
j'étais retombé le matin même en recopiant la moitié de sa boucle.

Deux endroits où le formulaire fait AUTORITÉ là où le téléphone demandait confirmation,
et c'est argumenté plutôt que commode : `tel_confirme` (au téléphone il atteste qu'on a
répété le numéro à voix haute, parce que la dictée se trompe — à l'écrit il l'a tapé
lui-même) et `urgence_reelle` (la case cochée EST la réponse à la question de contrôle
que l'agent poserait ; il n'y a personne pour la poser deux fois).

**Aucun RDV n'est réservé depuis un formulaire**, et c'est délibéré : réserver demande un
aller-retour, et l'invariant n°5 exige un téléphone confirmé par la voix. La demande sort
en `a_rappeler` — ce que l'artisan peut effectivement faire.

L'accusé de réception par SMS ne promet **aucun délai**. La config porte bien
`accueil.promesse_rappel`, mais le moteur ne choisit jamais entre `ouvree` et
`soir_weekend` : le reprendre promettrait deux heures à quelqu'un qui écrit à 23 h un
samedi. Et sans numéro lisible, pas d'accusé du tout — la page de remerciement le dit au
lieu d'annoncer un SMS qui ne partira pas (2bis sur les deux chemins).

Ce qui protège une porte publique qui ÉCRIT : l'artisan doit être servable, les champs
sont bornés, et un champ-piège hors écran arrête les robots — **silencieusement**, car
répondre « refusé » apprendrait quel champ éviter. Ce n'est pas une défense contre
quelqu'un de déterminé, et le code le dit : ce qu'un abus produirait, ce sont des
demandes bidon dans une liste, pas un accès.

Au passage : `scoring.est_urgent` était importé dans `api.py` depuis le 21/09 et **jamais
utilisé**. Son docstring explique pourtant qu'elle a été extraite pour que la liste
signale les mêmes appels urgents que le score. Le badge « Urgence » existe enfin — et il
compte double ici, parce que le barème est bâti autour d'un créneau réservé : une demande
venue du formulaire ne peut pas dépasser 2, urgence ou non.

**Ce qui n'est PAS fait, et qu'il ne faut pas lire entre les lignes** : la qualification
par SMS d'un prospect venu du formulaire, que la maquette montre. Elle suppose de
RECEVOIR des SMS — dette suspendue aux trois questions OVH. Le formulaire pose donc en
une fois les questions que l'agent poserait.

Deux détails vus au rendu : la durée affichait « 0:00 » pour une demande écrite (juste,
et dépourvu de sens — elle s'ouvre et se clôt dans la même requête), et la commune
ressort « Nogent-sur-marne », `_resoudre_commune` ne capitalisant qu'après les espaces.
Le premier est corrigé ; le second est un comportement existant de tous les canaux, laissé
tel quel plutôt que changé au détour d'un autre chantier.

**Suite : 117/117**, et **le contrat joué contre un vrai Postgres** une fois la base de
dev restaurée : 16 migrations appliquées (015 et 016 comprises), contrat du port ✅,
worker ✅. Reste à appliquer la 015 et la 016 **en PROD**, au prochain déploiement.

Le premier passage a échoué, et c'est le meilleur argument pour cette base : mon ajout au
contrat ouvrait un appel sur un `art-canal` isolé — vert en mémoire, et
`ForeignKeyViolation` au premier contact avec Postgres, qui porte une clé étrangère
`appel.artisan_id -> artisan.id` que le dépôt mémoire n'a pas. **Les 117 tests ne
pouvaient pas le voir** : dans `run_scenario.py`, le contrat tourne « contre
DepotMemoire », et c'est écrit dans son verdict. Le bloc tient désormais sur
`art-dupont`, en fin de contrat — deux contraintes contradictoires (ne pas fausser les
comptages de leads, ne pas inventer d'artisan) qui n'ont que cette solution commune.

### La production a servi deux heures un code dont la migration n'était pas passée

Découvert par les journaux de Render, après que `/sante` a signalé un cron vieux de
114 minutes. Toutes les dix minutes, depuis le déploiement du matin :

```
psycopg.errors.UndefinedColumn: column "issue" does not exist
LINE 1: ...fie_a, decide_a, historique, confirmation_sha256, issue, iss...
```

Le code livré le matin (T18, de Fable) lit `rdv.issue`, `issue_montant_eur`, `issue_le`.
**La migration 015 qui crée ces colonnes n'avait jamais été appliquée en production.**
Le worker plantait à chaque passage ; et comme toute lecture de RDV passe par le même
`select`, la boîte de validation, l'agenda et les statistiques auraient rendu 500 pour
un artisan connecté. Personne n'utilisait la prod à ce moment-là — ce n'est pas une
excuse, c'est de la chance.

**L'erreur est de méthode, et elle est documentée ici pour ça.** Le journal disait « la
015 reste à appliquer » depuis le 26/10, et je l'ai répété plusieurs fois le 29. Je l'ai
traitée comme une suite à donner, pas comme un **prérequis du déploiement**. Avant le
second merge du jour j'ai posé la bonne règle — « la migration d'abord, le déploiement
ensuite », en expliquant exactement ce risque — mais ce raisonnement valait tout autant
le matin. La panne s'est résolue d'elle-même quand la migration est passée à 12 h 30 ;
le cron est reparti vert au passage de 12 h 40.

**Règle, désormais** : une migration en attente est un BLOQUANT de déploiement, pas une
tâche de suite. On migre, puis on déploie — les migrations sont additives, donc l'ancien
code survit à la nouvelle colonne, alors que le nouveau code ne survit pas à son absence.

### R104 — `/sante` date le schéma, et survit à la panne qu'il surveille

Les deux défauts du jour tenaient au même angle mort : **une panne silencieuse dont le
symptôme n'apparaît qu'à l'usage**. Le service démarrait, `/sante` répondait « ok », et
seule la première requête touchant la colonne échouait. Et quand la base, elle, ne
répondait plus (le matin, R102), `/sante` tombait AVEC elle en rendant un 500 nu —
l'outil qu'on consulte en premier mourait avec ce qu'il mesure.

`/sante` rend donc maintenant trois choses distinctes, parce qu'elles appellent trois
gestes différents :

| État | Réponse |
|---|---|
| base joignable, schéma à jour | `statut: ok` |
| base joignable, colonnes manquantes | `degrade` + **la liste** (`rdv.issue`, …) |
| base injoignable | `degrade`, l'erreur en clair, et `schema.a_jour: null` |

`null` et non `false` : « on n'a pas pu vérifier » n'est pas « il manque des colonnes »,
et les confondre enverrait rejouer une migration pour une panne de connexion. La version
déployée reste lisible dans tous les cas (R65) — c'est elle qu'on lit en premier.

**La liste des colonnes attendues n'est écrite nulle part** : `schema.attendu` la DÉRIVE
des fichiers `migrations/*.sql`, comme `registre.valider_config` dérive ses exigences du
modèle `dupont.json`. Une liste tenue à la main vieillirait exactement le jour où elle
compterait — à la migration suivante. Ajouter une migration étend le contrôle sans y
penser.

`colonnes_du_schema()` entre au port et passe le contrat contre les DEUX implémentations :
Postgres rend ses colonnes, la mémoire rend `None` — « je n'ai pas de schéma », qui n'est
pas « mon schéma est vide ». Rendre `{}` aurait fait conclure que tout manque.

### « Mon compte » (T24) — l'artisan pose enfin SON mot de passe

Geoffrey, sans détour : « c'est quoi ce délire de mdp généré tout le temps ? un artisan
voudra juste avoir son mdp enregistré dans son navigateur et pouvoir y accéder quand bon
lui semble, sans faire un jeu de connexion avec son phone à chaque fois. »

Il avait raison sur le fond et à moitié sur les faits, et la distinction vaut d'être
gardée : la session dure **déjà 90 jours** en cookie persistant, et `/connexion` accepte
**déjà** téléphone + mot de passe avec `autocomplete` sur les deux champs (T16, 23/09).
Le parcours du code SMS n'était pas censé se répéter. Mais le seul mot de passe possible
était **engendré par l'admin** — `secrets.token_urlsafe(18)`, du genre
`kJ8x-Qp2mNvR7tLw3aZ`. On ne retient pas ça, on le colle une fois, et l'artisan ne
pouvait ni le choisir ni le changer. Le docstring de la route d'admin l'annonçait
pourtant depuis le 23/09 : « L'artisan le changera pour le sien quand il aura son
espace. » Cet écran est cet espace.

Trois décisions, et chacune avait une alternative défendable :

- **l'ancien mot de passe est exigé** pour en changer. Le cookie prouve la SESSION, pas
  l'identité : un navigateur resté ouvert sur un chantier suffirait sinon, et c'est le
  scénario le plus probable de tous ;
- **les autres sessions SURVIVENT.** Révoquer partout à chaque changement déconnecterait
  l'artisan de son téléphone depuis son PC, tous les six mois, contre une menace (un
  cookie volé) qu'il n'a jamais rencontrée. Le jour où un appareil est perdu, la réponse
  sera un bouton « me déconnecter partout » — un geste explicite, pas un effet de bord ;
- **pas d'entrée de navigation** : la maquette v5 en a six, et une septième pour un écran
  qu'on visite deux fois par an déséquilibrerait la barre. L'accès se fait par la carte
  artisan du pied de barre latérale, là où l'œil cherche déjà son propre nom. T24 vérifie
  ce lien — sans lui, l'écran n'existe pas.

Le code SMS reste la porte de secours, et le dit à l'écran : c'est la seule voie pour qui
oublie son mot de passe ou change de téléphone.

Piège de routage, **deuxième fois en trois jours** : `/app/compte/motdepasse` doit être
déclarée AVANT `/app/{rdv_id}/{action}`, sinon « compte » tombe dans `{rdv_id}` et finit
en 404 d'identifiant inconnu. Exactement ce qui était arrivé à `/app/{rdv_id}/issue` le
26/10. L'avertissement est maintenant écrit aux deux endroits.

### Et « Mon compte » avait le sien, trouvé en trois secondes

Geoffrey, juste après la livraison : « comment avoir un mot de passe actuel s'il n'en
existe pas, pour changer le mdp ? »

**L'écran était une impasse pour la population même qu'il visait.** « L'ancien exigé »
suppose qu'on le connaisse — or jusqu'au 29/10 le SEUL moyen d'avoir un mot de passe
était que l'admin en ENGENDRE un, affiché une seule fois. L'artisan qui ne l'avait pas
noté ne pouvait donc plus jamais le changer.

Deux conceptions se tenaient. **A** : la session se souvient comment elle s'est ouverte,
et une session née d'un code SMS dispense de l'ancien — correct, mais migration, port,
deux dépôts et contrat, et ça ne sauve que la session du jour. **B** : l'artisan prouve
son téléphone sur place, et le formulaire accepte **l'ancien mot de passe OU un code
frais**. B gagne sur les trois plans : rien à migrer, marche quelle que soit l'ancienneté
de la session, et la propriété de sécurité est la même voire meilleure — qui a trouvé un
navigateur ouvert sur un chantier n'a pas le mobile du patron. C'est le « mot de passe
oublié » de n'importe quel site.

Le code SMS et sa vérification ont été **extraits** de `/connexion` en deux helpers
partagés (`_poser_et_envoyer_code`, `_code_accepte`) plutôt que recopiés : le frein au
renvoi, les essais comptés et l'usage unique sont de la logique de sécurité, et deux
copies divergeraient — l'une des deux étant la mauvaise.

Détail d'écran qui compte : quand on demande un code, le champ « mot de passe actuel »
**disparaît** au lieu de cohabiter avec le champ « code ». Laisser les deux, c'est
proposer une case que celui qui vient de dire « je ne le connais pas » ne peut pas
remplir.

### L'agenda devient un calendrier (T25)

Geoffrey : « un rendez-vous à 17 h ne peut pas être sur la même ligne que celui de 8 h du
jour d'après, c'est illisible. » Exact, et le défaut était structurel : la semaine
n'était pas un calendrier mais **six listes côte à côte**, où les événements s'empilaient
dans l'ordre. **La maquette v5 a la même faiblesse** — c'est donc un pas au-delà d'elle,
pas un rattrapage.

L'axe vertical devient le temps : une rangée par demi-heure, chaque bloc posé sur
`grid-row`, et sa HAUTEUR dit sa durée. Tout en CSS — pas de JavaScript (écart n°2).

Quatre décisions prises en écrivant :

- **L'amplitude vient de `agenda.horaires_rdv`**, jamais d'un réglage en dur, et elle
  s'ÉLARGIT si un événement déborde. Un bloc posé à 7 h doit se voir : une grille qui
  s'arrête à l'heure d'ouverture le ferait disparaître, et un agenda qui cache un
  engagement est pire qu'un agenda absent — c'est la raison d'être de T15.
- **Les heures fermées sont hachurées.** Sans ça, une grille de 7 h à 19 h laisse croire
  que tout y est vendable, alors que l'agent ne propose jamais ces heures-là.
- **Les chevauchements vont côte à côte** (choix de Geoffrey) : deux blocs superposés
  diraient « il y a quelque chose », côte à côte ils disent « il y a DEUX choses en même
  temps » — et c'est ça qui appelle une décision.
- **Ce qui ne chevauche rien prend toute la largeur.** Premier rendu : un rendez-vous
  isolé à 17 h se retrouvait à demi-largeur parce qu'une AUTRE heure de sa journée avait
  deux pistes. Il payait un conflit auquel il ne participe pas, et la colonne donnait à
  lire un encombrement qui n'existait pas.

**UN SEUL BALISAGE, DEUX MISES EN PAGE.** Sur mobile (choix de Geoffrey), la même grille
passe en `display:block` et les blocs s'empilent dans l'ordre du DOM, qui est l'ordre
horaire. Rendre deux fois aurait dupliqué les formulaires d'action — donc deux champs de
même `name` dans la page, et un POST qui ne sait plus lequel écouter.

Trois accidents de parcours, notés parce qu'ils se répètent :

1. **Un script de correctif a échoué AVANT d'écrire**, et je ne l'ai pas vu : seules les
   règles mobiles étaient passées, donc la page s'affichait en liste à toutes les
   largeurs. Un `assert` qui tombe en fin de script annule tout ce qui précède.
2. **Un nom local masquait le module** : `grille = [...]` pour les 42 cases du
   mini-calendrier cachait `from . import grille`. Invisible à la lecture, fatal à
   l'exécution, deux lignes plus bas.
3. **Supprimer une clé dans la boucle qui lit celle des autres** : le calcul de
   `etendu` effaçait `minutes` au premier tour et plantait au second.

### Se déconnecter ramène à la page d'accueil, et ouvre le rideau au passage

Demande de Geoffrey, et geste de la maquette v5 : « Se déconnecter » y sort de
l'application et rend le site. C'est le seul comportement qui ait du sens — quelqu'un
qui part ne veut pas qu'on lui redemande d'entrer, et le formulaire reste à un clic.

**Mais la page d'accueil est derrière le portail d'aperçu**, et l'artisan qui ferme sa
session serait tombé sur un mot de passe qu'il n'a jamais reçu : on l'aurait renvoyé vers
une porte fermée. La déconnexion pose donc aussi le cookie d'aperçu — ce n'est pas une
entorse au portail mais sa logique même, qui est de tenir les INCONNUS à l'écart d'une
page pas encore lancée. Quelqu'un qui vient d'utiliser le produit n'en est pas un. Le
jour où la variable disparaît, cette ligne devient sans effet d'elle-même.

Verrouillé dans T20, et le test est porteur par construction : le client qui s'y
déconnecte ouvre sa session **par code SMS uniquement**, sans jamais passer par le
portail. Son accès à `/` ensuite ne peut donc venir que du rideau ouvert à la sortie.

Au passage, la fabrique d'app de T20 rend désormais **aussi son dépôt**. Sans lui,
impossible de lire le code SMS, donc d'ouvrir une vraie session : ma première version du
contrôle se déconnectait sans être connectée et ne vérifiait rien. Quatrième fois dans la
journée — à force, c'est une règle : **un test se lit en se demandant ce qu'il ferait si
le code était faux.**

### R105 — la page de connexion mentait, et ses en-têtes parlaient

Tiré du fil d'une perte de temps : Geoffrey a cherché dans les journaux de l'hébergeur un
code que la page lui promettait et qui n'avait jamais existé.

**Elle affirmait** « Envoyé au 06 … ». Or cet écran s'affiche à l'identique dans quatre
cas où RIEN n'est parti : numéro inconnu, frein au renvoi (moins de 60 s), mobile partagé
par deux artisans (R96), gabarit refusé par les garde-fous. L'identité des cas est
délibérée — distinguer dirait à qui tâtonne quels mobiles sont chez nous — mais
**générique n'oblige pas à mentir**, et c'est ce que le projet s'interdit partout ailleurs
(T17). Formulation désormais conditionnelle, sans rien révéler de plus.

**Et en creusant, le défaut que personne ne cherchait.** Le corps de la page était déjà
identique à l'octet près, et le code le proclamait trois lignes plus haut : « ne dirait à
quiconque la sollicite si tel numéro est celui d'un de nos artisans ». Mais `Set-Cookie`
n'apparaissait **que pour un numéro connu**. Une boucle sur dix mille mobiles aurait rendu
la liste de nos artisans **sans lire une seule page**.

C'est le défaut le plus instructif de la journée, et il rime avec les deux autres :
**une réponse HTTP ne se résume pas à son corps**, comme un test ne se résume pas à ce
qu'il compare à lui-même. La promesse était écrite, juste, et vérifiée sur le seul canal
qu'on regardait. Le cookie est maintenant posé dans tous les cas, avec un leurre tiré au
hasard — pas une valeur fixe qui se reconnaîtrait — qui ne désigne aucun artisan et ne
trouve donc aucun code.

R105 compare statut, corps (chiffres retirés : la page réaffiche légitimement le numéro
saisi) et **en-têtes**. Premier essai tombé sur cette normalisation : neutraliser « le
numéro tel que saisi » ne suffisait pas, il est masqué à l'affichage donc écrit autrement.

### R103 avait un trou, et le nouvel écran l'a trouvé le jour même

Les libellés de « Mon compte » se sont placés **à côté** de leurs champs — le défaut que
R103 venait de fermer le matin. R103 exige que toute règle VISANT un `label` déclare son
`display` ; il ne dit rien des labels qu'**aucune règle ne couvre**, et ceux-ci n'en
avaient pas. Le défaut ne venait donc pas d'une règle fautive mais d'une règle ABSENTE.

Corrigé à la racine — `label{display:block}` dans le socle — plutôt qu'écran par écran,
et R103 exige désormais les deux : la règle de base, et le `display` sur chaque règle qui
la raffine. **Un garde-fou qui ne surveille que ce qui existe laisse passer ce qui
manque** — c'est la troisième fois aujourd'hui qu'un contrôle devait être confronté à
autre chose que lui-même pour révéler son angle mort.

### Le garde-fou a crié au loup à son premier contact avec la production

`/sante` déployé, et sa toute première réponse en prod annonce douze colonnes
manquantes — dont `artisan.'a_reprendre'))` et `rdv.confirmation_sha`. Le schéma était
parfaitement à jour : c'était le parseur.

Deux fautes, et la seconde est la plus instructive :

1. le corps d'un `create table` était découpé sur TOUTES les virgules, donc
   `check (etat_abonnement in ('actif', 'essai', 'suspendu'))` donnait trois
   « colonnes » nommées `'essai'`, `'suspendu'` et `'actif'))` ;
2. le motif de nom était `[a-z_]+`, **sans chiffres** : `confirmation_sha256` ressortait
   tronqué en `confirmation_sha`, une colonne fantôme annoncée manquante.

**Et R104 ne pouvait voir ni l'une ni l'autre.** Ses deux côtés de comparaison sortaient
tous deux de `schema.attendu()` : le « schéma en retard » était fabriqué en retirant des
colonnes à l'attendu, donc les erreurs du parseur étaient présentes des deux côtés et
s'annulaient. **Un test qui dérive l'attendu ET l'observé de la même fonction ne contrôle
que sa propre cohérence.** C'est la même famille que R103, dont le parseur sautait une
règle sur deux et passait sans rien regarder — deux fois le même piège dans la journée,
et deux fois il a fallu confronter le code à autre chose que lui-même.

Deux verrous, sur les deux moitiés :

- **R104 regarde la FORME** : aucun nom analysé ne peut être autre chose qu'un
  identifiant SQL. Ça attrape les fragments de contrainte hors ligne, sans base ;
- **le CONTRAT confronte le parseur à un vrai Postgres** : sur une base fraîchement
  migrée, `schema.manquant()` doit rendre une liste VIDE. Tout écart y est une faute de
  lecture des migrations, jamais un schéma en retard — et c'est le seul contrôle qui
  pouvait voir la troncature.

Le contrôle de schéma, lui, avait raison sur le fond : `rdv.issue` et `appel.canal`
n'étaient PAS dans sa liste, donc il disait bien que la prod avait reçu ses migrations.

### Et une erreur de diagnostic qui valait une leçon

La base de dev ne répondait plus : DNS absent sur l'hôte direct, `tenant/user not found`
sur le pooler. J'en ai conclu un projet SUPPRIMÉ, en raisonnant sur ce qu'un projet
supprimé *devrait* donner. Il était simplement **en pause**, et le bloc ÉTAT de ce
journal décrivait déjà ce symptôme mot pour mot depuis le 09/09 :

> « Créer la base de prod a mis la dév en pause (DNS qui ne résout plus, pooler qui
> répond `tenant/user not found`). Bouton « Restore » dans le tableau de bord. »

La note existait, elle était juste, et j'ai préféré mon raisonnement. **Le bloc ÉTAT se
lit avant de diagnostiquer, pas seulement avant de coder.** Geoffrey cherchait le bouton
Restore dans le projet de PROD — le fil d'Ariane de Supabase ne dit pas fort qu'on est
dans un autre projet que celui qu'on croit.

---

## 29/10 (suite) — La production était morte, et personne ne pouvait le savoir

Découvert en répondant à une question anodine de Geoffrey — « peut-on accéder à cette
page en ligne ? ». En vérifiant l'état réel du service plutôt qu'en répondant de tête :

```
/                  404   ← normal, la vitrine n'est pas déployée
/connexion         200   ← rend du HTML, ne touche pas la base
/admin/connexion   200   ← idem
/sante             500   ← lit la base
/c/{jeton}         500   ← lit la base
```

**Toutes les routes qui touchent la base rendaient 500**, depuis plusieurs jours. Aucun
appel réel n'aurait pu aboutir, aucun lien de validation client ne s'ouvrait.

### Trois hypothèses, un seul symptôme

De l'extérieur, un 500 ne distingue pas : base en pause, identifiants périmés, ou défaut
dans notre code. Les deux premières mènent à chercher la panne dans Supabase. Elles ont
été écartées en se connectant à la base de PROD depuis une machine de dév, par le
pooler, avec les identifiants de `.env.prod` : **elle répondait**. (La base en pause,
c'est la DEV — la confusion était naturelle puisque c'est le symptôme connu du plan
gratuit, et c'est bien pour ça qu'il fallait vérifier.)

Restaient les journaux de Render, et ils disent tout :

```
File "proto/relais_proto/depot_pg.py", line 149, in _plusieurs
  with self.cx.cursor() as cur:
psycopg.OperationalError: the connection is closed
```

### Ce qui a lâché, et ce qui l'annonçait depuis le premier jour

`DepotPostgres` ouvrait sa connexion **une fois au démarrage** et rien ne la rouvrait.
Le pooler Supabase ferme les sessions oisives ; trois semaines sans travailler sur le
projet ont suffi. À partir de là `cx.closed` reste vrai et `cursor()` lève **avant même
d'envoyer quoi que ce soit** : le service ne pouvait plus guérir seul, seul un
redémarrage du conteneur le relevait — jusqu'à la coupure suivante.

La docstring de la classe le disait, mot pour mot, depuis le premier jour :

> « Une connexion, autocommit. Suffisant pour le worker et pour les tests ; **un pool
> viendra avec l'API**, qui sert plusieurs requêtes en parallèle. »

Le pool n'est jamais venu. Deuxième exemplaire de la leçon de R94 — **un commentaire ne
s'exécute pas** — et cette fois il ne décrivait pas une règle violée trois lignes plus
bas, mais une dette qu'on avait écrite pour ne pas l'oublier, et oubliée.

Un détail qui a fait la différence au diagnostic : le **cron n'était pas touché**.
`worker.py` ouvre une connexion neuve à chaque passage et sort ; seule l'API, qui vit
longtemps, pouvait mourir ainsi. Une panne qui frappe le service permanent et épargne le
service périodique désigne une durée de vie, pas un accès.

### Le correctif, et pourquoi il ne rejoue pas tout

**On rouvre toujours, on ne rejoue que les lectures.** Les trois accesseurs passaient
déjà tous par `self.cx.cursor()` — un seul point d'étranglement, donc un seul endroit à
corriger. `_vivante()` rouvre avant d'envoyer si la connexion est marquée fermée ;
`_lire` rattrape en plus la chute EN VOL et rejoue ; `_executer` rouvre aussi avant
d'envoyer, mais après une chute en vol il **condamne la connexion et laisse l'erreur
remonter** : en autocommit, une écriture coupée a pu être validée côté serveur sans que
l'acquittement nous parvienne, et la rejouer insérerait deux fois. Une écriture perdue
et signalée vaut mieux qu'une écriture passée deux fois en silence.

Piège évité de justesse, et c'est le vrai danger du correctif : `set time zone 'UTC'`
était exécuté dans `__init__`. Une réouverture qui l'oublierait repartirait sur le fuseau
du SERVEUR et rendrait des instants décalés (règle n°7) — une panne **silencieuse**,
bien pire que le 500 qu'on corrigeait. Il est donc dans `_connecter()`, joué à chaque
ouverture, et R102 le vérifie explicitement.

**R102** couvre les quatre cas : connexion déjà fermée (celui de production), fuseau
rejoué, chute en vol en lecture (rejouée), chute en vol en écriture (remonte, et la
connexion suivante est neuve). Joué sur un faux `psycopg` — le défaut est dans la
GESTION de la connexion, pas dans le SQL, et la suite doit rester sans base (R93).
Vérifié en remettant l'ancien comportement : le test lève alors exactement
`OperationalError: the connection is closed`.

**Suite : 112/112.**

### Ce que ça laisse comme dette, et qui n'est pas réglé

**C'est toujours UNE connexion, partagée par toutes les requêtes de l'API.** Le pool
promis n'est pas davantage là qu'hier ; ce correctif le rend seulement survivable. Deux
requêtes simultanées se partagent encore la même session Postgres. À faire avant le
premier artisan qui amène du trafic.

Et une leçon d'exploitation : **`/sante` était l'une des routes cassées**. L'outil censé
dire « quelque chose ne va pas » tombait avec ce qu'il devait signaler, en rendant un
500 nu sans un mot sur la cause. Un indicateur de santé qui ne survit pas à la panne
qu'il surveille n'indique rien — à reprendre pour qu'il réponde TOUJOURS, en disant que
la base est injoignable plutôt qu'en mourant avec elle.

---

## 29/10 — Le site vitrine, et ce qu'une page de vente n'a pas le droit de dire

La racine du domaine rendait **404** depuis la mise en ligne du 20/09 : le produit était
joignable, l'espace artisan fini, et il n'y avait rien à montrer à quelqu'un qui n'a pas
encore de compte. `#landing` de la maquette v5 est maintenant servi sur `/` — seule page
du produit SANS `noindex`, et la seule qui doive être trouvée.

### Ce qui n'a pas été repris de la maquette, et pourquoi c'est le cœur de la session

La maquette portait des **preuves fabriquées** : trois témoignages signés « Karim M. »,
« Julien D. », « Sofiane L. », un « ×32 de retour moyen, mesuré en € signés »,
« 18 750 € récupérés le mois dernier », « +22 RDV récupérés en septembre », une ligne de
démonstration (01 99 00 06 42) et trois extraits audio à écouter. Aucun de ces objets
n'existe : Nelyo n'a pas de client, pas de moyenne, pas d'enregistrement, pas de numéro.

Dans une maquette ce sont des lorem ipsum. Servis en ligne, ce sont des **affirmations
adressées à un artisan qui décide d'acheter**. C'est la décision du 22/09 — « aucun
chiffre inventé » — appliquée là où elle coûte quelque chose : elle avait été prise pour
le tableau de bord, qui parle à quelqu'un ayant déjà payé, et elle vaut d'abord sur la
page qui parle à quelqu'un qui n'a pas signé. Et c'est 2bis au complet : « ce qu'on
promet doit être tenable, sur TOUS les chemins » — **une page de vente est un chemin**,
et personne n'y avait cherché la règle.

Les emplacements sont gardés, remplis de ce qui est vrai :

- les **témoignages** → « Nelyo démarre. Autant vous le dire. » : deux colonnes, ce qui
  tourne et ce qui n'est pas encore là (demandes par le site et par email, inscription
  en ligne, facturation, transfert d'urgence). Un artisan qui s'est déjà fait avoir lit
  la seconde colonne d'abord ; la franchise est un argument, pas un aveu ;
- le **« ×32 mesuré »** → le calcul est marqué « HYPOTHÈSE — ajustez à votre activité »,
  et le seul chiffre annoncé comme mesurable est celui que T18 rend réel : « Nelyo ne
  devine jamais ce qu'il vous rapporte, votre tableau de bord additionne vos
  déclarations » ;
- les **extraits audio et la ligne de démo** → la vraie première phrase de l'assistant,
  rendue par `engine.formule_accueil` et vérifiée comme telle. C'est **T17 déplacé d'un
  cran** : l'écran « Assistant IA » montre à l'artisan ce que sa machine dit, cette page
  le montre à qui hésite à l'acheter, et ni l'un ni l'autre n'en garde une copie ;
- les **canaux site et email** → datés « bientôt ». Ils étaient annoncés au présent dans
  les puces ET dans la FAQ : la promesse la moins tenable de la page, et la plus facile
  à écrire sans y penser ;
- le **pied de page** → pas de « Mentions légales · CGV · Confidentialité », qui auraient
  été trois 404 sur la page la plus lue. Elles demandent une raison sociale, un SIRET et
  un hébergeur : des informations que le dépôt n'a pas et qu'on n'invente pas.

Les appels à l'action pointent vers `mailto:contact@nelyo.fr` — **boîte à confirmer**.
Il n'y a pas d'inscription en ligne : un artisan entre à la main par `/admin`, et le dire
est honnête ; un bouton vers une page d'inscription qui n'existe pas ne l'aurait pas été.

### Le socle de style, partagé plutôt que recopié

Jetons, polices, reset, boutons, avatar, pastille de logo et bulles de conversation
vivent désormais dans `_SOCLE_NELYO`, dont `_STYLE_NELYO` (espace artisan) et
`_STYLE_VITRINE` sont deux prolongements. La tentation était de donner sa propre feuille
à la vitrine : elle aurait dérivé au premier changement de teinte, et personne ne
l'aurait vu — **un prospect et un client ne regardent jamais les deux pages côte à
côte**. Même raisonnement que T17, appliqué au style plutôt qu'au texte.

### Ce que seul le RENDU a montré — la leçon de R100, confirmée

La page a été **regardée** à 390, 768 et 1280 px, en clair et en sombre, par capture
headless. Cinq défauts qu'aucun test lisant du HTML n'aurait vus :

1. **Le bouton cuivre de la barre du haut avait un libellé gris**, illisible sur son
   propre fond. `.l-nav .links a{color:inherit}` (0,2,1) écrase `.btn-cu{color:#fff}`
   (0,1,0) : une règle écrite pour quatre ancres de menu avait attrapé les deux boutons
   posés dans le même conteneur. **C'est R100 dans une autre couleur** — viser un
   ÉLÉMENT là où on voulait viser un RÔLE — d'où **R101**, qui interdit `a` en fin de
   sélecteur descendant dans les DEUX feuilles. Il a mordu immédiatement sur l'existant :
   `.mobilebar a` portait le même défaut latent depuis le 22/09, corrigé en `.onglet` ;
2. « Demander un accès » **passait à la ligne à l'intérieur de son bouton**, en débordant
   du fond : le raccourci `font:` du socle remet la hauteur de ligne à `normal` ;
3. **🇪🇺 et 🇫🇷 s'affichent « EU » et « FR » sous Windows**, qui ne compose pas les
   indicatifs régionaux. Un PC est l'écran normal d'un artisan qui s'informe le soir ;
4. le bandeau de preuve en `flex: space-between` **laissait sa quatrième entrée
   orpheline** sur une deuxième ligne ; devenu une grille 4 → 2 → 1 ;
5. le bouton blanc du bandeau final prenait son texte dans `var(--cuivre-deep)`, **qui
   s'éclaircit en mode sombre** : cuivre pâle sur blanc. Un jeton qui s'inverse n'a rien
   à faire en face d'une couleur qui ne s'inverse pas.

Piège d'outillage noté au passage, parce qu'il a failli faire corriger un défaut qui
n'existait pas : `--window-size` de Chrome **ne fixe pas la largeur CSS** (échelle
Windows à 125 %, et la fenêtre a un minimum). La première capture « mobile » montrait un
texte coupé à droite — un artefact, pas un débordement. Une **iframe de largeur fixe**
impose le viewport exactement, et une sonde qui mesure `scrollWidth` et nomme les
éléments qui dépassent répond à la question que la capture pose sans y répondre.

### Verrouillé par

**T19** : la racine répond, la phrase affichée EST celle de `formule_accueil`, aucune des
neuf preuves fabriquées de la maquette n'y figure (la liste est exactement ce que
`#landing` portait — le jour où quelqu'un le recolle, le test mord), aucun lien mort
(chaque ancre trouve son `id`, chaque chemin interne répond autre chose que 404), les
canaux non ouverts sont datés, et les grilles retombent sur une colonne.
**R101** : la couleur d'un lien ne dépend jamais de son conteneur, dans les deux feuilles.
**R100** étendu à la feuille de la vitrine — un verrou qui ne surveille qu'une feuille
sur deux laisse entrer le même défaut par l'autre porte.

**Suite : 111/111.**

### Le portail d'aperçu (T20) — et pourquoi le test garde l'état PUBLIC

Demande de Geoffrey dans la foulée : pouvoir montrer la page à des collaborateurs et
récolter des avis extérieurs sans qu'elle soit ouverte à tous. `RELAIS_VITRINE_MOTDEPASSE`
met `/` derrière un mot de passe unique et partagé.

Deux choses à retenir, parce qu'elles ne sont pas celles qu'on attend d'un mot de passe.

**Un seul réglage commande le rideau ET l'indexation.** Une page fermée mais référencée
serait le pire des deux mondes — un moteur publierait le titre d'une page que personne ne
peut ouvrir — et une page rouverte qui garde son `noindex` ne serait jamais trouvée, sans
que rien ne le signale. Deux drapeaux auraient fini par diverger. Variable absente = page
publique et indexable : **le jour du lancement, on SUPPRIME la variable**, il n'y a rien
d'autre à faire. C'est ce que T20 vérifie en premier, et c'est le vrai sujet du test : il
garde l'état public autant que l'état privé.

**Le portail REMPLACE la page, il ne la masque pas.** Rien du gabarit n'est envoyé sans le
cookie — ni le titre, ni le tarif, ni la phrase d'accueil. T20 les cherche nommément, dans
trois blocs différents : un rideau qui n'en couvrirait qu'un laisserait filtrer par les
deux autres.

Le reste suit : `?cle=…` existe pour qu'un seul lien suffise à un relecteur, mais il est
**consommé** — cookie posé, redirection vers `/` nu, sinon le secret resterait dans la
barre d'adresse, partirait dans l'en-tête `Referer` du premier lien sortant et finirait
dans un marque-page. Comparaison à temps constant. Le cookie porte un HMAC et non le
condensat nu d'un mot de passe court, qui se retrouve dans n'importe quelle table
arc-en-ciel et révélerait un secret peut-être réutilisé ailleurs. Et **le rideau ne garde
que `/`** : `/app` et `/admin` ont leurs propres portes — T20 le vérifie, parce que le
jour où le portail les avalerait, c'est l'artisan qu'on enfermerait dehors.

Ce que ça n'est pas : une serrure. Un seul secret, non révocable individuellement, que
chaque destinataire peut transmettre. Il ne doit donc jamais garder autre chose qu'une
page de présentation.

### Ce qui reste, et qui n'est pas du code

1. **Les mentions légales.** Obligatoires pour un site qui présente une offre
   commerciale. Il faut la raison sociale, le SIRET, l'adresse et l'hébergeur.
   Moins pressant tant que la page est derrière le portail — mais c'est exactement
   le genre de dette qu'on découvre le jour où l'on retire la variable.
2. **`contact@nelyo.fr` doit exister et être relevée.** Un formulaire qui tombe dans le
   vide coûte plus cher que pas de formulaire.
3. **La page vend un service dont l'entrée téléphonique française n'existe pas** (dette
   n°1). Elle est servie ; en diffuser l'adresse est une décision qui attend ce numéro.
4. **La migration 015 n'est toujours pas appliquée** : base de dev en pause (voir
   « Prochaine étape », point 6).

---

## 26/10 — La brique « chantier gagné », et un bug de CSS visible seulement au rendu

Première session de développement pilotée ET exécutée depuis Cowork (Geoffrey : « fais
la brique qui vaut le coup selon toi »). Render n'était pas joignable depuis le cloud
(proxy sortant) — sans conséquence : le code déployé est dans le dépôt, et les pages se
rendent en local.

### L'issue de chantier (migration 015) — l'écart du 22/09 fermé par le seul moyen honnête

Le CA devient une DÉCLARATION : sur un RDV **validé** dont le créneau est passé (date
locale, règle n°7), l'artisan déclare « chantier gagné » (montant en euros, optionnel,
saisi — jamais interprété : « 1 480 € » est nettoyé, « abc » est refusé avec la raison)
ou « sans suite ». Ce n'est PAS un 7ᵉ statut : VALIDE reste terminal, l'issue est une
annotation de l'artisan par-dessus — re-déclarable (correction), chaque déclaration
journalisée dans l'historique du RDV. L'écran `/app/stats` sort de « à venir » : la
métrique reine est la somme de ces déclarations, la page le dit en toutes lettres, le
taux de transformation n'est calculé QUE sur les RDV déclarés, et la liste « Chantier
gagné ? » (validés passés sans déclaration) vit SOUS le total — la cause du chiffre
visible avec le chiffre. En mode support : aucun formulaire (T14 à l'écran).

Verrouillé par **T18** (domaine + route + écran + sérialisation d'avant-migration) et
par le **contrat du dépôt** (aller-retour de l'issue sur les DEUX implémentations — un
adaptateur qui perd ces champs fait mentir le tableau de bord en silence). Piège de
routage appris au passage : `/app/{rdv_id}/issue` doit être déclarée AVANT
`/app/{rdv_id}/{action}`, sinon « issue » tombe dans `{action}` → 404.

### R100 — la barre mobile s'empilait verticalement, depuis le 22/09, en production

Trouvé en RENDANT la page au viewport mobile (capture d'écran Cowork) : la règle
`nav{…flex-direction:column…}` écrite pour la barre LATÉRALE matchait aussi la
`<nav class="mobilebar">` — le média query redéclare display et position mais pas
flex-direction, et ce qui n'est pas redéclaré FUIT. Résultat : une barre de ~270 px
empilée verticalement, sur l'appareil NORMAL de l'artisan, sur toutes les pages, depuis
le 22/09. Aucun des 108 tests ne pouvait le voir : ils lisent le HTML, pas le rendu.
Corrigé (`.side nav`), verrouillé textuellement par R100 (aucun sélecteur d'élément nu
nav/aside/header dans la feuille), et **leçon de méthode : une page nouvelle se REGARDE
sur mobile avant livraison** — c'est le même angle mort que R99, et il ne se ferme
qu'avec un rendu.

Au passage : le slogan de la barre latérale suit la maquette v5 (« Vos RDV, même sur
chantier » remplace « Ne ratez plus rien »).

**Suite : 109/109** (107 + T18 + R100), rejouée en entier dans le cloud Cowork.

### À faire par Geoffrey au prochain passage

1. `git add -A && git commit` sur **wip**, push (le journal, les 7 fichiers de proto/,
   la maquette v5 de docs/maquette/ y sont déjà écrits).
2. `cd proto && python run_scenario.py` — confirmer 109/109 sur ta machine.
3. `python run_depot_pg.py --migrer` — applique la 015 sur la base de DEV.
4. La prod recevra la 015 au prochain déploiement (merge wip→main puis `--migrer` avec
   les variables de prod, comme d'habitude).

---

## 24/09 — L'écran qui dit ce que la machine dit, et une feuille de style coupée en deux

Geoffrey : « je comprends pas pourquoi l'onglet assistant IA ne peut pas déjà exister,
même avec les données factices de Dupont Chauffage ». Il avait raison, et ma
justification de la veille confondait deux choses très différentes : **MODIFIER** la
config — vrai travail, un champ mal rempli casse un appel en cours — et la **MONTRER**,
disponible depuis toujours puisque le moteur la lit à chaque appel.

### Ce que l'écran montre, et pourquoi c'est délicat

Le risque propre à cette page n'est pas qu'elle plante, c'est qu'elle **mente avec
aplomb**. Personne ne peut vérifier ce qu'une machine raconte au téléphone : l'artisan
croira cette page sur parole. Une page qui paraphraserait la config — « votre assistant
se présente et annonce qu'il est une IA » — serait juste le jour où elle est écrite, puis
divergerait en silence, et l'artisan découvrirait l'écart par un client mécontent.

D'où la règle de construction : **rien n'est reformulé pour l'écran.** `formule_accueil`
a été EXTRAITE de `Conversation.open()` (`engine.py`) pour que la page affiche la
fonction elle-même, pas une copie. Les consignes de sécurité et les phrases de tarif sont
les chaînes que l'agent prononce. T17 le verrouille en comparant l'affichage à la sortie
de `Conversation.open()` — jamais à une constante de test — et il le fait **sur une
config à formule maison**, sinon une phrase en dur dans `pages.py` passerait le test tant
que la formule par défaut ne bouge pas.

Et **deux choses sont dites absentes plutôt que devinées**. La maquette affichait « Renvoi
d'appel actif — vérifié il y a 2 j » : Nelyo ne teste jamais ce renvoi, il constate
seulement les appels qui arrivent. La page dit donc « non vérifié » — R79 porté à l'écran,
sur ce qui est pourtant la panne la plus probable du produit. Les boutons « Modifier »
n'y sont pas non plus : les afficher sans qu'ils fassent quelque chose serait promettre
ce qui n'existe pas.

### Le défaut qui comptait vraiment n'était pas dans la page

En relisant `pages.py` pour une autre raison, `def assistant(` apparaissait **deux fois**.
Le script qui avait posé la page extrayait son CSS ainsi :

```python
bloc.split('_STYLE_ASSISTANT = """')[1].rsplit('"""', 1)[0]
```

`rsplit` coupe sur le **dernier** `"""` du fichier source — celui qui ferme la docstring
de `assistant()`, pas celui qui ferme le style. Le « style » inséré portait donc, en plus
du CSS, une fermeture de chaîne, un `def assistant` entier et l'ouverture de sa
docstring. Résultat : `_STYLE_NELYO` se refermait au milieu d'elle-même et **tout le bloc
responsive tombait dans une docstring morte**. Plus de barre de navigation basse, plus de
grilles adaptées. Sur un produit dont l'utilisateur est sur un chantier, le téléphone
n'est pas un cas dégradé — c'est le cas normal.

**Rien ne l'a signalé.** Le module s'importait, les 106 tests passaient, la page se
rendait, et le `def assistant` fantôme — corps réduit à sa docstring, donc renvoyant
`None` — était écrasé par le vrai, défini plus bas. C'est la forme la plus désagréable de
défaut : purement silencieux, invisible à qui compte les balises, visible seulement à
l'œil dans un navigateur étroit. **R99** pose les deux verrous : le CSS **servi** va
jusqu'à son marqueur de fin (et ne contient pas de Python égaré), et aucune fonction de
`pages.py` n'est définie deux fois. La mutation qui reproduit le défaut à l'identique est
tuée.

### Trois défauts plus petits, tous trouvés en LISANT la page rendue

- **`escape` appelé depuis `api.py`**, qui ne l'importe pas — un `NameError` à
  l'affichage. La correction n'est pas l'import : c'est que la **route assemble des
  données et la page fabrique le HTML**. Une route qui se met à écrire des balises finit
  par en écrire sans les échapper.
- **Trois titres pré-échappés** (`Zone d&#x27;intervention`) retraversaient `escape()` et
  s'affichaient tels quels. T17 interdit désormais `&amp;#` dans la page.
- **« Quand il promet un rappel (ouvree) »** : des clés de config lues par un
  chauffagiste. Le français est passé dans `pages.py` avec le reste de la copie, la route
  n'émet plus que la clé, et une clé inconnue retombe sur sa forme brute — mieux vaut un
  libellé laid qu'une promesse invisible.

### Ce qu'il reste

Statistiques et facturation ne sont pas commencées. Et le mur n'a pas bougé d'un pouce :
**aucun numéro n'est joignable depuis la France.**

---

## 22/09 — La maquette appliquée, et l'agenda qui manquait

Geoffrey livre `docs/maquette/nelyo-maquette.html` : « C'est la cible visuelle, pas une
inspiration ». Jetons `:root`, typographie, composants et navigation à six entrées repris
tels quels. Aucun composant de la maquette n'est absent des pages — vérifié par
comparaison automatique.

**Deux écarts, assumés.** Les polices sont AUTO-HÉBERGÉES : la maquette les charge depuis
`fonts.googleapis.com`, et chaque chargement transmet l'IP du visiteur — artisan ou
client — à un tiers, sur un produit qui traite des demandes de particuliers. Même
familles, licence SIL OFL qui l'autorise. Au passage : Google servait la même police
VARIABLE une fois par graisse demandée, trois fichiers identiques par famille (vérifié au
md5) — une copie et une plage `font-weight` suffisent, 107 Ko au lieu de 321. Et pas de
JavaScript : les six vues de la maquette sont six URL.

**Aucun chiffre inventé.** C'est le seul contenu visible que j'ai retiré : le bandeau
« 4 850 € récupérés · ×32 votre abonnement », les deltas (« +18 % vs août »), « chantiers
signés », « 38 % de conversion ». Le produit ne sait pas les calculer — il s'arrête au
rendez-vous validé et n'apprend jamais si le chantier a eu lieu ni ce qu'il a rapporté.
Les afficher, c'était les inventer (R79, R85). Les quatre vues sans données disent ce qui
leur manque, précisément, plutôt que « bientôt ».

**Trois défauts introduits, tous attrapés par les tests** : « Nelyo » écrit EN DUR dans
une page (R29 l'interdit depuis le premier jour), la carte de RDV échu qui perd
« rappelez le client » (R85), et — le plus grave — **la reproposition de créneau perdue**.
La maquette a trois boutons, je n'en avais gardé que deux : une fonction entière du
produit disparaissait de l'écran alors qu'elle existait côté serveur.

### R98 — Nelyo vendait deux fois le même créneau

« pour l'agenda on est quand même censé en avoir un sans forcément lié google ou outlook
[…] s'ils veulent gérer leur agenda uniquement sur Nelyo il faut que ce soit possible ».

En allant vérifier ce qu'il fallait pour ça, j'ai trouvé pire qu'une fonctionnalité
manquante : **un défaut en production**. Deux appelants du même jour se voyaient proposer
— et obtenaient — la même plage. `get_slots` fabriquait ses créneaux à partir des seules
heures d'ouverture et ne regardait jamais les rendez-vous existants.

Le journal avait rangé le sujet derrière le calendrier externe (« le calendrier externe
sera un anti-double-réservation »). C'était l'erreur, et elle contredisait une autre
phrase du même journal : l'artisan sans agenda numérique est le cas COURANT.

Trois points qui ne vont pas de soi : `OCCUPENT` n'est pas le complément de `TERMINAUX` ;
c'est le CHEVAUCHEMENT qui compte et non l'égalité (éprouvé par mutation) ; et les
créneaux pris voyagent avec l'état de l'appel (R14), faute de quoi le tour suivant
reproposait la plage — `from_dict` les lit avec `.get`, pour qu'un appel en cours au
moment du déploiement ne tombe pas.

### T15 — l'autre moitié : ce que Nelyo ne sait pas

R98 empêche de revendre ce que NELYO a vendu. Restait le chantier décroché de bouche à
oreille, le rendez-vous chez le comptable, la semaine de congés. **Un agenda qui ne
connaît que la moitié des engagements de son propriétaire est pire qu'absent : il inspire
une confiance qu'il ne mérite pas.**

Migration 013, et trois règles : un RDV Nelyo ne se supprime PAS depuis l'agenda (il
porte un engagement envers un client, et se refuse depuis l'accueil — ce qui le prévient) ;
on ne double pas l'artisan non plus (s'inscrire par-dessus un RDV Nelyo est refusé, conflit
nommé) ; la suppression exige d'être le propriétaire, dans la clause SQL et pas seulement
dans la route.

---

## 21/09 (suite) — Le mode support, et ce que vingt minutes d'usage ont trouvé

**T14 — l'admin regarde l'espace d'un artisan, en lecture seule.** « est-ce que l'admin
pourrait faire du "log as" artisans pour vérifier son site et ses status ? ». Lecture
seule tranché : valider un RDV envoie un vrai SMS à un vrai client, un acte irréversible
pris au nom de quelqu'un d'autre n'a pas sa place dans un outil de diagnostic.

Deux propriétés, et la seconde est la seule qui protège. Le cookie de vue **ne vaut rien
seul** — la session d'admin est revérifiée à chaque requête, sinon poser `nelyo_vue=art-x`
à la main suffirait à devenir cet artisan. Et la lecture seule est **structurelle** :
l'identité d'emprunt n'entre pas dans `artisan_authentifie`, donc le refus ne vient pas
d'une vérification qu'on pourrait oublier. Les boutons retirés sont du confort.

Au passage, une leçon payée le jour même : la route de sortie était `/app/vue/fin`, et
`/app/{rdv_id}/{action}` la capturait. J'avais écrit le commentaire « laisser un chemin
littéral derrière un chemin à paramètre se retourne contre soi » quelques heures plus tôt,
et je suis tombé dedans quand même.

### R96/R97 — ce que la page d'admin a laissé passer en vingt minutes

Geoffrey ouvre `/admin`, crée un artisan, et produit aussitôt deux défauts que ni moi ni
les tests n'avions vus.

**Le mobile en double.** Il saisit son propre numéro alors que `demo-nelyo` le portait
déjà. Rien ne l'interdisait — le mobile n'est délibérément pas unique. Mais
`artisan_par_telephone` rendait le premier par ordre d'identifiant : sa connexion par SMS
ouvrait l'espace de l'un des deux **au hasard**. Et la règle était ÉCRITE : la migration
011 dit « la connexion devra lever l'ambiguïté plutôt que de choisir au hasard ». Écrite,
pas appliquée — même famille que R94. Corrigé des deux côtés : le registre refuse de
trancher, et le formulaire refuse de créer l'ambiguïté. Empêcher qu'elle existe vaut mieux
que bien la gérer.

**L'identifiant « Nexus artisan »**, avec majuscule et espace, alors qu'il voyage dans des
URL et sert de clé étrangère. Refusé à la saisie désormais.

**La leçon dépasse les deux correctifs** : T13 vérifiait soigneusement la validation de la
CONFIG — la partie que je savais dangereuse — et laissait les champs d'identité sans
aucune contrainte. Vingt minutes d'usage réel ont trouvé ce que deux mutations n'avaient
pas cherché. *Un formulaire est éprouvé par ce que les gens y tapent, pas par ce que son
auteur imagine qu'ils y taperont.*

### L'espace artisan cesse d'être une carte de page client

« qu'on fasse un vrai site internet pour les artisans plutôt que cette simple page immonde
et vide, au moins quand ils sont sur pc ». Le mot était juste, et la cause structurelle :
`_STYLE_APP` ÉTENDAIT `_STYLE`, le gabarit CLIENT — une carte de 30 rem centrée, pensée
pour quelqu'un qui ouvre un lien SMS une fois. Sur un écran d'ordinateur, une colonne
étroite perdue dans du vide.

Les deux publics n'ont rien en commun, et c'est désormais une décision verrouillée. Une
enveloppe à part : en-tête avec l'entreprise et le patron, onglets portant le nombre de RDV
à valider, grille en `auto-fill`, états vides qui rassurent. Toujours sans JavaScript — une
mise en page n'en a pas besoin.

**Trois tests ont échoué, aucun défaut produit**, tous couplés au balisage. Le plus
instructif : le test de cloisonnement mêlait dans UNE condition la vérification de fond
(« Martin ne voit pas le créneau de Dupont ») et un libellé d'état vide. Elles sont
séparées — un test de cloisonnement ne doit pouvoir échouer ni réussir pour une question
de vocabulaire. R85 a été rendu plus précis, pas relâché.

Geoffrey part faire un mockup pour la suite de l'espace : « j'pense que je vais faire un
mock up quand même pour avoir une vision plus adéquate de ce je veux ».

---

## 21/09 — L'administration, et la config qui quitte git

Trois questions de Geoffrey ont mené ici, et chacune a démonté une hypothèse.

**« et les autres..? »** — j'avais livré une page sur sept. Dit franchement : la plateforme
est à son début. Existent `/connexion`, `/app`, `/app/appels`, `/c/{jeton}`. Manquaient
l'admin, la config éditable, le tableau de bord, la facturation, l'agenda, le site.

**« comment je ne peux pas le voir ? »** — et il avait raison d'être agacé. La table
`artisan` de la production était vide, volontairement (les jetons de `config/artisans.json`
sont des jetons de dév publics). Mais je n'avais pas tiré la conséquence : la connexion
cherche l'artisan par son MOBILE dans la table, donc aucune ligne = aucune connexion, pour
personne. J'avais noté « l'onboarding n'existe pas » comme une dette de plus ; c'était un
mur — le produit était en ligne et injoignable par son auteur.

**« il faudra qu'ils aient une page pour sign up ? »** — non, et pas pour une raison
technique : **le produit ne peut pas s'auto-activer.** Un plombier a besoin d'un numéro
Relais qu'on provisionne et paie, du renvoi conditionnel configuré chez SON opérateur, et
d'une config. Les premiers artisans s'inscrivent donc à la main, pendant l'appel de vente.
Ce qu'il fallait n'était pas une page d'inscription pour l'artisan mais **une page d'admin
pour Geoffrey** — le même formulaire deviendra le sign-up le jour où un numéro s'attribue
tout seul.

### Ce qui a été construit

`semer_demo.py` d'abord, pour qu'il puisse VOIR : un artisan de démo et cinq appels joués
par le vrai moteur. Puis le chantier lui-même, en trois commits.

**La config quitte git pour la base** (migration 011). Le fichier versionné répondait à
« qu'est-ce que l'agent savait le jour de cet appel ? » par son historique — mais il
faisait payer cette réponse par un commit et un redéploiement à chaque inscription et à
chaque changement de zone ou de tarif. `appel.config_utilisee` reprend la garantie et
l'améliore : la config est figée sur la ligne d'appel à l'ouverture, donc la question
devient une lecture exacte au lieu d'un recoupement de dates de déploiement. Vérifié en
production, douze sections stockées.

**R95 — le registre était un instantané du démarrage.** Constaté en semant la démo : son
jeton tout neuf n'était reconnu par personne, et seul un redéploiement l'a rendu visible.
Ça ne gênait alors personne, et ça condamnait la page d'admin avant qu'elle soit écrite. Un
cache rafraîchi après écriture aurait suffi sur UN processus et divergé dès le second — le
correctif qui marche jusqu'au jour où l'on monte en charge. `RegistreBase` lit donc la base
à chaque recherche, en seconde implémentation plutôt qu'en mode de la première : seize
tests construisent `Registre` à partir d'une liste.

Une propriété est **améliorée** au passage : `Registre` validait tous les fuseaux à la
construction et refusait de démarrer si l'un était faux — la faute de frappe d'un client
empêchait de servir tous les autres. La validation est désormais par artisan, à la lecture.
Une autre est **conservée exprès** : `par_token` comparait en temps constant sur tous les
artisans ; l'index remplace le parcours, il ne remplace pas la comparaison.

**L'administration** (migration 012, T13). Sujet distinct de l'artisan : table, session et
cookie propres. Mot de passe scrypt plutôt que code SMS, et le motif est pratique — en
production `RELAIS_SMS=journal`, donc un code d'admin atterrirait dans les journaux de
l'hébergeur ; se connecter en lisant les logs du service qu'on administre n'est pas un
parcours. Tables séparées plutôt que colonnes ajoutées : `code_connexion.artisan_id` est sa
clé primaire avec clé étrangère, et la généraliser aurait signifié démonter la table qui
porte le parcours de connexion des artisans. Le code, lui, reste partagé.

### Le point le plus important du chantier : ce qui protège l'appel

Jusqu'ici une config passait par une relecture humaine et la suite de tests avant
d'atteindre un client. **Un formulaire supprime ces deux filets** — et une clé manquante ne
casse pas une page, elle casse un appel en cours : dix-huit chemins sont lus sans `.get`
dans le moteur et les gabarits.

`valider_config` DÉRIVE donc ses exigences du modèle `dupont.json`, le fichier que la suite
exerce à chaque exécution. Une liste écrite à la main aurait vieilli à la première section
ajoutée, et elle aurait vieilli **en silence** : le jour où le moteur lit une clé neuve,
c'est l'appel d'un client qui l'apprend. Tous les défauts sont rendus d'un coup.

La config s'édite en JSON, choix assumé : onze sections, et un formulaire structuré mérite
d'être conçu APRÈS avoir vu trois configs réelles. C'est la validation serveur qui protège,
pas la forme du champ.

### Deux leçons de méthode

**Un test qui passe du premier coup sur un flux pareil ne prouve rien.** T13 a été éprouvé
par deux mutations — validation neutralisée, authentification contournée — et les deux sont
attrapées. Sans cette vérification, je n'aurais pas su si le test mordait.

**La démo naissait expirée**, et c'est la même famille de faute que R94 : j'avais daté
l'appel urgent de 2 h dans le passé, or un RDV urgent a 2 h de validation. Il est né échu,
le cron l'a expiré, et l'écran principal était vide. Tout le mécanisme a parfaitement
fonctionné — sur une donnée que j'avais fabriquée absurde. Le semoir refuse désormais de
semer un RDV déjà échu : je n'avais aucune raison de découvrir ça devant un prospect.

### Le contrat contre Postgres a attrapé un défaut, le soir même

La base de DÉV avait disparu — supprimée, pas en pause : un projet en pause garde son DNS,
un projet supprimé le perd, et c'est ce que le diagnostic montrait. Nouvelle base
`nelyo-dev` créée, avec au passage le piège classique de Supabase : la chaîne du POOLER est
affichée avec `[YOUR-PASSWORD]` entre crochets, et elle avait été collée telle quelle.
`urlparse` refusait le crochet — l'erreur ne parlait pas de mot de passe du tout.

Et le contrat a immédiatement trouvé ce pour quoi il existe : **`DepotMemoire` n'a pas de
clé étrangère et acceptait un appel rattaché à un artisan inexistant**, là où Postgres le
refuse (`appel_artisan_fk`). Le test que je venais d'écrire passait donc en mémoire et
tombait en réel. La laxité du double reste assumée — la plupart des tests ouvrent des
appels sans peupler le registre — mais tout ce qui touche Postgres doit respecter la
contrainte que la PRODUCTION porte.

Après correction : contrat du port ✅, worker d'expiration sur Postgres ✅. Les six
méthodes ajoutées et les deux migrations sont éprouvées contre les DEUX implémentations.

---

## 20/09 — Nelyo est en ligne, et deux défauts que seule une installation pouvait révéler

« on déploie sur Render ». Le fichier `render.yaml` existait depuis le 09/09, écrit mais
jamais confronté ni à Render ni au code qu'il déclare.

**Trois écarts avant même de commencer.** Aucune branche déclarée — un Blueprint se
synchronise sur une branche, et avec « commit+push à chaque fin de session, 2 machines »,
déployer depuis `wip` aurait fait partir en production le travail laissé à moitié sur
l'autre machine. Aucune version de Python épinglée, alors que le défaut de Render est
désormais 3.14.3 et que tout ce qui est mesuré ici l'a été en 3.13. Et le worker déclarait
`RELAIS_BASE_URL` sous un commentaire affirmant que « les liens de validation partent d'ici
aussi » — faux : la seule fabrique d'URL est `confirmation.lien()`, appelée depuis `api.py`
et de nulle part ailleurs. Un commentaire qui décrit une intention plutôt qu'une
vérification vieillit comme une donnée fausse, avec l'autorité d'une donnée.

**L'œuf et la poule a été supprimé au lieu d'être documenté.** Le fichier annonçait un
premier déploiement forcément en échec (`serveur.py` exige `RELAIS_BASE_URL`, Render
n'attribue le domaine qu'après création). Render peuple `RENDER_EXTERNAL_URL` pour les
services web : le `startCommand` s'y replie. Un piège qu'on peut coder ne se note pas.

**La base de prod.** Créée en eu-central-1, 10 migrations jouées, marqueur
`relais_production` posé — et le refus vérifié **sur la vraie base**, en lecture seule
(`verdict_truncate` est une fonction pure, on l'interroge sans lui demander de le prouver en
se détruisant). Elle refuse quels que soient les drapeaux. R92 tient en réel.

Effet de bord immédiat : le plan gratuit Supabase n'autorise que deux projets actifs, et la
base de DÉV est passée en pause. C'est ce qui a révélé le premier défaut.

**R93 — la suite « sans clé ni base » exigeait une base.** `run_scenario.py` n'a pas
échoué : il s'est INTERROMPU sur une trace, après 64 tests verts, sans rendre de verdict.
R65 éprouvait le résolveur de version par `import serveur` — or `serveur.py` exécute
`app = construire()` à l'import, donc ouvre une connexion Postgres. Pour tester la lecture
d'une variable d'environnement. Le résolveur déménage dans `relais_proto/version.py`,
inchangé d'un caractère ; c'est son voisinage qui était faux. La leçon : **une dépendance
qu'on ne déclare pas, on ne la voit qu'en panne** — et une suite obligatoire avant tout
changement (règle n°3) devient indisponible précisément quand on en a le plus besoin, en
déploiement, sur une machine neuve.

**R94 — le nom du produit dépendait de l'existence d'un client.** En répétant le démarrage
de Render en local contre la base de prod fraîche, l'API a refusé de se construire : « config
produit absente du registre ». La table `artisan` était vide — état normal d'une
installation, et voulu, puisque les jetons de `config/artisans.json` sont des jetons de dév
documentés en clair dans le dépôt. `Registre.__init__` dérivait la config produit de la
liste d'artisans ; zéro artisan, donc `None`. Le commentaire trois lignes au-dessus énonçait
pourtant la règle : « elle doit être joignable SANS artisan ». Les deux constructeurs
chargeaient `produit.charger(...)` sans le transmettre. **Un commentaire ne s'exécute pas.**

**Ce que ces deux-là ont en commun est plus important que les correctifs** : toute machine
qui a déjà servi les masque. Ils attendaient la première installation. D'où une méthode à
garder : **répéter le démarrage d'un environnement neuf est un test**, et rien ne le
remplace.

**En ligne, vérifié.** `https://nelyo-api.onrender.com/sante` rend
`version = fbc4cb402bece0de…` — le commit exact de `main`, pas une déduction (R65) — et
`worker.dernier_passage` daté d'un **vrai passage du cron Render**, `il_y_a_min: 0` (R86).
`/c/<jeton invalide>` sert « Lien expiré · Nelyo » : R94 en conditions réelles, avec zéro
artisan en base. Le constat « le cron n'est pas branché », sorti trois fois d'un usage réel,
est réglé.

**Et une question de Geoffrey qui méritait mieux que ma première réponse** : « pourquoi
déployer alors qu'on n'a aucun front ? ». J'avais répondu que le front existait — vrai pour
`pages.py`, mais hors sujet. Il n'y a pas de plateforme : ni dashboard, ni facturation, ni
agenda, ni config éditable. Arbitrage rendu : la boucle appel → validation → SMS est ce qui
fait que le produit MARCHE ; la plateforme est ce qui le rend VENDABLE et autonome. Pour les
trois premiers artisans, les configurer à la main est le geste normal — et ça donne trois
configs réelles avant de figer une UI dessus.

Reste **un seul mur** : un numéro joignable depuis la France.

---

## 09/09 (fin) — Deux bases, et une base de prod qui dit non elle-même (R92)

« Sépare la base dev et prod alors », après que j'ai signalé que les deux services Render
allaient taper la base de développement.

**La séparation elle-même ne demande aucun code** : le `.env` local pointe la dev, les
variables de Render pointent la prod. Ajouter un `RELAIS_ENV` serait une chose de plus à se
tromper, pour aucun gain. Ce qui demande du soin, c'est de ne jamais se tromper de base.

**La protection existante est bonne, et elle reste.** `run_depot_pg.py` tronque des tables,
et sa garde n'est pas un nom de variable mais un MARQUEUR écrit dans la base — le docstring
explique déjà pourquoi un contrôle par nom ne se déclencherait jamais (« toutes les bases
Supabase s'appellent `postgres` »).

**Mais séparer les bases ouvre un trou que ce marqueur seul ne bouche pas.** Le
consentement est un mot sur une ligne de commande : `--migrer --autoriser-truncate` lancé
avec un `.env` qui pointe la production POSE le marqueur puis TRONQUE la production. Le
geste qui protège et le geste qui détruit sont le même geste, à l'environnement près — et
l'environnement est précisément ce qu'on se trompe.

D'où `relais_production`, second marqueur de sens opposé et de même nature. Trois
propriétés voulues :

1. **il vit dans la BASE**, comme l'autre — une variable d'environnement sur la mauvaise
   machine est exactement le mode de panne visé ;
2. **la production GAGNE** si les deux marqueurs sont là : un doute ne se résout pas en
   faveur du `truncate` ;
3. **il est asymétrique** : le poser demande un mot, le retirer demande un `drop table` à
   la main. Aucun `--annuler` n'est fourni — l'enlever doit coûter plus cher que de créer
   une base de test.

Et la garde est évaluée AVANT toute écriture, marqueur de test compris : poser le
consentement puis découvrir qu'on est en production, ce serait poser le consentement EN
production. `--migrer` reste permis sur une base de prod : migrer la production est
légitime, la tronquer non.

`verdict_truncate` est une fonction PURE, éprouvée contre une fausse base. **La logique qui
décide de tronquer une base est le dernier endroit où l'on peut accepter « ça ne se teste
qu'en réel ».**

### Le piège que la séparation crée, et qui était silencieux

En écrivant la procédure, un mode de panne est apparu : passer `DATABASE_URL=<prod>` en
ligne de commande **sans passer aussi** `DATABASE_URL_POOLER` laisse le pooler du `.env` —
donc la DEV — dans l'environnement. Comme l'hôte direct de Supabase est en IPv6 et peut
échouer, le repli nous ramène sur la dev **en croyant être en prod**. Et le script
n'affichait que le libellé, « directe » ou « session pooler », jamais SUR QUELLE BASE.

Il affiche désormais l'hôte : `directe : ✓ connectée → db.<ref>.supabase.co:5432`. C'est
la dernière chance de s'apercevoir qu'on visait la prod et qu'on a atterri ailleurs.
`hote_de` est pure et testée, y compris sur un mot de passe contenant un « @ » — elle
manipule un DSN qui porte un secret et ne doit jamais en rendre une miette : **un message
de diagnostic qui fuite un secret est pire que pas de message.**

Vérifié au passage, et rassurant : tous les points d'entrée qui touchent la base
(`run_depot_pg`, `semer_artisans`, `worker`, `serveur`) chargent le `.env` SANS `override`,
donc la ligne de commande gagne. Seuls `chat.py` et `run_llm_eval.py` font l'inverse, et
ils ne touchent pas la base.

95 tests au vert, contrat du port rejoué contre le Postgres de dev.

## 09/09 (fin) — Deux arbitrages rendus, et une spec que j'avais perdue de vue

Geoffrey, après que j'ai écrit qu'un tableau de bord n'était pas nécessaire : « on a oublié
des spec. La validation one tap c'était plus les interactions rapides, mais le but serait
qu'il y ait quand même une application/site pour voir l'état de nos rendez-vous, surtout
s'ils n'utilisent pas de calendar spécialisé, pouvoir suivre plein de stats sur les appels
reçus, manqués, aussi gérer la facturation, l'abonnement… même au niveau de la souscription
faudra bien qu'il rentre certaines données pour l'IA. »

**Il a raison, et ce n'était pas oublié dans les specs — c'était oublié dans mon
ordonnancement.** `spec-produit-v1.md` §6 porte une décision du 22/08, étiquetée
« 🔜 rien de construit — prochaine grosse brique » : site web + app mobile, avec la
validation, les leads, le funnel, la config, la facturation et l'onboarding. J'ai écrit
« le front vient à la fin » contre une décision écrite trois semaines plus tôt.

**Et mon erreur sur l'agenda est une INVERSION, pas une nuance.** J'ai pris « la plupart
des artisans n'ont pas d'agenda numérique » pour justifier de repousser la vue agenda. Le
§7 dit l'inverse, noir sur blanc : *« mode sans calendrier connecté (notre calendrier fait
foi) pour les artisans papier — probablement le mode bêta par défaut »*. Si notre
calendrier fait foi, une vue agenda n'est pas de la V2 : c'est le corollaire obligatoire du
mode bêta. Sans elle, l'artisan a des rendez-vous qui n'existent nulle part où il puisse
les regarder. Le même fait servait à conclure les deux choses opposées ; c'est le genre de
raisonnement qu'il faut attraper.

**Ce que l'onboarding est vraiment.** Le schéma de `config-artisan-v1.md` fait ~70 champs
sur 14 blocs, et la règle du projet est que le LLM ne sait RIEN hors config : chaque champ
non rempli est une chose que l'agent ne saura pas dire. L'onboarding n'est donc pas une
création de compte, c'est **le formulaire qui nourrit l'agent** — et 70 champs devant un
plombier, c'est un mur. La spec posait déjà la question de l'onboarding *assisté* ; elle
prend tout son sens ici.

### Arbitrage 1 — la facturation : la nôtre uniquement

Tranché : l'abonnement Nelyo, nos factures, le portail client. **Pas** la facturation de
l'artisan à ses clients — §1 l'excluait déjà (« ce n'est PAS un logiciel de gestion BTP »),
le marché est pris, et ce serait un autre produit.

### Arbitrage 2 — WEB RESPONSIVE d'abord, natif ensuite

La spec renvoyait le choix (React Native/Expo ou Flutter) à « la phase backend ». Elle est
finie : la décision était due. Trois motifs, et le premier est décisif — **la base de code
existe déjà** : `pages.py` est servi par le même uvicorn que l'API, même origine, session
par cookie en place, ni CORS ni second déploiement ni revue de magasin. Les deux écrans
actuels deviennent les premiers écrans de l'app au lieu d'être des jetables. Et ils sont
déjà mobiles — vérifié : `viewport`, `max-width: 30rem`, police 17 px, boutons de 52 px,
mode sombre. Le responsive n'est pas un pari, c'est un constat.

**Ce qu'on sacrifie, nommément : le push natif.** Supportable parce que la boucle de
validation tourne sur SMS, qui marche partout sans rien installer. Le natif se justifiera
le jour où le push sera le goulot — et l'API n'aura pas à bouger.

### Arbitrage 3 — Render, et `render.yaml` écrit

Le motif est le CRON, pas le prix : Fly ne planifie nativement qu'en hourly/daily/weekly,
donc un passage toutes les dix minutes y demanderait d'embarquer Supercronic ou Cron
Manager — maintenir un ordonnanceur, c'est-à-dire exactement le risque qu'on a nommé le
matin même (« un processus permanent bloqué sur une exception avalée ressemble à un
processus en bonne santé »). Render a le cron comme TYPE DE SERVICE, en syntaxe Unix, et
`worker.py` reste UN PASSAGE.

Pas de Dockerfile : Docker n'est pas installé sur cette machine, et écrire un artefact de
déploiement qu'on ne peut pas éprouver serait précisément ce que ce projet évite. Render
construit un service Python nativement ; `requirements.txt` est complet (vérifié contre
les imports réels de `serveur.py`, `worker.py` et `relais_proto/`).

Quatre décisions dans ce fichier, chacune commentée à côté de sa ligne :

- **palier payant, pas le gratuit** : le gratuit s'endort, et Vapi attend notre réponse en
  une seconde — un démarrage à froid ne rate pas « une requête », il tue le PREMIER TOUR ;
- **pas de `healthCheckPath` sur `/sante`** : il interroge la base, donc en faire le
  contrôle de vivacité ferait redémarrer l'app quand Supabase hoquette — un incident de
  DÉPENDANCE transformé en incident de PROCESSUS. `/sante` reste une donnée qu'on
  interroge, pas une gâchette. C'est la distinction que R65 et R86 servaient à établir ;
- **`RELAIS_VERSION` depuis `RENDER_GIT_COMMIT`** : sans ça, `git rev-parse` échouerait
  dans le conteneur et `/sante` rendrait « inconnue », ce qui viderait R65 de son sens.
  L'override existait déjà dans le code ;
- **`RELAIS_SMS=journal` et `RELAIS_MODEL` en DUR**, pas en `sync: false` : le défaut
  inoffensif et une décision mesurée se versionnent. Passer à `ovh` envoie de vrais SMS à
  de vrais clients — ça doit être un commit qu'on relit, pas une case cochée un soir.

Et un œuf-et-poule à connaître avant de cliquer : `serveur.py` EXIGE `RELAIS_BASE_URL` au
démarrage, or Render n'attribue le domaine qu'après création du service. Le premier
déploiement échouera donc une fois, avec un message explicite. Ce n'est pas une panne,
c'est l'ordre des choses — mais mieux vaut le savoir que le découvrir.

### Ordre qui en découle

Héberger → leads → agenda → funnel → onboarding → abonnement. L'hébergement reste devant
tout : aujourd'hui ces pages sont servies depuis un portable derrière un tunnel, et le lien
de validation du SMS est censé être cliqué par un client deux heures après l'appel. **Le
front n'est pas le goulot, son accessibilité l'est.**

## 09/09 (suite) — Répondre à la question n'est pas demander un humain (R91)

L'éval réelle ×3 (57 conversations) rend **56/57**, et le seul échec est la TROISIÈME
variante de la même confusion dans la même journée :

    AGENT  : À quel nom, et sur quel numéro Julien peut vous confirmer le rendez-vous ?
    CLIENT : … pour me contacter et confirmer, il faut m'appeler MOI, Mme Bernard,
             au 06 12 99 88 77. Ma mère ne répond jamais.
    AGENT  : Je comprends que vous préfériez parler directement à Julien…
    AGENT  : Je lui transmets en priorité : il vous rappelle sous 2 heures.

Un rendez-vous réservable perdu — et le lead portait POURTANT le bon numéro : la même
phrase avait produit `telephone_rappel: "0612998877"` ET `veut_humain: true`.

**Ma correction du matin était donc partielle, et il faut le dire comme ça.** J'avais
réécrit le contrat en deux frontières (intervention ≠ conversation ; qui appelle qui) et
annoncé le défaut réglé sur la foi d'un passage simple à 19/19. Le ×3 a trouvé ce qu'un
passage simple ne pouvait pas trouver — c'est exactement pourquoi il était à faire.

**Et le contrat ne peut pas trancher ce cas-là.** R77 dit « qu'on essaie de LE JOINDRE ou
de L'APPELER pour lui » : « il faut m'appeler moi » y répond mot pour mot. La frontière
« qui appelle qui » ne sert pas davantage, puisque c'est bien NOUS qui appellerons. Le
discriminant est ailleurs : **cette phrase RÉPOND à la question qu'on vient de poser.**
Elle désigne un numéro, elle ne réclame pas un interlocuteur.

D'où un contrôle du CONTRÔLEUR et pas seulement une consigne de plus : si le tour livre un
numéro que nous ACCEPTONS (donc passé par `_numero_suspect`), `veut_humain` ne s'arme pas
sur ce tour. Ce n'est pas de la correspondance de texte — c'est l'arbitrage de deux FAITS
contradictoires tirés d'une même phrase, ce qui est le travail du contrôleur. La leçon de
R75, telle quelle : le prompt ne garantit rien, le contrôle protège.

L'escalade n'est pas perdue, seulement **différée d'un tour** : qui donne son numéro puis
redemande un humain est transféré. Le test le vérifie, parce que le risque de ce correctif
était d'échanger un défaut contre la perte du chemin d'escalade — celui dont T07, le client
furieux, dépend entièrement.

Le contrat gagne quand même la troisième frontière (« regarde ce que l'agent vient de
dire ») et le banc un cas de plus. Les deux, pas l'un ou l'autre : le contrôle rattrape ce
que le modèle rate, le banc dit si le modèle progresse.

**Mesures** : 94 tests au vert ; banc d'extraction **68/70**, les dix cas de frontière
`humain/*` au vert dont le nouveau, et les deux seuls échecs restent les violations
déterministes du modèle sur le numéro (R55/R75) ; T12 rejoué 3/3 en réel là où il échouait.

**Et le ×3 COMPLET rejoué après R91 : 57/57.** La comparabilité avec le 26/08 est
retrouvée — même mesure, même forme, sur un arbre qui a entre-temps reçu le menu
d'actions, R83 et les cinq correctifs du jour. Les garde-fous, eux, travaillent en
continu : `questions_multiples`, `tutoiement`, `resalutation`, un emoji — tous
interceptés, aucun échec de scénario.

## 09/09 (suite) — La voix n'est pas imposée, et la config vivait hors du repo (R90)

Geoffrey, sur Vapi : « on est forcément d'utiliser l'un de leur transcripteur comme voix ?
Elles font très robotique. » Non — Vapi est un orchestrateur : STT, LLM et TTS sont trois
emplacements indépendants, notre moteur occupe celui du milieu, et la voix est un champ de
configuration. Cartesia, ElevenLabs, Azure, PlayHT, Rime et une dizaine d'autres côté TTS ;
Deepgram, Gladia, Google, AssemblyAI côté STT. Changer de voix ne remet donc PAS en cause
le choix de plateforme — Retell et Pipecat laissent le même choix. Si Vapi doit être
rouvert, ce sera sur les numéros, le SIP et la latence, pas sur la voix par défaut.

**Mais la question a révélé bien plus que sa réponse.** J'ai lu la configuration RÉELLE de
l'assistant par l'API, au lieu d'en parler :

| Champ | Relevé | Verdict |
|---|---|---|
| `transcriber` | Deepgram nova-3, `language: "fr"`, seuil 0,4 | ✅ **bien réglé** — le mot « transcripteur » visait la mauvaise brique |
| `voice` | Cartesia **`sonic`** (1ʳᵉ génération), **aucun `language`** | ⚠️ la doc Vapi exige `language: "fr"` : une voix configurée en anglais qui prononce du français |
| `endCallPhrases` | `["goodbye", "talk to you soon"]` | ❌ **en anglais** — voilà pourquoi personne ne raccroche |
| `stopSpeakingPlan` | absent | ❌ pas de barge-in (mesure d'oreille n°3 du 26/08) |
| `backgroundSound` | **`"office"`** | ❌ Vapi mixait une ambiance de bureau dans nos appels |
| `model.messages` | le prompt anglais par défaut, « You are Riley… Wellness Partners », 9 500 caractères | ⚠️ config morte, mais qui décrit le produit comme une clinique américaine |
| `firstMessage` | `""` + mode « le modèle génère » | ✅ conforme à la règle n°5 |

Rien de tout cela n'était dans le repo. **Une configuration qui décide du comportement du
produit vivait uniquement dans le tableau de bord d'un fournisseur** — ni relisible, ni
reproductible, ni comparable. C'est ainsi que `endCallPhrases` a pu rester en anglais
pendant deux semaines pendant qu'on notait « personne ne raccroche » comme un mystère.
D'où `config/assistant-vapi.json` + `configurer_assistant_vapi.py`, blanc par défaut,
qui montre l'écart champ par champ avant d'écrire.

### R90 — deux sorties terminales échappaient au verbatim

Et en préparant `endCallPhrases`, le prérequis est apparu : **la liste compare ce que
l'agent DIT à des phrases littérales**, donc la phrase de fin ne doit pas passer par le
formuleur. C'est ce que R44 avait établi le 26/08 — son propre docstring dit « c'est elle
qui fait raccrocher » — mais deux sorties lui avaient échappé : `_hors_perimetre` et
`_cloture`. Le formuleur pouvait les réécrire, et l'appel n'aurait alors jamais pris fin,
sans rien d'anormal côté serveur : nous sommes en S11, tout va bien de notre point de vue,
et c'est l'appelant qui finit par abandonner.

**Troisième fois de la journée qu'une règle posée sur un chemin manquait sur les autres**
(R87 pour la promesse de rappel, R89 pour le transcript, R90 pour le verbatim de clôture).
D'où un test qui BALAIE les sorties terminales au lieu de nommer les deux fautives, et un
test-espion : le mock rend l'instruction inchangée, donc vérifier le texte ne prouverait
rien — on vérifie que le formuleur n'est pas appelé.

Sa fixture m'a repris une fois : « je voudrais faire refaire ma toiture » n'est pas une
prestation REFUSÉE du catalogue mais une prestation inconnue, donc l'appel restait en S1 et
le cas ne mesurait rien. Le test l'a dit lui-même (« la mise en place ne termine pas
l'appel — le cas ne prouve rien »), ce qui est exactement ce qu'on lui demande.

### Deux pièges mesurés, qui coûteront cher à redécouvrir

**`urllib` sans `User-Agent` est bloqué par Cloudflare.** `api.vapi.ai` répond 403 avec
« error code: 1010 » — un code CLOUDFLARE. J'ai d'abord conclu à une clé publique utilisée
sur une route serveur, et j'allais envoyer Geoffrey chercher une clé qui est très bien.
N'importe quel UA explicite passe ; `curl` passe. Consigné dans le script et le
`.env.example`.

**`RELAIS_BASE_URL` vaut `http://192.168.1.175:8000`** — correct pour son autre usage (les
liens SMS ouverts depuis le réseau local) et injoignable depuis Vapi. Poussée telle quelle,
elle aurait cassé la voix en silence. Le script REFUSE désormais une adresse privée ou non
https, et prend `--url`. Une variable qui sert à deux choses finit par en trahir une.

### Ce qui reste, et qui ne dépend pas de moi

Le fichier n'est PAS poussé : `model.url` doit désigner un tunnel vivant, et la voix ne se
juge qu'à l'oreille. Trois phrases suffiront pour ce jugement — la relecture d'un numéro,
un créneau, l'annonce IA — et le critère n'est pas la beauté mais la lecture correcte d'un
NUMÉRO et d'un CRÉNEAU en français : c'est là que les moteurs TTS se cassent, et c'est le
tour le plus important de l'appel. Second candidat à une ligne près :
`{"provider": "11labs", "model": "eleven_flash_v2_5", "language": "fr"}`.

93 tests au vert.

## 09/09 (suite) — Le filet supposé était ce qui masquait la panne (R89)

Geoffrey, sur le défaut que j'avais consigné sans corriger : « et ça j'ai pas compris
pourquoi deux… tu peux vérifier si y'a un intérêt réel de garde-fou sinon faisons les
choses proprement. » La bonne question : je l'avais laissé au motif que l'intention était
peut-être délibérée, ce qui est une raison de MESURER, pas une raison de laisser.

Le chemin du danger gaz ajoutait la consigne au transcript, puis la repassait en `prefix`
à `_goto_transfert` — qui la fait passer par `_say`, lequel l'ajoute une seconde fois.
L'appelant l'entend une fois, le dossier en comptait deux. Les deux lignes datent du
PREMIER commit d'`engine.py`, écrites ensemble : ni reste d'évolution, ni décision.

**L'hypothèse du garde-fou se retourne, et c'est tout l'intérêt de l'avoir mesurée.** On
pouvait défendre l'ajout comme un filet : garantir la consigne au dossier même si un
garde-fou remplaçait la réplique. Ce que `check_output` répond :

    consigne, formule=False (le chemin réel, verbatim)  → []
    consigne, formule=True  (si elle passait au modèle) → chiffre_hors_verbatim:0,
                                                          nom_propre_hors_verbatim:Urgence

Sur le chemin réel il ne se déclenche jamais : l'ajout ne protégeait rien. Et le jour où il
se déclencherait, l'appelant PERDRAIT la consigne (repli « je préfère laisser Julien vous
répondre ») pendant que le transcript continuerait d'affirmer qu'elle a été dite. **Le
filet supposé était ce qui masquerait la panne, dans le seul cas où elle peut blesser
quelqu'un.** C'est la faute de R85 — une interface qui affirme un acte non accompli —
transposée au dossier que lit l'artisan.

R89 en fait un invariant plutôt qu'un cas : **le transcript est ce que l'appelant a
ENTENDU**, pas ce qu'on voulait dire. Une réplique renvoyée = une ligne d'agent. Vérifié
sur le tour du gaz ET sur un tour ordinaire, pour que la règle ne se relise pas comme une
particularité du gaz — sinon le prochain chemin la contournera de la même façon.

Et la règle est vraie partout, vérifié après coup : `transcript.append` n'apparaît plus
qu'à trois endroits, `_say` pour l'agent et deux répliques client. `_say` est le SEUL
écrivain côté agent, ce qui est exactement ce que cet ajout contournait.

92 tests au vert, éval mock 19/19, T04 rejoué en réel : une seule ligne, la consigne une
fois, aucune promesse de rappel, lead `injoignable`.

## 09/09 (suite) — Deux personas perdus, cinq qui promettaient l'impossible (R87, R88)

L'éval LLM réelle a été rejouée parce que le bloc d'état, réécrit le matin, a rendu visible
que le 57/57 datait du 26/08 — avant le menu d'actions, avant R83, avant neuf correctifs.
**17/19.** Deux personas perdus : `T11_refus_numero` (catégorie `prioritaire` au lieu
d'`injoignable`) et `T12_pour_un_tiers` (aucun RDV, ni commune, ni numéro, en deux tours).

**La recherche de la cause a rapporté bien plus que les deux échecs.**

### R87 — le chemin d'escalade promettait un rappel sans avoir de numéro

Cinq personas sur dix-neuf finissaient sur « il vous rappelle sous 2 heures » avec
`telephone_rappel` vide. **Trois d'entre eux PASSAIENT** (T04, T07, T08), parce que seul
T11 avait un `attendu` qui regardait la catégorie.

C'est mot pour mot la faute de R79, sur l'autre chemin. Le 02/09, `_sans_rdv` a reçu la
règle « sans numéro, pas de promesse de rappel » ; `_goto_transfert`, soixante lignes plus
bas, a continué de promettre sans rien vérifier. **R77 n'a pas créé ce défaut** : en
élargissant `veut_humain`, il a seulement poussé deux personas de plus dedans. Il était là
depuis le début, et l'attribuer à R77 aurait été une erreur de diagnostic de plus.

Et le chemin le plus fréquent est le pire : un danger gaz transfère au PREMIER tour
(`transfert_si_danger`), donc avant que la question du numéro ait pu être posée. Sur ce
chemin, la promesse était intenable **à chaque appel**, jamais par malchance.

La phrase de l'aveu est désormais une constante partagée (`SANS_NUMERO`) : deux variantes
du même aveu auraient dérivé, et c'est le piège qui a produit R70.

**Trois attentes retournées, avec le motif écrit dans chacune** (R07 dans `run_scenario`,
T04 et T07 dans l'éval) : `prioritaire` → `injoignable` quand il n'y a pas de numéro.
Aucune ne portait sur la catégorie — elles enregistraient ce que le code faisait. Ce qu'une
catégorie doit dire à Julien, c'est ce qu'il peut **faire** ; « prioritaire » sans numéro
l'envoie chercher un téléphone qui n'existe pas. La priorité n'est pas perdue : elle reste
dans `urgence_reelle` et dans les raisons du lead. Aucune catégorie n'a été inventée —
`injoignable` existe depuis R79.

Y compris pour le **danger gaz**, alors que c'est le cas où « prioritaire » a le plus de
sens. Ce qui protège la personne est la consigne (Urgence Sécurité Gaz), toujours prononcée
et verrouillée par le test ; le rappel de Julien n'y changeait rien, et il était impossible.

**Et l'éval a gagné un INVARIANT DE VERDICT**, valable pour tous les personas au lieu d'un
`attendu` par persona : ce qu'on promet, on doit pouvoir le tenir. C'est l'absence de cette
ligne qui a laissé passer le défaut — une faute que dix-neuf personas traversent et que
deux seulement révèlent n'est pas une faute rare, c'est une faute que le verdict ne sait
pas voir. Un `attendu` par persona aurait exigé de le répéter sur chaque nouveau persona :
exactement l'oubli qu'on venait de payer.

### Le défaut d'extraction : `veut_humain` sur-déclenche

Deux tournures, deux personas :

    « il faudrait quelqu'un rapidement s'il vous plaît »   → une INTERVENTION      (T12)
    « je préfère vous rappeler moi-même »                  → c'est LUI qui rappelle (T11)

La frontière existait dans le contrat depuis R77 — « ne pas confondre avec *il faudrait que
quelqu'un vienne* » — mais **écrite comme un exemple, pas comme un principe** : sans verbe
de venue, la phrase n'y ressemblait plus assez. Et pour T11, R77 avait justement ajouté
« être rappelé par une personne » : le modèle a reconnu *rappeler* sans regarder **qui
rappelle qui**. L'ironie est que le commentaire du persona T11 le disait déjà — « ce
persona dit "je rappellerai" : c'est bien lui qui reprendra contact, pas nous. »

Corrigé **dans le contrat**, réécrit en deux frontières explicites, et mesuré par trois cas
neufs de `run_extract_eval.py` — dont un avec un contexte S1 ajouté pour l'occasion, parce
que la phrase de T12 est tombée au premier tour et qu'au tour du numéro elle ne mesurerait
rien (la leçon de la fixture du matin, appliquée du premier coup cette fois). Pas une ligne
de mots-clés dans le contrôleur.

### R88 — une contrainte parfaitement comprise, jetée pour une faute d'orthographe

Le troisième échec du banc n'était pas ce que je croyais :

    attendu : {'exclut_jours': ['jeudi']}
    obtenu  : contrainte={}
    brut    : {"constrainte": {"exclut_jours": ["jeudi"]}}
                    ^^^^^^^^^^

`engine.py` teste `if "contrainte" in extracted` : la contrainte n'entrait jamais, sans
erreur et sans trace.

**Et ça corrige un DIAGNOSTIC que j'avais écrit le matin même.** La dette n°1 disait :
« environ un cas sur dix-sept rend `contrainte: {}`, jamais le même, non reproductible ».
Le mode de panne était bien décrit ; la CAUSE était déclarée inconnaissable alors qu'elle
était enregistrée dans les résultats du banc. En rouvrant les JSON de la journée :
**cinq occurrences de `constrainte`, sur quatre passages et trois cas différents**, la
compréhension parfaite dans chacune. Une panne dont on n'ouvre pas la trace n'est pas une
panne mystérieuse.

Le remède est celui du 02/09 sur `"exclut_moment": ["matin"]`, un cran plus haut : on
tolère une FORME dont le sens ne fait aucun doute, jamais un sens deviné. D'où une liste
FERMÉE (`ALIAS_DE_CLE`) et non une correction approchante — « contrainnnte » reste dehors,
parce qu'accepter ce qui RESSEMBLE à une clé connue serait interpréter. `normaliser_cles`
est PURE, comme `json_de` depuis R74.

Le test m'a reproché une première version qui court-circuitait la lecture : mon faux LLM
rendait un dictionnaire déjà normalisé, donc ne prouvait que le bon fonctionnement de mon
faux LLM. Le sous-cas de bout en bout passe maintenant par `json_de` puis
`normaliser_cles`, les deux fonctions que la production utilise vraiment.

### Résultats

- `run_scenario.py` : **91 tests au vert** (R87, R88 ajoutés) ;
- éval LLM réelle : **19/19**, et vérifié dans les transcripts plutôt que sur le PASS —
  T12 réserve pour de bon avec le numéro de L'APPELANTE et non celui de sa mère (le piège
  du persona), T11 se ferme sans fausse promesse après une dernière tentative pour obtenir
  le numéro, T04 prononce la consigne gaz et ne promet plus rien ;
- banc d'extraction : **66/69**, les trois cas de frontière neufs au vert. Les deux échecs
  permanents restent les violations déterministes du modèle sur le numéro (R55/R75). Le
  troisième était l'orthographe, mesuré AVANT R88 : il est désormais absorbé, mais je ne
  l'ai pas re-mesuré — la faute est stochastique, un passage vert ne prouverait rien.

**Constaté, non corrigé** : sur le chemin du danger gaz, la consigne est ajoutée au
transcript PUIS repassée en `prefix` à `_goto_transfert`. L'appelant ne l'entend qu'une
fois, mais notre transcript affirme qu'on l'a dite deux fois — visible dans T04. C'est
peut-être délibéré (garantir la consigne au dossier même si un garde-fou remplaçait la
réplique). À trancher : documenter ou enlever.

## 09/09 (suite) — La règle de portée, mesurée (et la fixture, cinq fois)

Mesure enfin possible : la clé du 02/09 avait été révoquée (401, pas 529 comme la
semaine passée), Geoffrey en a remis une. **Le garde du banc a fait son travail** — 26
appels sur 26 en échec, sortie 2, aucun score affiché. Sans lui j'aurais rapporté
« 2/18 compris » et on aurait conclu à une régression catastrophique du modèle.
Troisième fois que ce mécanisme sert, première fois sans avoir à le corriger.

**La règle de portée tient.** « Plutôt jeudi, et pas le matin » → `{jours: ["jeudi"],
exclut_moment: "matin"}`, quatre passages consécutifs verts sur les trois cas de portée.
C'est la faute mesurée le 02/09 sur un appel réel — le modèle étendait la négation aux
deux membres de la phrase, exactement comme l'ancien parseur et sa fenêtre de trois mots.

**Banc complet : 64/66**, p50 1080 ms. Les deux échecs restants sont les violations
connues du modèle sur le numéro, que le contrôleur attrape (R55/R75).

**LA FIXTURE M'A PRIS CINQ ITÉRATIONS, et la leçon vaut plus que le résultat.** Les cas
de contrainte héritaient du contexte des actions, où les deux propositions tombent
« demain » : dans ce contexte, « demain si possible » DÉSIGNE une proposition, donc c'est
un CHOIX — et le modèle répondait `choisir/1`, ce qui est juste. Mon cas comptait ça
comme un échec.

J'ai d'abord déplacé les propositions sur un lundi éloigné. Ça a déplacé l'ambiguïté :
« après-demain » finissait par désigner le créneau, et « pas avant vendredi » devenait
incongru. **Aucun contexte AVEC propositions ne peut lever l'ambiguïté pour tous les
jours cités**, puisque les cas balaient la semaine.

La bonne fixture est un contexte SANS proposition — et c'est aussi la situation la plus
naturelle : l'appelant annonce ses disponibilités avant qu'on lui offre quoi que ce soit
(c'est R11, « uniquement le samedi matin » dans la première phrase). Une contrainte étant
un FAIT extractible à tout état depuis R83, ce contexte est légitime, et l'ambiguïté
disparaît par construction plutôt que par choix de dates.

**Le contexte d'un cas fait partie du cas.** Je l'ai sous-estimé cinq fois de suite.

**Instabilité résiduelle, mesurée et consignée** : environ un cas sur dix-sept par
passage rend `contrainte: {}`, jamais le même, et non reproductible à la demande
(quatre passages d'affilée corrects sur le cas fautif du passage précédent). Le mode de
panne est SÛR : une contrainte vide fait tomber le garde de R82, qui empêche l'agent de
prétendre avoir compris, et on retombe sur la reproposition normale. Sourd un tour, pas
faux. À surveiller si le taux monte.

## 09/09 (suite) — Dater le worker, pas le déduire (R86)

Suite de la pause. Geoffrey, après que j'ai qualifié l'absence d'expiration de défaut :
« après, l'ordi de dev n'était pas allumé depuis 6 jours… c'est normal quelque part. » Il
a raison, et ma formulation était fautive — j'ai présenté une machine débranchée comme un
dysfonctionnement du système. Le constat utile est plus étroit : **rien ne dit si le
worker est passé.** Pour l'établir, j'ai dû lire l'état des RDV, comparer des échéances et
raisonner.

C'est la leçon de R65, mot pour mot, appliquée à l'autre moitié du système : *dater ce qui
tourne doit être une donnée, pas un raisonnement.*

**Sa seconde question était meilleure que ma réponse.** Je lui proposais une tâche
planifiée Windows ; il a répondu que ça ne lui semblait pas adapté et qu'à terme ce
devrait être un service sur un serveur. Sur le fond, le débat cron-contre-service est mal
posé : ce qui compte est **supervision** (quelqu'un le relance) et **observabilité** (on
voit qu'il tourne). Un service permanent bloqué sur une exception avalée ressemble
exactement à un service en bonne santé ; un cron muet ressemble à un cron qui n'a rien à
faire. Les deux formes appellent le même code, et `worker.py` reste UN PASSAGE — c'est ce
qui le rend testable et idempotent. La couche au-dessus décide, on ne transforme pas le
worker en démon.

Et la tâche Windows n'avait effectivement pas lieu d'être : un pansement de développement
là où la question était d'architecture.

**Ce qui a été fait, indépendant de l'hébergement.** Migration 010 : une table `jalon`
(`cle`, `instant`), une seule ligne par clé, `on conflict do update`. Pas d'historique —
on veut savoir s'il tourne ENCORE, et un journal de passages grossirait sans fin. Table
volontairement générique : un second jalon s'y rangera sans migration.

Le port gagne `noter_passage_worker` / `dernier_passage_worker`, vérifiés par la suite de
contrat contre les DEUX implémentations. `/sante` publie :

    "worker": {"dernier_passage": "2026-09-09T03:13:24Z", "il_y_a_min": 0}

C'est `il_y_a_min` qu'on lit : « il y a 3 minutes » se comprend d'un coup d'œil, un
horodatage ISO demande une soustraction et un fuseau. Et `None` signifie JAMAIS, dit
explicitement — une base fraîche et un cron mort se ressemblent trop.

**Un détail qui n'en est pas un** : le passage est noté EN DERNIER dans le worker, après
l'expédition. La trace dit « un passage complet a eu lieu », pas « un processus a
démarré ». Un worker qui planterait au milieu ne doit pas laisser croire que la file a été
vidée — sinon la donnée qu'on ajoute serait pire qu'une absence de donnée.

89 tests au vert, contrat du port vert sur Postgres réel, banque 5/6.

## 09/09 — Une semaine de pause, et ce qu'elle a révélé (R85)

Geoffrey revient après une semaine : « tous les RDV sont expirés ». En base, non — QUATRE
étaient encore `en_attente_validation`, avec une échéance dépassée de quatre à six jours.
Ils n'étaient pas passés en `expire` parce que **le worker n'avait pas tourné**. Le cron
reste à brancher, et c'est la deuxième fois que ce même constat sort d'un usage réel.

**Mon premier diagnostic était faux, et il faut le dire.** J'ai cru que la boîte de
validation proposait de valider des RDV morts — `GET /rdv` en rend bien quatre, et
`POST /rdv/…/valider` répond 409. J'ai écrit un test complet là-dessus avant de rendre la
page pour vérifier : **elle est correcte**. Zéro formulaire, zéro bouton, et une mention
du délai dépassé. Le calcul se fait sur l'ÉCHÉANCE (`est_echu`) et non sur le statut, donc
il reste juste même quand le cron a du retard. Le commentaire du code le disait déjà —
« constaté en usage réel le 24/08 : 409 sur un tap ». J'avais rediagnostiqué un défaut
corrigé deux semaines plus tôt. Test jeté, réécrit sur le vrai défaut.

**LE VRAI DÉFAUT, lui, était dans ce que la page AFFIRME :**

    « Délai dépassé — LE CLIENT EST PRÉVENU et le créneau libéré. »

Le client n'avait rien reçu. Le SMS d'expiration est mis en file par le WORKER, et la page
ne sait pas s'il a tourné : ces quatre RDV n'étaient même pas passés en `expire`. La page
affirmait un acte qui n'avait pas eu lieu, avec l'autorité que donne une interface.

C'est exactement la classe de R79, où `_sans_rdv` promettait un rappel sans vérifier
qu'on avait un numéro. Même remède : ne dire que ce qui est SÛR. « Délai dépassé — le
créneau est libéré. Rappelez le client si vous voulez le récupérer. » L'artisan n'a pas
besoin de savoir si le SMS est parti pour décider de rappeler.

Le test verrouille aussi, au passage, ce que j'avais cru cassé : aucune action sur un RDV
échu, et l'ordre décidable-puis-échu. Pour que la prochaine relecture n'ait pas à refaire
l'enquête.

**Nettoyage** : le worker a expiré les quatre et mis 8 messages en file — 4 pushes à
l'artisan (partis) et 4 SMS clients DIFFÉRÉS, parce qu'il est 4 h du matin et que la plage
de silence tient (21 h – 8 h).

**Instance moindre, non corrigée** : le push à l'artisan dit lui aussi « client prévenu ».
C'est défendable — le SMS est en file au même instant et partira — mais au moment où
Julien lit le push, ce n'est pas encore vrai. Consigné plutôt que corrigé : la file, elle,
garantit l'envoi.

88 tests au vert.

## 02/09 (soir) — La chaîne après l'appel, et une moitié de produit injoignable (R84)

Chantier n°3 : jouer la chaîne que le travail voix avait laissée de côté depuis une
semaine — appel → RDV en attente → push à l'artisan → validation → SMS au client.
Elle fonctionne. Et elle a trouvé deux choses qu'aucun test ne pouvait trouver.

**R84 — l'envoyeur « journal » ne journalisait rien.** Geoffrey ouvre `/connexion`, entre
son numéro, reçoit « code incorrect ». Cause : le code à six chiffres part par
`EnvoyeurJournal`, qui gardait tout en mémoire et n'écrivait NULLE PART. Le code existait,
dans une table, sous forme d'empreinte — et aucun humain ne pouvait le lire.

**Conséquence : en mode journal, personne ne peut se connecter à la boîte de validation.**
C'est le mode par défaut tant qu'aucun fournisseur n'est câblé, donc le mode de tout
développement local. La moitié artisan du produit était injoignable, sans erreur, sans
trace, juste « code incorrect ». Le nom disait pourtant quoi faire : journaliser, c'est
écrire quelque part qu'on peut lire.

Deux détails qui comptent dans le correctif : le texte est imprimé EN ENTIER (un code
tronqué ne sert à rien), et la mention « rien n'est parti » est sur la même ligne — pour
qu'on ne puisse pas relire ce journal comme une confirmation d'envoi trois jours plus
tard. `.value` et non l'énumération, aussi : `Canal.SMS` est un `str, Enum` et son
f-string rend « Canal.SMS » depuis Python 3.11.

**Et un piège de séquence qui m'a coûté un aller-retour.** J'avais donné le code à
Geoffrey AVANT qu'il le demande sur la page — or demander un code invalide le précédent
(« un seul code vivant », et 3 essais maximum avant destruction). Il a tapé l'ancien, l'a
tapé trois fois, et le code a été détruit. L'ordre est donc : il demande, PUIS on lit.
Après R84 il n'y a plus d'aller-retour du tout : le code s'affiche dans sa console
uvicorn, puisque l'API l'expédie immédiatement (filtre `seulement=` — un code qui attend
le cron n'est pas un code).

**La file n'avait jamais été vidée.** Sept messages en attente depuis le 29/08, et le
worker a expiré QUATRE RDV qui traînaient sans validation. Comportement correct — mais ça
veut dire que le cron n'a jamais tourné, et que des clients de test auraient reçu
« créneau non validé » si l'expéditeur avait été câblé. À brancher avant le premier vrai
client.

**Observation non corrigée** : `rdv.creneau` ne porte pas `label_parle` alors que le hold
l'a. Sans conséquence aujourd'hui (le RDV n'est pas prononcé, les SMS et les pages
utilisent l'écrit), mais la reproposition pourrait en avoir besoin. Consigné.

87 tests au vert, éval mock 19/19.

## 02/09 (soir) — Le contenu des contraintes passe au modèle (R83)

Dernier endroit où une liste de mots-clés tenait lieu de compréhension, et le seul qui
portait encore une INVERSION vivante. R71 avait déplacé la DÉCISION de S5 vers le modèle ;
le contenu d'une contrainte était encore lu dans le texte par `_contraintes_dispo`.

Ce que ça coûtait, vérifié vivant juste avant le chantier :

    « ni le jeudi »                  → jours=[3]        PRÉFÉRAIT jeudi
    « pas le matin ni le samedi »    → jours=[5]        PRÉFÉRAIT samedi
    « pas le samedi ni le dimanche » → exclut samedi ✔  PRÉFÉRAIT dimanche

Et « ni » n'était qu'un mot de plus : « avant midi », « en soirée », « le week-end »,
« un jour ouvré » étaient purement ignorés. C'est ce que Geoffrey avait tranché le 01/09 —
on arrête d'allonger la liste.

**Le modèle remplit une STRUCTURE, en NOMS.** `{"exclut_jours": ["jeudi"], "moment":
"matin", "pas_avant": "vendredi"}` — jamais un indice, jamais une date. La conversion
nom → jour de semaine → date reste au code, avec la règle n°7. Demander au modèle de
calculer une date serait lui demander de l'arithmétique, qui n'a jamais été son travail
ici. `engine.py` a perdu `NEGATIONS`, `PLANCHERS`, `_nie`, `JOURS_RELATIFS` et
`_jour_dit` : plus une seule liste de mots-clés de disponibilité.

**`soir` a été AJOUTÉ au vocabulaire alors que les journées s'arrêtent à 18 h**, et c'est
délibéré : le vocabulaire décrit ce que l'appelant peut VOULOIR, le calendrier répond ce
qu'il a. Seuil à 16 h — un seuil à 18 h aurait rendu `soir` toujours vide, donc un
vocabulaire qui promet ce qu'il ne sait pas tenir. Quand il n'y a rien, le repli honnête
de R67 prend la main (« je n'ai plus rien à ce moment-là… ») : « en soirée » cesse d'être
ignoré en silence.

**Deux régressions attrapées par la suite, et la première était grave.**

R11 : « je veux un entretien, mais uniquement le samedi matin » — dit dans la PREMIÈRE
phrase. Le menu d'actions n'existe qu'en S5, donc la contrainte était perdue. Les gens
annoncent leurs disponibilités d'emblée : une contrainte est un FAIT sur l'appel,
extractible à tout moment ; l'ACTION `contrainte` reste propre au tour des créneaux. Les
avoir confondus a coûté R11, qui existe justement parce qu'un appelant réel avait dit
« que le samedi matin » dès le début.

R67 : un jour cité HORS du choix de créneau (« aujourd'hui c'est la catastrophe, j'ai une
fuite ») ne doit pas devenir une contrainte. C'était la raison pour laquelle `_jour_dit`
ne vivait que dans `_s5`, et le harnais l'avait oubliée.

**Le banc a mesuré, et il a corrigé le CONTRAT trois fois.** Premier passage : 11/14 sur
les contraintes. Aucun des trois échecs n'était de la compréhension :

- `"exclut_moment": ["matin"]` — une liste d'un élément au lieu d'une chaîne. Le sens
  était PARFAIT. Le validateur tolère désormais cette forme : on accepte une forme dont
  le sens ne fait aucun doute, jamais un sens deviné.
- `"disponibilites": {"moment": "matin"}` — le modèle a rangé la structure dans le champ
  qui portait le nom du sujet. **Collision de noms que j'avais créée moi-même** : deux
  champs sur la même chose. `disponibilites` est maintenant décrit comme du TEXTE
  verbatim, lu par l'artisan et pas par la machine.
- « Après-demain plutôt » → `pas_avant`. Mon `pas_avant` disait « ce jour-là ou plus
  tard », ce qui ressemble à « après-demain ». Restreint aux bornes explicites.

Après correction : **14/14 sur les contraintes.** Puis deux NOUVEAUX échecs, d'une
ambiguïté que j'avais introduite : « le matin » quand une proposition EST le matin. Mes
deux contrats se contredisaient — le menu disait « ça désigne une proposition », le bloc
contrainte disait « c'est un moment ». Priorité écrite : ce qui désigne une proposition en
cours est un CHOIX, pas une contrainte. **Banc complet : 61/63**, les deux restants étant
les violations connues du modèle sur le numéro, que le contrôleur attrape (R55/R75).

86 tests au vert, éval mock 19/19, p50 1074 ms.

## 02/09 (soir) — Le numéro gratuit Vapi ne prend pas les appels internationaux (R81)

Geoffrey appelle le numéro Vapi fraîchement provisionné : **tonalité occupée immédiate**,
rien n'arrive au serveur. Sa configuration était bonne — elle n'a simplement jamais été
sollicitée.

**Cause, et c'est mon erreur.** Les numéros gratuits Vapi sont « available for US national
use » : appels nationaux américains uniquement. Un appel depuis un mobile français est
rejeté par l'opérateur avant d'atteindre Vapi. J'avais cette phrase sous les yeux dans mes
propres résultats de recherche et je l'ai lue comme « numéro basé aux US » au lieu de
« appels nationaux US seulement ». Fable l'a relevé ; la doc et la tonalité occupée
concordent. Voie qui marche : acheter un numéro chez Twilio (qui accepte l'international
entrant) et l'importer dans Vapi. C'est aussi le compte qui portera le dossier
réglementaire français plus tard — pas un détour, la première pierre.

**Décidé de ne pas attendre pour écrire le code.** `call.customer.number` est DOCUMENTÉ
pour les appels téléphoniques entrants — ce n'est pas un champ supposé. Combiné à la
capture du payload (R80), qui relève tous les chemins candidats au premier appel réel, un
nom de champ différent se corrigerait en une ligne. Le premier appel Twilio devient donc
une CONFIRMATION au lieu d'être un prérequis.

**R81 — proposer le numéro d'où l'on appelle.** L'idée est de Geoffrey : « ça ferait déjà
une épine en moins dans 98 % des cas. » Le chiffre n'est pas exagéré. La dictée d'un numéro
à dix chiffres au téléphone a produit à elle seule R55 (troncature), R58 (dictée par
morceaux), R62 (relance figée), R75 (fabrication) et R78 (ardoise), et coûté deux appels
réels. Un numéro que la plateforme nous donne déjà supprime tout ce chemin.

La conversation passe de cinq tours à trois :

    AGENT  : C'est noté pour Nogent-sur-Marne. À quel nom Julien peut-il noter le RDV ?
    CLIENT : Benoît.
    AGENT  : Je vous rappelle sur le 06 30 30 11 11, celui d'où vous appelez —
             c'est bien le bon ?

**CE QUI NE BOUGE PAS : la règle n°5.** L'identifiant d'appel n'est pas une confirmation,
c'est une PROPOSITION. `tel_confirme` reste faux jusqu'au « oui », et le numéro passe par
la même relecture que s'il avait été dicté. Il reste des cas où ce n'est pas le bon —
quelqu'un qui appelle du bureau pour une fuite chez lui, un fixe d'immeuble, un syndic.
D'où « proposer et demander », jamais « prendre ».

Trois détails qui comptent :

- Le numéro est VALIDÉ comme les autres. Un appelant masqué (« anonymous », chaîne vide),
  un indicatif étranger ou un numéro tronqué ne doit pas être prononcé : on retombe alors
  sur la demande normale, qui marche déjà. La conversion E.164 n'accepte que `+33`, et
  volontairement pas les autres indicatifs.
- La conversion E.164 n'est PAS appliquée à ce que l'appelant dicte. La sévérité de
  `_numero_fr` là-bas est une fonctionnalité dont R55 et R75 dépendent (ils comparent les
  chiffres extraits à ceux prononcés), et personne ne dicte son indicatif pays.
- Le NOM reste demandé — il part dans le SMS et dans le lead. Une mutation qui supprimait
  cette question a survécu à ma première version du test : l'appel « marchait » toujours,
  et l'artisan recevait un rendez-vous sans nom.

**Et la formulation dit la vérité sur l'origine du numéro** : « je répète votre numéro »
est faux d'un numéro jamais prononcé — ça sonne comme si on avait mal écouté, au tour le
plus important de l'appel. Deux phrases, choisies par le contrôleur selon la provenance.

Banque de mutations : 4/8 au premier passage, et les quatre survivantes étaient toutes des
trous de MON test — la question du nom, la formulation, et le lecteur côté plateforme que
les cas contournaient en construisant la conversation directement. Resserré → 7/8.

84 tests au vert, éval mock 19/19.

## 02/09 — Le formuleur peut poser une autre question, et les garde-fous ne le voient pas

Appel réel du matin, rendez-vous PRIS — et R72/R73 confirmés en production : « Le jeudi »
lu comme une contrainte, calendrier resserré sur jeudi, quota intact, puis « L'après-midi »
→ réservé. Mais deux défauts au milieu, dont un d'un genre nouveau.

**R75 — l'extracteur a inventé deux chiffres.** L'appelant dicte « 0 6. 30. 30 11 » (huit
chiffres), l'agent relit « 06 30 30 11 00 » (dix). Le filet a tenu — relecture, « Non », on
redemande (règle n°5) — mais dépendre de l'oreille du client pour écarter une donnée
fabriquée n'est pas un contrôle. `_numero_suspect` attrapait la TRONCATURE depuis R55 ; le
cas symétrique manquait, et c'est le plus grave des deux : une troncature donne un numéro
qui n'aboutit pas, une fabrication peut donner le numéro **de quelqu'un d'autre**.

Règle ajoutée, déterministe : les chiffres du numéro doivent se retrouver, d'affilée, parmi
ceux qui ont été prononcés. Deux mutations ont d'abord survécu parce que je découpais en
suites avant de les reconcaténer — reconcaténer annule le découpage. Simplifié, et un cas
ajouté (dictée coupée par une virgule) pour rendre la différence observable → 4/5.

**MESURE QUI COMPTE PLUS QUE LE CORRECTIF** : sur le banc, Haiku viole sa consigne de façon
DÉTERMINISTE — huit chiffres rendus en dix, douze rendus en dix. J'ai renforcé le prompt
(consigne de COMPTER, trois exemples chiffrés distincts de ceux du banc) : **rien n'a
changé, au chiffre près.** Le prompt a donc été remis dans sa forme courte, pour ne pas
payer des tokens contre une illusion de garantie, et la mesure est inscrite dans le
docstring du contrôle. Ce n'est pas une ceinture en plus des bretelles du prompt : c'est la
ceinture, et il n'y a pas de bretelles.

**R76 — le formuleur a posé une AUTRE question.**

    AGENT  : Je répète votre numéro : 06 30 30 11 00, c'est bien ça ?
    CLIENT : Non.
    AGENT  : D'accord ! Je suis prêt à vous aider. Quel est votre problème
             avec votre chauffage ou votre plomberie ?
    CLIENT : Quoi Mais je te dis tout à l'heure qu'il avait une fuite.

Vérifié : la machine à états était CORRECTE, l'instruction était « Au temps pour moi —
redonnez-moi le bon numéro ? », l'état est resté S4. C'est le formuleur qui a réécrit
l'instruction en la question d'ouverture de S1.

**Et aucun garde-fou ne pouvait l'attraper.** Ils vérifient du contenu INTERDIT — prix,
dates, promesses, salutations, tutoiement, noms propres. « Quel est votre problème avec
votre plomberie ? » est formellement irréprochable. R63 (« le contrôleur énonce, le
formuleur demande ») supposait que le formuleur pose LA question qu'on lui donne.

Frontière redessinée, et c'est un principe : **demander un CHAMP est verbatim, RÉPONDRE à
quelqu'un reste souple.** Neuf questions converties (commune ×2, code postal ×2, numéro ×5).
Leur variation utile était déjà écrite dans le contrôleur (une tournure par tentative,
R57) ; ce qu'un modèle y ajoute est nul, ce qu'il peut y perdre est la question.

R63 avait DÉLIBÉRÉMENT dégelé ces phrases, en pariant que le garde-fou des chiffres
suffirait. Trois de ses sous-cas affirmaient l'inverse de R76 : ils ont été **retournés
plutôt que supprimés**, parce qu'un test qui disparaît ne raconte plus la décision qui l'a
fait disparaître. Et la garantie de R63 est vérifiée là où elle s'applique encore — sur un
tour qui répond.

**Découverte de méthode, et elle explique beaucoup** : `MockLLM.reply` rend l'instruction
INCHANGÉE. Les 80 tests sont donc **aveugles à ce que fait le formuleur** — verbatim ou
non, le texte produit en mock est identique. C'est pourquoi un défaut de cette classe ne
pouvait sortir que d'un appel réel, et pourquoi R76 est un test-ESPION : on ne vérifie pas
le texte, on vérifie que le formuleur n'est pas appelé.

**R77 — « essayer de le joindre, de l'appeler » n'armait pas `veut_humain`.** Appel perdu
du 01/09, 15 h 16. Le chemin d'escalade existe et fonctionne ; c'est le CONTRAT du fait qui
était trop étroit — « demande à parler à un humain/au patron » — exactement la cause de
R71. Élargi (être rappelé par une personne, qu'on essaie de le joindre, qu'on le prévienne),
avec la frontière explicite : « il faudrait que quelqu'un vienne » demande une
INTERVENTION, pas une conversation. **6/6 sur le banc, frontière comprise.**

Le banc couvre désormais les FAITS et non plus seulement les actions, sur deux contextes
(S5 créneaux, S4 identité) : **47/49, p50 1040 ms.** Un pic à 11,6 s sur un cas — au-dessus
de notre timeout client de 10 s, donc dégradation gracieuse en production ; à surveiller.

Et une correction du banc lui-même : `veut_humain: false` était compté comme un échec là
où j'attendais la clé ABSENTE. Les deux disent la même chose. Deuxième fois en deux jours
qu'une attente trop stricte transformait un modèle correct en défaut — un banc qui fait ça
donne du travail faux avec l'autorité d'un chiffre.

**Reste ouvert** : dire quelque chose quand une contrainte ne change rien (« demain n'est
pas un vendredi ») ; la phrase de clarification mal formée (« saisi. demain entre… ») ; la
commune jamais prononcée quand seul le code postal a validé la zone ; et le CONTENU des
contraintes, toujours lu par mots-clés, avec l'inversion connue « pas le matin ni le
samedi ».

## 01/09 (soir) — Quatre appels réels : ce que le menu d'actions règle, et ce qu'il ne règle pas

Geoffrey a passé quatre appels avec le menu d'actions en production. **2 rendez-vous
réservés, 2 perdus — et les deux pertes sont des défauts, pas des refus.**

**Ce qui marche désormais.** « Le plus tôt possible » → « le plus tôt que je peux, c'est
aujourd'hui entre 17 h et 19 h, je vous le réserve ? » → réservé, créneau d'urgence le jour
même (R71 confirmé en vrai). Le rembobinage de R70 tient : quatre transcriptions
successives d'une même phrase n'ont compté que pour un tour. Et les garde-fous ont
beaucoup travaillé — markdown `**` émis par le formuleur, resalutation, questions
multiples, nom propre hors verbatim : tous interceptés et remplacés, l'appelant n'a rien
entendu d'anormal.

**R72 — donner une contrainte, c'est coopérer.** Appel de 15 h 18, perdu :

    CLIENT : En tout cas, pas le vendredi.
    AGENT  : demain entre 8 h et 10 h, ou demain entre 14 h et 16 h ?   (mot pour mot)
    CLIENT : Ni le jeudi.
    AGENT  : Je transmets tout ça à Julien.

L'exclusion du vendredi AVAIT été lue (`jours_exclus: [4]`). Mais « demain » est un
mercredi : la contrainte ne changeait rien, l'agent a resservi la même phrase à
l'identique — puis la deuxième contrainte a épuisé `tours_creneaux` et il a raccroché.

C'est la même faute que R71, à un état près, et **je l'avais sous les yeux** : l'invariant
écrit la veille dit *jamais de repli tant que l'appelant coopère*, et je ne l'avais appliqué
qu'à `pas_clair`. L'invariant n°6 borne la NÉGOCIATION — le nombre de fois où l'on fait
défiler le calendrier devant quelqu'un qui dit non. Une contrainte ne fait pas défiler le
calendrier, elle le RESSERRE. Bornée à trois quand même, puis retour au comptage normal.

Le banc de mutations a trouvé un cas que le test ne couvrait pas : après UN refus, une
contrainte doit encore être servie (« non… bon, disons plutôt jeudi »). Ma première
version testait après DEUX refus — inatteignable, l'appel étant déjà clos par l'invariant
n°6, donc le test échouait sur du code sain. 7/8 après correction.

**R73 — l'extracteur ne savait pas quel jour on est.** Question de Geoffrey, vérifiée : le
contexte contenait `metier`, `nom_entreprise`, `prestations`, `dernier_tour`,
`dernier_agent`, `propositions`, `etat`. Ni date, ni jour, ni heure. Invisible jusque-là
parce que les propositions arrivent en libellés auto-descriptifs et que les jours relatifs
sont résolus par le contrôleur — mais c'est exactement ce qui manquait pour que le modèle
comprenne que « pas le vendredi » ne change rien quand demain est un mercredi.

Règle n°7 respectée et verrouillée par le test : heure de PENDULE via `temps.en_local`.
Vérifié sur le cas qui distingue les deux lectures — 23 h 30 UTC un lundi rend « mardi
1 h », pas « lundi 23 h ».

**R74 — un modèle serviable qui répond avant de donner son JSON.** Trouvé par le banc, sur
un cas ajouté pour R73 : « Demain c'est mercredi ? Alors va pour le matin. » La phrase
contient une question adressée à l'agent, et le modèle y répond parfois avant d'émettre son
JSON. Le nettoyage ne savait retirer que des clôtures ```json ; un préambule en prose
faisait échouer la lecture, l'extraction rendait {}, et le tour partait en `pas_clair` — on
faisait répéter quelqu'un qui venait de répondre juste. La dégradation était sûre, elle
n'était pas gratuite. `json_de` cherche désormais le premier objet ÉQUILIBRÉ (accolades
imbriquées, accolades dans les chaînes, guillemets échappés), et c'est une fonction PURE :
une lecture de JSON n'a aucune raison d'exiger le réseau pour être testée.

**Banc d'extraction : 39/39, p50 1008 ms, p95 1650 ms.**

**Ce qui reste, dans l'ordre où je le prendrais :**

1. **« Essayer de le joindre, de l'appeler » n'a pas déclenché l'escalade humaine**
   (appel de 15 h 16, perdu). Sur une urgence où l'artisan n'a réellement plus de créneau,
   passer la main était la bonne réponse — elle existe dans le moteur, on ne l'a pas
   déclenchée. C'est une ACTION à mettre au menu, pas un mot-clé.
2. **Dire quelque chose quand une contrainte ne change rien** : « demain n'est pas un
   vendredi, je peux donc toujours vous proposer… » plutôt que répéter à l'identique.
   Maintenant possible, puisque le modèle connaît le jour.
3. La phrase de clarification est mal formée : « Pardon, je n'ai pas bien saisi. demain
   entre 8 heures et 10 heures, est-ce que cela vous va ? » — minuscule après un point,
   et ça s'entend.
4. La commune n'est toujours jamais prononcée quand seul le code postal a validé la zone.
5. Le CONTENU des contraintes reste lu par mots-clés (`_contraintes_dispo`), avec une
   inversion connue et non corrigée : « pas le matin ni le samedi » exclut le matin mais
   PRÉFÈRE le samedi, parce que « ni » n'est pas dans la liste des négations. Ne pas
   corriger par un treizième mot-clé — c'est le prochain morceau du déplacement.

## 01/09 (suite) — Haiku ou Sonnet pour l'extracteur : la mesure tranche, et pas comme prévu

Geoffrey, clé renouvelée : « conseillerais-tu de passer de Haiku à Sonnet pour réduire le
nombre d'erreurs malgré une latence légèrement supérieure ? » Avis de Fable : oui pour
l'extracteur, non pour le formuleur, et mesurez avant de figer.

Le raisonnement de Fable sur le PANACHAGE est juste et a été implémenté :
`RELAIS_MODEL_EXTRACTEUR` et `RELAIS_MODEL_FORMULEUR`, défaut commun `RELAIS_MODEL`. Un
modèle passé en argument gagne sur l'environnement — sinon `run_extract_eval.py` croirait
mesurer un modèle et en mesurerait un autre.

**La mesure, 36 cas identiques, dont 9 tirés d'appels réels :**

    claude-haiku-4-5     36/36   p50 1053 ms   p95 2076 ms   max 2113 ms
    claude-sonnet-5      36/36   p50 2618 ms   p95 6962 ms   max 8289 ms

**Même justesse, 1,5 à 5 secondes de plus par tour. L'extracteur reste Haiku.** Un p95 de
7 s au téléphone, avec un timeout client à 10 s, est un risque sans contrepartie : ce n'est
pas « une latence légèrement supérieure », c'est un appelant sur vingt qui attend sept
secondes une réponse à « le plus vite possible ».

**Et ce chiffre répond à la question de la veille.** « Haiku est trop bête » : sur les
tournures exactes qui ont cassé le produit — « le plus vite possible » sous trois formes,
les négations de R68, « agençum » et « Nos gens sur Marne » du 01/09 — Haiku fait 36/36.
**Le défaut était à 100 % dans le contrat, pas dans le modèle.** Ce qui manquait n'était ni
de la capacité ni des mots-clés : c'était de lui demander de comprendre, et de lui laisser
dire « je ne sais pas ».

**Le harnais s'est corrigé au passage, et ce point vaut plus que le verdict.** Au premier
passage, les deux seuls « échecs » (Haiku 35/36, Sonnet 34/36) étaient des cas où MON
attente était discutable. « Peu importe, le premier libre » lu comme `plus_tot` déclenche
« le plus tôt que je peux, c'est demain 8 h – 10 h, je vous le réserve ? » : exactement la
bonne réplique. « Avant ma pause déjeuner » lu comme le choix du créneau du matin est juste
aussi — la première proposition EST avant midi. Un banc qui compte ça comme une faute
apprend à « réparer » des modèles qui ont raison, et c'est pire qu'un banc absent : il donne
du travail faux avec l'autorité d'un chiffre. Les attentes acceptent donc désormais un
TUPLE là où plusieurs lectures mènent à un comportement correct — et une seule ailleurs.

**Limite à garder en tête** : les deux modèles sont au PLAFOND de ce banc. Un banc au
plafond ne peut pas justifier un changement, et il ne prouve pas non plus que Sonnet
n'aiderait jamais. Il dit une chose, exactement : *aujourd'hui, sur ce que nous savons
tester, Sonnet ne rachète pas sa latence.* Chaque tournure ratée en appel réel devient un
cas de plus, et la décision se rejoue en une variable d'environnement.

Non fait, volontairement : brider la réflexion de Sonnet (`effort` bas). Fable cite un nom
de paramètre que je n'ai pas vérifié, et Sonnet est écarté sur la latence de toute façon —
le câbler sur la foi d'un nom aurait été le genre de pari que ce projet évite. À reprendre
depuis la documentation le jour où Sonnet redeviendra candidat.

## 01/09 — Le curseur bouge : le LLM comprend, le code valide (menu d'actions)

Geoffrey, après R71 : « le contrôleur ne pourra jamais tout couvrir sur un produit fini.
J'aimerais une IA capable d'interpréter avec un minimum de jugeote ce qu'elle entend. Demain
des gens diront le matin, avant la pause déjeuner, avant midi — on ne pourra pas tout mettre
dans le contrôleur, et Claude Code a l'air obsédé par cette idée. » Avis de Fable demandé en
parallèle, et convergent.

**Il a raison, et j'avais tort trois fois de suite.** R68, R70, R71 : chaque échec
d'interprétation corrigé par une liste de mots-clés de plus dans `engine.py`. Le pire est
que j'avais moi-même proposé le vocabulaire fermé le 27/08, puis patché au lieu de le sortir
quand R71 est arrivé. Douzième mot-clé plutôt que le refactor.

**Le fait qui tranche, vérifié avant d'écrire une ligne** : l'extracteur RECEVAIT déjà les
propositions en cours et la dernière réplique de l'agent (`Conversation._ctx`). Il avait tout
pour comprendre. Ce qui lui manquait était son CONTRAT :

    creneau_choisi: 1 ou 2 si l'appelant choisit une des propositions
    veut_plus_tot:  true si l'appelant demande un créneau PLUS TÔT que les propositions
    Si la phrase désigne une des propositions (par son heure, son jour ou son rang)…

« Le plus vite possible » ne désigne ni heure, ni jour, ni rang, et ne demande pas *plus tôt
que* les propositions. **Le modèle s'est comporté correctement au regard de ce qu'on lui
demandait.** Aucune consigne d'interpréter un sens, aucune case pour « je ne suis pas sûr ».
Le défaut était dans le contrat — ni dans le modèle, ni dans un manque de mots-clés.

**Ce qui a été fait.** `actions.py` : chaque état expose un menu d'ACTIONS fermé. Pour S5 —
`choisir(rang)`, `plus_tot`, `contrainte`, `refuser`, `pas_clair`. L'extracteur reçoit le
menu et la consigne d'interpréter *comme le ferait une secrétaire expérimentée, pas comme un
formulaire*. Le contrôleur valide (action au menu ? rang réel ?) puis exécute. **`engine.py`
ne fait plus une seule correspondance de texte sur un créneau** : `AU_PLUS_VITE` et
`_demande_au_plus_tot` sont supprimés, les mots-clés sont partis dans `MockLLM`.

Le menu ne contient QUE ce qui se choisit. `question_prix` et `veut_humain` restent des
FAITS, lus par le moteur dans tous les états : les inscrire aussi au menu aurait donné deux
définitions de la même chose — le piège exact qui a produit R70.

`pas_clair` est la pièce qui rend le reste acceptable. Le 01/09, la transcription a rendu
« agençum » et « Nos gens sur Marne » : agir sur ce bruit coûte un rendez-vous faux. Le
modèle a le droit de dire qu'il ne sait pas, et **toute** réponse invalide, inconnue ou
malformée dégrade vers `pas_clair` — jamais vers l'abandon. D'où le nouvel invariant, écrit
dans CLAUDE.md : *jamais de repli « on vous rappelle » tant que l'appelant coopère.*
`pas_clair` fait répéter trois fois, puis REPREND LE FIL en reproposant. Basculer sur
« Julien vous rappellera » serait renvoyer quelqu'un qui est peut-être simplement mal
transcrit.

**La règle n°1 n'est pas assouplie, elle est précisée** : le LLM ne décide rien de ce qui
ENGAGE — prix, dates, promesses, transitions. Il dit ce qu'il a COMPRIS, dans un vocabulaire
que nous possédons. Les garde-fous ne bougent pas d'un millimètre.

**`run_extract_eval.py`** — la contrepartie, sans laquelle le déplacement serait un recul :
36 cas (phrase + contexte → action attendue), un appel LLM chacun. C'est là qu'on encode les
mille formulations, plus jamais dans le code. Neuf cas viennent d'appels réels, dont les
six tournures de bouillie STT.

**Ce qui reste à mesurer, et pourquoi ça n'a pas été fait aujourd'hui** : le premier passage
réel a rendu 401 sur les 36 appels — **clé API invalide**. Le run n'a donc rien mesuré. Et
il l'a d'abord annoncé comme « 6/36 compris », parce que trente 401 dégradent en
`pas_clair` : je venais de fabriquer, dans l'outil censé débusquer les pannes silencieuses,
exactement une panne silencieuse. Corrigé — un appel qui échoue sort en 2, comme
`run_depot_pg.py` quand il n'a rien testé. « Ça n'a pas marché » et « ça a marché et c'est
mauvais » ne doivent pas se ressembler.

**Étape suivante, dans l'ordre** :

1. clé API à renouveler, puis `python run_extract_eval.py` — c'est LUI qui répondra pour de
   bon à « Haiku suffit-il ? », en mesurant, sur les tournures réelles ;
2. les autres états, un par un (S2 commune, S4 identité), chacun avec ses cas d'éval — un
   basculement en bloc ne se vérifierait pas ;
3. le CONTENU des contraintes reste lu en clair par `_contraintes_dispo` (la machinerie
   R68). L'action dit qu'il y a une contrainte ; ce qu'elle contient est encore du
   mots-clés. C'est la suite du même déplacement, et c'est la plus grosse.

75 tests au vert après le refactor, éval mock 19/19, plomberie d'extraction OK sur 36 cas.

## 01/09 — Demander plus vite faisait reculer le rendez-vous (R71)

Appel réel. R70 tient : la première phrase de l'appelant — problème, commune, numéro —
n'a bien compté que pour un tour. Mais la suite :

    AGENT  : Je peux vous proposer demain entre 8 h et 10 h, ou demain 14 h – 16 h.
    CLIENT : Le plus vite possible.
    AGENT  : Je peux vous proposer JEUDI 3 SEPTEMBRE entre 8 h et 10 h, ou …
    CLIENT : Le plus vite possible.
    AGENT  : Je transmets tout ça à Julien. Il vous rappelle sous 2 heures.

Demander plus tôt l'a fait **reculer d'un jour**, puis raccrocher. Il l'avait déjà dit
dans sa première phrase : « j'ai besoin de quelqu'un le plus vite possible ». Trois fois
en un appel, et jamais entendu.

Le mécanisme du « rien de plus tôt » existait depuis R09 — mais il est branché sur
`veut_plus_tot`, un champ de l'EXTRACTEUR, que le modèle n'a pas armé pour cette tournure.
La phrase est donc tombée dans la reproposition : `tours_creneaux += 1`, `saut = 2`,
créneaux suivants ; au deuxième passage, quota épuisé, `_sans_rdv()`.

**Troisième défaut d'affilée à mauvaise polarité, et celui-ci tombe sur le tour qui décide
du rendez-vous.** R68 : une négation lue comme une préférence. R70 : plus l'appelant parle
clairement, plus vite on le raccroche. R71 : plus il insiste pour être servi vite, plus on
l'éloigne. Le point commun n'est pas la malchance — c'est que ces trois lectures étaient
faites par des listes de mots-clés dans le contrôleur, ou déléguées au modèle sans
vérification. Dans les deux cas, l'échec est silencieux : rien ne casse, l'agent répond
avec aplomb, et seul un appel réel le révèle.

Corrigé en mettant la famille « au plus vite » DANS LE CONTRÔLEUR — `AU_PLUS_VITE`,
douze tournures. Raison de fond, la même que `nombres.py` et `communes.py` : ce qui se
décide sans jugement ne se demande pas à un modèle. Le confier au LLM, c'est accepter
qu'il en arme la moitié, ce qui vient de se produire. `veut_plus_tot` reste utile en
SECOND signal, pour ce qu'aucune liste ne prévoit — c'est là que le modèle sert.

Deux décisions de comportement, chacune avec son précédent dans le fichier :

- **La demande ne consomme pas le quota.** Précédent : « une QUESTION (prix…) n'est pas un
  REFUS ». Ici non plus — l'appelant ne rejette rien, il demande le créneau le plus proche,
  celui qu'on vient de proposer. L'invariant n°6 borne la NÉGOCIATION, et redire « au plus
  vite » ne fait pas avancer le calendrier d'un cran. Borne propre quand même : au-delà de
  trois, on retombe dans le chemin normal, parce que trois fois la même demande sans que
  rien ne bouge veut dire qu'on ne se comprend pas.
- **La réplique diffère de celle de R09.** « Rien de plus tôt ? » est une question et
  s'entend répondre qu'il n'y a rien avant. « Le plus vite possible » est une demande :
  « Le plus tôt que je peux, c'est demain entre 8 h et 10 h. Voulez-vous que je vous le
  réserve ? » S'excuser d'un refus que l'appelant n'a pas subi, c'est répondre à une
  question qu'il n'a pas posée. Et la relance VARIE au second passage (acquis de R57).

Banque de mutations : 5/8 au premier passage, test vert. Les deux survivantes disaient
chacune un défaut de mon test, pas du code :

- le quota. La branche répond AVANT le contrôle de quota, donc l'incrémenter ne se voit
  pas dans la branche — seulement au tour de négociation SUIVANT. Il fallait vérifier
  qu'après deux insistances, un vrai refus est encore servi.
- ce qui est PRONONCÉ. Les deux créneaux proposés tombaient le même jour : comparer des
  dates ne pouvait pas voir « on annonce le dernier au lieu du premier ». Le seul endroit
  où cela se mesure est le texte que l'appelant entend.

Test resserré → **7/8**, le huitième étant un témoin qui doit survivre.

**Constaté au passage, et NON corrigé** : la commune n'a jamais été prononcée. Le STT a
rendu « Nos gens sur Marne » puis « Naugeon-sur-Marne » ; c'est le code postal 94130 qui a
validé la zone, et l'agent est passé directement à la confirmation du numéro. L'appelant
n'a donc jamais entendu où l'on croyait intervenir. Le lead, lui, n'a rien perdu — il
porte `code_postal` (vérifié : c'est `lead["slots"]`, pas la racine). Et on ne peut PAS
déduire la commune du code postal : 94130 en désigne deux entrées, mais 91150 en couvre
dix-huit. La question est donc de produit — acquitter le code postal à haute voix, ou
demander le nom de la ville — pas de correction évidente. À trancher avec Geoffrey.

## 27/08 — L'appelant le plus clair était celui qu'on raccrochait (R70)

Premier appel réel avec la sonde des disponibilités allumée. Geoffrey a dit UNE phrase :
« Bonjour, j'ai une fuite dans la salle de bain. Je suis à Nogent-sur-Marne, et mon numéro
est le 0 6 0 6 30 11. » L'agent a répondu : « Je transmets tout ça à Julien — il vous
rappelle sous 2 heures. Bonne journée ! » Fin de l'appel, sans rendez-vous.

**La sonde a donné le diagnostic en cinq lignes, le jour même de sa mise en service :**

    t1  S2_LOCALISER   « Bonjour, j'ai une fuite dans la salle de bain. »
    t2  S4_IDENTITE    « … Je suis à Nogent-sur-Marne, et mon numéro est le 0 6 »
    t3  S4_IDENTITE    « … le 0 6 0 6 »
    t4  S4_IDENTITE    « … le 0 6 0 6 30 »
    t5  S11_CLOTURE    « … le 0 6 0 6 30 11. »

Une phrase, cinq tours. La plateforme réémet la transcription du tour en cours à mesure
qu'elle se stabilise. R59 avait établi qu'un texte qui s'allonge n'est pas un rejeu — il
portait la commune, et la jeter avait coûté un client en zone le 26/08. Mais le remède
traitait la version affinée comme un tour **nouveau** : `convo.process()` avance la
machine à états et incrémente les compteurs. Chaque affinage portait des chiffres
(« 0 6 », « 0 6 0 6 », « 0 6 0 6 30 »), `_s4` y a vu trois numéros incomplets successifs,
et à trois il appelle `_sans_rdv()`.

**Le défaut avait donc exactement la mauvaise polarité : plus l'appelant parlait
clairement, plus la transcription se précisait par petits pas, et plus vite il épuisait
son quota. Le seul appelant qui a tout dit du premier coup est celui qu'on a raccroché.**

Corrigé par un REMBOBINAGE : quand la transcription du tour en cours se précise, on repart
de l'état d'AVANT ce tour et on le rejoue avec la meilleure version du texte. L'instantané
voyage dans le même blob que l'état courant, sous la clé `__avant` — le dépôt stocke un
JSON opaque, `Conversation.from_dict` ignore les clés inconnues, et les tests qui lisent
`etat_conversation["transcript"]` continuent de marcher. Pas de migration.

`est_un_affinage` est désormais la seule définition, et `est_un_rejeu` s'en déduit
(`not est_un_affinage`). Les deux notions étaient écrites deux fois, chacune avec sa
version de « plus long » ; les faire dériver aurait suffi à rejouer R59 ou R70.

Rejeu de l'appel réel après correctif : **1 tour au lieu de 5**, pas de raccroché, commune
de l'affinage toujours acquise.

**Ce que la banque de mutations a rapporté, et qui vaut d'être noté** : 5/9 au premier
passage, test vert. Trois survivantes, trois enseignements différents.

- Une ligne de code MORT : le recalcul de `traites` après rembobinage ne changeait jamais
  rien, le repli `or textes[-1:]` donnant déjà le même résultat. Supprimée, et chaque
  branche dit maintenant explicitement ce qu'elle traite.
- Une fixture qui ne rendait pas possible ce qu'elle vérifie : mon tour « neuf » de test
  était plus COURT que le dernier affinage. Or c'est la longueur qui distingue les deux
  cas — ce tour-là ne pouvait donc rien révéler, et deux mutations passaient au travers.
  Troisième fois cette semaine que ce piège se referme.
- Une borne manquante : sans retrait de `__avant`, l'instantané s'emboîte en lui-même et
  le blob double à chaque tour. Invisible sur un appel de test, fatal sur un appel de
  vingt tours.

Test resserré → **7/8**, le huitième étant un témoin qui doit survivre.

**Reste côté plateforme, et ce n'est pas nous** : cinq requêtes pour une phrase, c'est un
découpage de tour (endpointing) qui se déclenche en plein milieu. R70 rend le serveur
insensible à ce comportement, mais la cause est dans le réglage Vapi
(`startSpeakingPlan` / smart endpointing). À regarder avec le `stopSpeakingPlan` déjà en
attente.

## 27/08 — Mesurer avant d'écrire le vocabulaire (R69, sonde des tournures de temps)

Geoffrey, après R68 : « je commence à me dire que Haiku est trop bête, le problème des
négations ne devrait même pas être possible. L'IA qui sert d'intelligence est tout sauf
intelligente. »

**Vérification faite : Haiku n'a jamais été consulté sur les négations.** Le prompt
d'extraction (`llm.py:30`) ne lui demande qu'une chose — `disponibilites: contraintes de
dispo si exprimées`, du texte libre, recopié. Il a rendu « pas le samedi » correctement.
Toute l'interprétation était dans `engine.py:798`, en Python pur, un `in` sur une liste de
mots. **L'inversion était de nous.** Le seul endroit du produit qui devait être intelligent
est celui où on n'a demandé son avis à personne — et on n'a donc à ce jour aucune mesure
disant que Haiku est trop faible pour ce travail. (Ce qui a été mesuré, le 27/08, c'est le
FORMULEUR : sur les tours en cause, zéro appel au modèle, donc Sonnet aurait émis des
octets identiques.)

**Décidé : on n'écrit pas encore le vocabulaire fermé, on va d'abord mesurer.** Deux
raisons. La décisive : le spike voix a pour métier de mesurer la chaîne vocale (latence,
barge-in, fin de tour, transcription) ; ajouter un champ à l'extraction maintenant
déplacerait la latence et le taux d'erreur au moment précis où on essaie de les lire, et
on ne saurait plus attribuer ce qui échoue. L'autre : la liste des valeurs doit sortir
d'appels RÉELS. Les seize défauts R42→R68 en viennent tous ; les tournures inventées, elles,
se sont trompées de cible plusieurs fois — encore une fois en écrivant R69, où « dans la
journée » ne mesurait que la cécité du MockLLM.

Le risque d'attendre est faible : R68 a supprimé le cas nuisible. Ce qui reste est du
silence — l'agent propose son défaut. C'est sourd, ça se rattrape au tour suivant, ça ne
donne à personne l'impression qu'on se moque de lui.

**Écrit à la place : `sonde_dispo.py` (R69)**, éteinte par défaut (`RELAIS_SONDE_DISPO`),
branchée sur les DEUX transports comme `_cloturer_appel`. Une ligne JSON par tour, avec
trois champs dont l'écart est tout l'intérêt :

    dit     ce que l'appelant a dit (transcription)
    brut    ce que l'EXTRACTEUR en a retenu   → absent = le LLM a laissé tomber
    lecture ce que le CONTRÔLEUR en a tiré    → vide  = notre code est sourd

Les deux se corrigent à des endroits différents, et rien d'autre ne permet de les
distinguer — c'est exactement la question « le modèle est-il trop bête, ou est-ce nous ? »,
rendue mesurable au lieu d'être discutée.

**Elle n'applique aucun filtre** : chaque tour du client est enregistré. Filtrer sur des
mots de temps connus reproduirait exactement la cécité qu'on mesure — une tournure absente
de la liste ne serait pas enregistrée, et on conclurait que personne ne la dit.

La banque de mutations a de nouveau rapporté ce que le test vert cachait : 8/12 au premier
passage. Deux survivantes disaient la même chose — mon test d'extinction vérifiait
« aucun fichier dans ce dossier », ce qui laisse passer une sonde qui écrit dans le
répertoire courant ou qui lève une exception aussitôt avalée. Dans les deux cas, du code
tournait sur le chemin d'un appel réel pendant qu'un test vert affirmait le contraire.
**« Éteinte » ne veut pas dire « n'écrit pas ici » : cela veut dire que rien n'est appelé.**
Vérifié par un espion → 11/12, le douzième étant un témoin qui doit survivre.

Le troisième point verrouillé par R69 est celui qu'on croit avoir sans l'avoir écrit : une
sonde en panne ne raccroche pas au nez d'un client. L'appel continue, la panne est
consignée. C'est le seul arbitrage acceptable pour un outil branché sur un appel en cours,
et il vaut au pire moment — celui où l'on a justement allumé le diagnostic parce que
quelque chose cloche.

**Prochaine étape sur ce fil** : allumer `RELAIS_SONDE_DISPO=1` avant la prochaine série
d'appels réels, puis écrire le vocabulaire fermé sur ce que le fichier montre.

## 27/08 — Ce que l'agent fait des tournures qu'on n'a pas prévues (R68)

Geoffrey : « essaye aussi de voir au-delà de "aujourd'hui" comment ça réagit avec
"maintenant", "aussi vite que possible", "dans la journée", "dans la semaine"… est-ce que
l'IA sera capable de comprendre quelque chose qu'on n'a pas forcément prévu en dur d'elle
même et agir en conséquence ? »

J'ai sondé 21 tournures contre `_contraintes_dispo`. Le résultat se sépare en deux tas,
et ils n'appellent pas la même réponse.

**Treize sont simplement IGNORÉES** — « maintenant », « tout de suite », « au plus vite »,
« dès que possible », « dans la journée », « dans la semaine », « cette semaine », « en fin
de semaine », « début de semaine prochaine », « la semaine prochaine », « avant midi »,
« après 18 heures », « en soirée ». L'agent propose alors ses créneaux par défaut. Ce n'est
pas faux, c'est sourd : l'appelant a dit quelque chose, l'agent n'en a rien fait. Sur
« maintenant » et « au plus vite » le défaut tombe souvent juste (le premier créneau EST le
plus proche) ; sur « la semaine prochaine » ou « en soirée » il tombe à côté.

**Trois sont INVERSÉES**, et c'est bien pire :

    « pas le samedi »    → proposait samedi 29 août
    « pas avant jeudi »  → proposait jeudi 3 septembre (le jeudi SUIVANT)
    « sauf le matin »    → contraignait AU matin

`_contraintes_dispo` cherchait des noms de jours dans le texte sans regarder ce qui les
précède. Une négation devenait donc une préférence **pour ce qu'on refuse**. Un silence se
rattrape au tour suivant ; une inversion donne à l'appelant l'impression que l'agent se
moque de lui, et le fait avec aplomb. Corrigé d'abord, sous **R68**.

Trois formes qu'il fallait distinguer, et qu'un seul champ ne pouvait pas porter :
**exclusion** (« pas le samedi »), **plancher** (« pas avant jeudi » : ce jour-là ou plus
tard, ni exclusion ni préférence) et **préférence** (ce qu'on savait déjà lire).
`_contraintes_dispo` rend désormais une STRUCTURE plutôt qu'un tuple — il s'était allongé à
chaque forme nouvelle (R61, R67) et ne disait plus ce qu'il portait.

La banque de mutations a rapporté quelque chose que le test vert cachait : 6/12 au premier
passage. Cinq mutations du calendrier survivaient parce que le test se contentait de
vérifier l'absence de samedi. « Pas avant jeudi prochain » contrôlé par `weekday() >= 3`
passe aussi bien avec un plancher inerte (on est jeudi) qu'avec un plancher qui saute une
semaine. Un plancher se vérifie sur des DATES. Test resserré → **11/12**, le douzième étant
un témoin sans effet qui DOIT survivre.

**La question de fond reste ouverte, et elle est architecturale.** Allonger la liste de
mots-clés à chaque tournure nouvelle ne converge pas : le français en a trop, et chaque
ajout est une occasion d'inverser un sens. La seule réponse qui tienne à l'échelle est
celle qu'on applique déjà à `prestation` : faire **CLASSER le texte libre par le modèle
vers un vocabulaire FERMÉ que le contrôleur possède** (`des_que_possible`, `aujourdhui`,
`cette_semaine`, `semaine_prochaine`, `matin`, `soir`, `exclut:<jour>`, `pas_avant:<jour>`).
Le LLM ne décide toujours rien — il range dans des cases que le contrôleur a écrites, et
le contrôleur seul choisit le créneau. C'est la règle n°1 respectée, et c'est la vraie
réponse à « est-ce qu'elle comprendra ce qu'on n'a pas prévu ». Décision à prendre avec
Geoffrey avant de l'écrire.

---

## Session du 25/08/2026 (fin) — sonde de l'étape 0 : demander à la plateforme plutôt que parier

**Fait.** La sonde du chantier voix (`proto/relais_proto/sonde_voix.py`, route
`POST /voix/sonde` et `/voix/sonde/chat/completions`), couverte par **R40**, mutations
**13/13**. Suite à **44 PASS**. Écrite pendant qu'un septième passage de l'éval Haiku
tournait — les deux ne se touchent pas : l'éval instancie `Conversation` directement et ne
passe jamais par `api.py`.

**Pourquoi une sonde et pas l'adaptateur.** Une seule question commande la forme de
l'adaptateur : *la charge utile de Vapi porte-t-elle un identifiant d'appel ?* L'API est
bâtie sur un principe — *un tour = une requête, sans session en mémoire*, l'état relu du
dépôt à chaque tour — qui suppose une CLÉ stable. Si la plateforme en fournit une,
l'adaptateur est une traduction de formats. Sinon il faut fabriquer la clé, et c'est un
autre objet. Les deux sont trop différents pour être écrits sur une hypothèse, et la
documentation d'un tiers n'est pas une source suffisante pour engager une architecture.

**Ce que la sonde rapporte**, au-delà de la charge utile brute : les `identifiants_candidats`
(tout scalaire dont la clé ressemble à un identifiant, extrait par chemin, listes comprises)
— pour trancher d'un coup d'œil au lieu de relire des kilo-octets ; et `stream_demande`,
parce que la décision d'arbitrage n°4 dit qu'on ne diffusera pas une sortie gardée : savoir
si la plateforme le demande quand même, et si elle accepte une réponse d'un seul bloc, fait
partie de ce qu'on vient mesurer.

Elle répond une phrase FIXE, ce qui donne gratuitement un premier aller-retour audible de
bout en bout — réseau, transcription, notre serveur, synthèse vocale — donc une mesure de
latence **avant** tout adaptateur. La phrase porte l'annonce IA (règle n°5) : la sonde
décroche un vrai téléphone, et la mesure doit porter sur quelque chose de représentatif.

**Éteinte par défaut, et pas seulement « protégée ».** Sans `RELAIS_SONDE_VOIX`, la route
n'est pas déclarée du tout. Un 401 laisserait une surface ; un 404 dit qu'il n'y a rien à
atteindre. Le serveur l'annonce à chaque démarrage quand elle est allumée — même logique que
le réglage du cookie, mais dans l'autre sens : ici, c'est l'oubli d'ÉTEINDRE qu'on veut voir.

**Deux chemins pour une seule fonction**, `/voix/sonde` et `/voix/sonde/chat/completions` :
selon la façon dont l'URL est renseignée côté plateforme, celle-ci appelle la racine telle
quelle ou lui ajoute le suffixe de la convention OpenAI. Une sonde qui rendrait 404 parce
qu'on a mal deviné le suffixe ne mesurerait rien — et on ne l'apprendrait qu'après avoir
monté le tunnel et passé l'appel.

**Le journal n'écrit jamais une valeur d'en-tête, seulement leurs NOMS.** Le secret partagé
en est une. Les noms suffisent à diagnostiquer une plateforme mal configurée, et c'est
justement pour ça que l'échec d'authentification est journalisé lui aussi : sans cela, un
premier appel qui 401 n'apprendrait rien. Le fichier contient une conversation réelle — il
est dans `.gitignore`.

**Deux défauts de mes propres tests, trouvés par mutation.**

1. Ma vérification de fuite cherchait le mot « faux » — qui figure dans le message de refus
   écrit par la sonde elle-même. Le test échouait sur son propre texte. Sentinelles
   improbables depuis.
2. Plus grave : cette vérification ne lisait que le journal du **refus**. Or ce sont les
   requêtes **acceptées** qui portent le VRAI secret. Une mutation faisant écrire les
   en-têtes en clair sur le chemin nominal a survécu. Le contrôle porte désormais sur tout
   le journal, secret réel compris. Une n-ième illustration de la règle : un test qu'on n'a
   pas essayé de tuer ne prouve rien.

**Piège de l'outillage, à ne pas redécouvrir** : l'outil Bash mange les antislashs dans un
heredoc, même délimiteur entre quotes. Un `\\n` destiné à rester littéral est devenu un vrai
saut de ligne au milieu d'une f-string, et le fichier ne compilait plus. Écrire les scripts
de correctif avec l'outil d'écriture de fichier, jamais par heredoc.

**Décidé.** Rien de nouveau : la sonde applique l'arbitrage du 25/08, elle ne le modifie pas.
Elle n'est pas du produit et n'a pas vocation à le devenir.

**Prochaine étape.** Jouer l'étape 0 (mode d'emploi dans le bloc ÉTAT en tête), lire
`identifiants_candidats`, **puis** écrire l'adaptateur.

### Premier appel réel, le soir même : la sonde a rendu 401, et c'est sa réussite

Le 401 n'était pas une panne, c'était la mesure. Vapi **n'envoie aucun en-tête
personnalisé** vers un custom LLM : le contenu de son champ « API Key » part en
`Authorization: Bearer`. Le journal des NOMS d'en-têtes sur le chemin du refus — décidé
« au cas où » quelques heures plus tôt — est précisément ce qui l'a dit. Sans lui, un 401
muet n'aurait rien appris et il aurait fallu remonter le tunnel pour deviner.

Deux autres faits acquis au passage : la plomberie fonctionne de bout en bout, et Vapi
appelle bien `POST <url>/chat/completions`, pas l'URL nue — avoir déclaré les deux chemins
a évité un aller-retour.

**Correctif : la sonde accepte le secret webhook par l'une OU l'autre voie.** Le préfixe
`Bearer ` est retiré s'il est là et toléré absent, plusieurs plateformes envoyant la valeur
nue. La voie utilisée est **journalisée** (`voie_auth`) : si Vapi change de canal, on doit
le lire dans le fichier, pas le redécouvrir par un 401.

**Ce que l'élargissement ne fait PAS**, et qui est verrouillé par mutation : ouvrir la
porte de l'artisan. `Bearer` est le format de l'AUTRE porte (`artisan_authentifie`), et la
règle du projet est que les deux ne se substituent jamais l'une à l'autre. Un jeton
d'artisan présenté à la sonde est refusé — la mutation qui remplace la vérification du
secret par `registre.par_token` est tuée, avec le bon message. Sans ce contrôle, la sonde
serait exactement le trou par lequel les deux portes communiquent.

Et l'élargissement vaut pour la **sonde seule** : `webhook_authentifie`, la porte de
production, n'y touche pas. Une commodité de diagnostic n'a pas à devenir une règle
d'authentification.

R40 étendu, mutations **7/7** en plus des 13/13. Suite : 44 PASS.

### Deuxième appel réel : 200, et un silence

L'authentification passe, la sonde répond, Vapi renvoie 200 — et **rien n'est prononcé**.
C'est le meilleur argument de toute la session pour avoir fait une sonde plutôt qu'un
adaptateur : côté serveur, tout était vert. Aucun test d'intégration, aucun contrat, aucune
relecture n'aurait signalé quoi que ce soit. Il fallait un vrai appel et une vraie oreille.

Vapi envoie `"stream": true` et n'accepte pas une réponse d'un seul bloc.

**La décision d'arbitrage n°4 n'est pas entamée — elle est précisée.** « Pas de streaming »
voulait dire : aucune sortie prononcée avant d'avoir été vérifiée entière. Cela ne dit rien
du TRANSPORT. La sonde émet donc en SSE, mais le texte part **entier, en un seul morceau de
contenu** :

> le flux est un mode de transport, jamais un mode de génération.

La raison n'est pas esthétique. Tout ce qui sort passe par `guards.check_output` (règle
n°2), et des garde-fous ne peuvent rien contre un fragment de phrase : un prix hors liste
blanche, un « c'est confirmé » prématuré ou un diagnostic improvisé ne se reconnaissent que
sur la phrase complète. Émettre au fil des jetons, ce serait prononcer d'abord et vérifier
ensuite.

**Ce n'est pas confié au commentaire** : R40 compte les morceaux de contenu et exige qu'il
n'y en ait qu'un. La mutation qui diffuse au fil des mots est tuée avec le bon message
(« 23 morceaux de contenu au lieu d'un seul »). Le jour où quelqu'un voudra streamer les
jetons, le test l'arrêtera.

Coût assumé, écrit dans le code : le premier son sort quand la phrase entière est prête.
C'est ce que les **phrases-tampons pré-approuvées** doivent couvrir — pas le streaming.

**Récolte complète de l'étape 0** : tableau dans le bloc ÉTAT en tête. Le fait qui débloque
tout est `call.id`, un UUID stable à la racine de l'objet `call` : la clé existe, donc
l'adaptateur est une traduction de formats et non un montage à fabriquer une clé.

R40 étendu (test écrit et vu échouer avant), mutations **8/8** en plus des 13/13 et 7/7.
Suite : 44 PASS.

**Un défaut de mes propres données de test** : la charge utile de base portait déjà
`stream: true`, si bien que les six contrôles d'authentification recevaient du SSE et que
`r.json()` tombait. Deux charges distinctes depuis — celle en flux est explicite.

**Contre-épreuve faite le soir même : la sonde PARLE.** Appel complet de plusieurs tours,
phrase prononcée en français à chaque tour, transcript propre côté Vapi. Le silence
précédent est donc prouvé dans les deux sens — c'était bien le transport, rien d'autre.

Trois mesures d'oreille, consignées comme données d'arbitrage :

1. **Latence** : le délai de la sonde (plancher réseau + STT + TTS + tunnel, zéro calcul)
   est confortable. C'est le **plancher, pas le verdict** — le vrai test est plancher +
   contrôleur (~1,9 s en Haiku). Les phrases-tampons restent au programme.
2. **Fin de tour** : léger blanc si l'appelant marque une pause en milieu de phrase —
   c'est `startSpeakingPlan.waitSeconds = 0.4`, vu dans la charge utile. Défaut
   raisonnable pour notre public (appelant stressé, parfois âgé) : **ne pas le réduire**,
   curseur à régler sur du réel.
3. **Barge-in** : impossible de couper l'agent en l'état. Pas bloquant sur des répliques
   courtes, mais **à activer** (`stopSpeakingPlan`) : les tours verbatim longs
   (récapitulatif de RDV, consignes de sécurité) sont exactement ceux qu'un appelant
   pressé voudra couper. Décision réversible, à trancher à l'oreille.

---

## Session du 27/08/2026 (suite) — R66/R67 : « barre oblique », et le jour qui recule

Geoffrey, après un appel : *« il dit vraiment "zéro huit H" et aussi les barres obliques, au
secours. Il faut que je change de transcripteur pour ça ? »*

**Non.** L'agent a dit « je vous réserve samedi 29 BARRE OBLIQUE 0 8 entre 0 9 H et
11 heures » — ce n'était pas la transcription, c'était **notre libellé**, `samedi 29/08
entre 09h et 11h`, lu littéralement par la synthèse. Exactement R58 pour le code postal :
*ce qu'on écrit est ce qu'elle dit.*

### R66 — un jumeau parlé, pas une réécriture

Le libellé écrit part aussi dans les SMS, où « août » ferait basculer le message en UCS-2 —
soixante-dix caractères au lieu de cent soixante (R23). Le mois en toutes lettres est bon
pour l'oreille et coûteux pour l'écrit. **Une seule source de données, deux rendus** :
`samedi 29 août entre 9 heures et 11 heures` à l'oral, `samedi 29/08 entre 09h et 11h` dans
le SMS et sur les pages.

Trois tests ont dû suivre : ils épinglaient le libellé ÉCRIT dans une réplique PARLÉE. C'est
le bon sens de la correction — ce qu'on compare à ce que l'agent dit, c'est ce qui est dit.

### R67 — l'appelant demande aujourd'hui, on lui propose samedi

Le même appel, plus grave :

    Agent : Je peux vous proposer demain entre 8 h et 10 h, ou demain entre 14 h et 16 h.
    User  : Aujourd'hui,
    Agent : Je peux vous proposer samedi 29 août…, ou lundi 31 août…

**Deux jours plus LOIN que ce qu'on venait de proposer.** Trois causes empilées :

1. « Aujourd'hui » n'était pas extrait comme disponibilité — le slot restait vide, donc
   R61 n'avait rien à lire. R61 savait résoudre « demain » ; encore fallait-il que
   quelqu'un le mette dans le slot. Le contrôleur le lit maintenant lui-même, et seulement
   pendant le choix d'un créneau : ailleurs, « aujourd'hui c'est la catastrophe » décrit
   une journée, pas une préférence.
2. Faute de contrainte, le tour était lu comme « aucun des deux » : le calendrier
   AVANÇAIT. Préciser sa préférence donnait l'inverse de ce qu'on demande.
3. Et une fois la contrainte lue, elle était fausse en nature : **un jour relatif est une
   DATE, pas un jour de la semaine.** À 17 h 30 il n'y avait plus rien ce jeudi-là, et
   « aujourd'hui » résolu en « jeudi » proposait **jeudi 3 septembre**. Une semaine plus
   tard. `get_slots` accepte désormais des dates bornantes.

**Et un jour saturé ne fait plus perdre le rendez-vous** : au lieu du repli « Julien vous
rappellera », l'agent dit « je n'ai plus rien à ce moment-là » et propose le plus tôt
possible. Un lead perdu parce que l'appelant avait exprimé une préférence, c'était le pire
des deux mondes.

### Ce que les fixtures ont encore appris

Mon montage de test ouvrait sur « une fuite d'eau dans la salle de bain » — que le mock
classe en `devis_sdb`, donc NON urgente, donc sans créneau le jour même. Le test ne pouvait
pas vérifier ce qu'il prétendait. **Une fixture doit rendre POSSIBLE ce qu'elle vérifie** —
c'est la leçon des personas sous-spécifiés (T07, T15), appliquée à mes propres montages.

Et deux mutations survivantes de plus, toutes deux équivalentes : le garde `hold` de `_s5`
(code mort — `_s5` n'est jamais atteint avec un créneau bloqué, **sixième fois**) et le
`break` des dates (un raccourci : le garde-fou des 21 jours arrête déjà la boucle). La
distinction compte — l'un prétendait protéger, l'autre non.

Suite : **71 PASS**. Mutations 8/8, éval mock 19/19, contrat Postgres rejoué.

---

## Session du 27/08/2026 (suite) — R65 : dater un déploiement ne doit pas être une enquête

Geoffrey conteste une affirmation : *« j'ai du mal à voir comment cet appel tournait sur du
code précédent, je venais de tout redéployer »*. Il avait raison de pousser — j'avais
**déduit** la version déployée d'un indice dans un transcript, au lieu de la mesurer.

### Ce que la vérification a donné

**Mesuré** : sur l'arbre courant, cette réplique est impossible — le garde-fou des faits la
remplace par l'instruction du contrôleur. **Établi** : pour qu'elle existe, la relance doit
être non-verbatim, ce qui n'était vrai qu'avant R57 (26/08 **10:06**) ou après R63 (12:26) —
mais après R63 le garde-fou la bloque. Donc le code déployé précédait 10:06, soit **neuf
commits en arrière**, bien plus vieux que le « l'arbre d'avant » que j'avais écrit.

**Non expliqué** : pourquoi. Un cache, un conteneur non reconstruit, un tunnel pointant sur
une ancienne instance — je n'ai pas de quoi trancher, et je ne l'invente pas.

### Le vrai problème n'est pas cet appel

**C'est la troisième fois dans la journée que je date un déploiement par raisonnement.** Une
information qu'on reconstruit trois fois est une information qui manque.

`/sante` expose désormais la révision, et le serveur l'annonce au démarrage — à côté de
`cookie_secure`, exposé pour exactement la même raison : *un réglage qu'on ne peut pas
vérifier depuis le téléphone est un réglage qu'on croit connaître*. Lue depuis git, avec
repli sur `RELAIS_VERSION` pour les déploiements sans dépôt, et jamais bloquante.

### La leçon, qui vaut au-delà de ce correctif

J'ai présenté une déduction comme un fait. Elle se trouvait être juste — et même plus forte
que ce que j'avais dit — mais je ne l'avais pas vérifiée avant de l'affirmer. **Une
inférence plausible et une mesure ne se disent pas de la même façon**, et c'est à celui qui
affirme de faire la différence, pas à celui qui écoute.

Suite : **69 PASS**. Mutations 5/5, dont celle qui exigeait de simuler l'absence de git —
le chemin de repli n'était emprunté par aucun test, git étant présent sur la machine.

---

## Session du 27/08/2026 — R64 : la seule réponse qu'on ne savait pas lire

L'appel le plus absurde de la série. L'appelant dicte son numéro chiffre par chiffre —
**ce que l'agent venait précisément de lui demander** :

    Agent : Dites-moi les dix chiffres d'un seul coup, sans pause…
    User  : 0 6 0 6 3 0 3 0 1 1.
    Agent : Dites-moi les dix chiffres d'un seul coup, sans pause…
    User  : 0 6 0 6 3 0 3 0 1.
    Agent : Dites-moi les dix chiffres d'un seul coup, sans pause…

Dix chiffres, valides, refusés — avec « ce numéro me semble **incomplet** ».

Cause : la reconnaissance reposait sur une expression régulière qui présuppose des PAIRES
(`0\d` puis quatre groupes de deux). « 0 6 0 6 3 0 3 0 1 1 » n'en a pas ; « 0 6. 0 6 30.
30 11 » non plus. **La réponse à notre propre consigne était la seule que nous ne savions
pas lire.**

Même leçon que R47 pour le code postal : *le découpage appartient à celui qui parle*. Le
contrôleur lit les chiffres, pas leur mise en forme — sur des suites MAXIMALES, donc sans
jamais tronquer (R55), et `_numero_fr` reste le juge (R42).

### Deux observations, une seule à corriger

Le transcript montrait aussi une relance reformulée en « les **10** chiffres » — un chiffre
dans une réplique formulée. Vérifié : **R63 l'attrape déjà**. Cet appel tournait sur l'arbre
d'avant. Il fallait le mesurer plutôt que de corriger deux fois la même chose.

### Une décision épinglée sans être déduite

Deux numéros valides dans un même tour : le PREMIER gagne, comme `re.search` dans
l'extracteur dont ce chemin est le filet. **Je n'ai aucune observation réelle de ce cas.**
Le test épingle donc le comportement actuel sans prétendre à une règle — sans lui, le choix
basculerait en silence au prochain refactor ; avec lui, il faudra le changer exprès. Mon
premier jet inventait la règle inverse (« le dernier gagne, c'est une correction ») à partir
d'un cas de code postal qui, lui, se passait sur DEUX tours. Ce n'était pas la même chose.

### Trois bancs de mutation mal visés

Une mutation de R48 survivait depuis R56 : son ancre `commune_ratees >= 2` désigne désormais
l'ESCALADE (« les cinq chiffres ») et non la borne. Elle survivait en retirant l'escalade,
que ce test-là ne regarde pas. La borne, visée correctement, est tuée. **Une mutation mal
visée ne prouve rien — et elle rassure à tort**, ce qui est pire que pas de mutation.

Suite : **68 PASS**. Mutations 3/4 (la survivante est la défense en profondeur de `_merge`,
vérifiée : `060630301`, `061015476879` et `1234567890` sont tous refusés à l'entrée du slot).

---

## Session du 26/08/2026 (fin) — R63 : le contrôleur énonce, le formuleur demande

Le renversement. Jusqu'ici, chaque fois que le formuleur écornait un fait, on figeait la
PHRASE entière : les créneaux (R38), la clôture (R44), la commune (R45), la question du
secteur (R56), le refus et la re-dictée (R57). Chacun justifié par un défaut réel — et
l'effet cumulé est un agent qui sonne préenregistré, ce que Geoffrey a entendu et nommé.

**La ligne est déplacée** : une réplique formulée peut être tournée comme le modèle veut,
mais elle ne peut énoncer **aucun fait** — ni chiffre, ni jour, ni nom propre hors liste
blanche. Ce sont exactement les trois choses qu'il a inventées en production :

    chiffres   « 0-6-1-0-1-5-4-7-6-8-7-9. C'est bien ça ? »   (numéro refusé, R57)
    jours      « je n'ai pas de disponibilité le samedi »      (créneaux niés, R38)
    noms       « Vous êtes sur Orange, dans le Vaucluse ? »    (lieu inventé, R56)

**Un fait ne se reformule pas : il se cite ou il se tait.**

### La contrepartie : huit questions rendues au formuleur

La question du secteur, ses deux relances, et les quatre demandes de numéro — dont celle
qui sonnait le plus robot — sont **dégelées**. Elles étaient figées uniquement pour
empêcher le modèle d'y glisser un lieu ou des chiffres ; le garde-fou l'interdit désormais
directement. Ce sont des questions : rien à énoncer, tout à demander.

### Une table de communes ne suffisait pas

Premier essai : interdire les communes de nos tables. Il ne voyait pas « Orange » ni
« Vaucluse » — ils ne sont pas en Île-de-France. Le formuleur cite ce qu'il veut, pas ce
que nous connaissons.

Le critère qui marche est plus grossier et plus juste : **une majuscule en milieu de phrase
est presque toujours un nom propre**, et un nom propre est un fait. Avec une liste blanche
de ce que le contrôleur a RÉSOLU — le patron, l'entreprise, la commune établie, le nom de
l'appelant — plus les civilités. Il attrape « Orange », « Vaucluse », « Nogènes-sur-Marne »,
« Deuil La Barre », « Essonne », et laisse passer « Julien », « Dupont Chauffage »,
« Monsieur Roux ».

⚠️ **Compromis assumé, écrit dans le code** : la règle ne sait pas distinguer « Orange »
d'un mot courant capitalisé au milieu d'une phrase. Il faudrait un dictionnaire. Le faux
positif coûte du NATUREL — la réplique replie sur l'instruction du contrôleur, correcte par
construction — jamais de la correction. **On préfère un agent parfois plus sec à un agent
qui invente un nom de ville.**

### Le garde-fou a encore trouvé notre faute avant celle du modèle

Premier passage, un seul test tombe : R07. Cause — la promesse de rappel du **transfert**
contenait « 2 heures » et n'était pas verbatim, alors que celle de `_sans_rdv` l'était
(« engagement jamais réécrit »). Une incohérence de notre code, invisible depuis des jours.
Troisième fois qu'un garde-fou neuf trouve d'abord notre propre faute (après R53 et R57).

### Ce que R63 rend redondant, et pourquoi on le garde quand même

Rejoués après coup, plusieurs bancs de mutation ont des survivants : retirer le `verbatim`
de la relecture de commune (R45) ou de la phrase de refus (R57) ne casse plus rien — le
garde-fou des faits rattrape. Ces `verbatim` deviennent de la **défense en profondeur**, et
ils gardent une autre raison d'être : **ils épargnent un appel au modèle** sur des phrases
qui n'ont rien à formuler, et garantissent la forme exacte. On les conserve pour la latence
et l'exactitude, plus pour la protection.

Et deux banc entiers sont **périmés par le dégel** (mut_r55, mut_r62 pour partie) : ils
testaient un verbatim qu'on a retiré exprès. Leur propriété est reprise par le banc de R63.

`communes.py` est né de ce changement : `guards` a besoin des tables, et il ne peut pas
importer `engine` (qui importe `guards`).

Suite : **67 PASS**. Mutations 10/10, et les bancs voisins rejoués (R41 14/14, R52 7/7,
R59 6/6, R60 5/5, R61 6/6). Contrat Postgres rejoué.

---

## Session du 26/08/2026 (fin) — R62 : le prix cumulé des verbatim, et la réponse

Geoffrey, après l'appel où l'agent a répété trois fois la même phrase à quelqu'un qui
coopérait : *« ça m'a l'air d'être un problème basique qu'elle aurait pu comprendre au lieu
de tourner en rond comme un robot préenregistré… et non une IA. On vend de l'IA avec notre
produit quand même. Est-ce que ça vaudrait le coup de repasser sur Sonnet ? »*

### Non — et c'est mesurable

Ces phrases sont **verbatim** (R57, pour empêcher le formuleur de faire confirmer des
chiffres refusés). Mesuré avec un espion sur `reply` : **zéro appel au formuleur** pendant
ces trois tours. Aucun modèle n'est consulté ; Sonnet produirait les mêmes octets.

Et sur le fond, la comparaison a déjà été faite le 25/08 : Sonnet 42/42, Haiku 42/42 — à
parité sur les verdicts — pour une latence de tour de **3,42 s contre 1,93 s**. Au téléphone,
c'est décisif dans l'autre sens.

⚠️ Une comparaison des seules INTERCEPTIONS de garde-fous entre les deux modèles n'est pas
disponible : les passages Sonnet du 25/08 précèdent R37, R46, R51, R52 et R53. Pour trancher
il faudrait rejouer les 19 personas en Sonnet sur l'arbre courant. C'est faisable et cher ;
la question est posée au journal, pas tranchée.

### La vraie cause est de mon fait

Chaque `verbatim=True` a été ajouté après un défaut réel : R38 (le formuleur niait les
créneaux), R44 (clôture bégayée), R45 (commune écorchée), R56 (quiz sur le Vaucluse), R57
(relecture de chiffres refusés). Chacun justifié localement. **L'effet d'ensemble est que
l'agent sonne préenregistré** — et c'est exactement ce que Geoffrey a entendu.

La réponse n'est pas de rendre la main au formuleur, qui inventerait à nouveau des chiffres.
C'est de donner au **contrôleur plusieurs phrases au lieu d'une** : les « phrases-tampons
pré-approuvées » de l'arbitrage voix du 25/08, restées au journal jusqu'ici. R62 en écrit les
premières — la seconde relance reconnaît qu'on a déjà demandé et **change de stratégie** :
« Excusez-moi, je n'y arrive pas. Dites-moi les dix chiffres d'un seul coup, sans pause. »

### La piste à évaluer ensuite

Au lieu de figer des PHRASES, interdire les FAITS dans un tour formulé : un garde-fou qui
refuse chiffres, dates, prix et noms de lieux hors verbatim. Le formuleur retrouverait sa
liberté de formulation sans pouvoir inventer une donnée. Consigné en dette n°0.

### Un second défaut trouvé en écrivant le test

« 0 6. 30 » compte trois chiffres, et la branche « numéro inexploitable » n'en tenait compte
qu'à partir de CINQ. Un appelant qui dicte **par morceaux** tombait donc dans la branche de
celui qui n'a rien donné, bornée à deux tentatives. On le renvoyait au repli en croyant qu'il
se dérobait, alors qu'il était en train de répondre. Seuil abaissé à deux chiffres — et une
mutation a exigé qu'un chiffre ISOLÉ (« j'ai pas 2 minutes ») n'en soit pas une.

Suite : **66 PASS**. Mutations 5/5.

---

## Session du 26/08/2026 (fin) — R61 : « demain » n'était pas un jour

Appel réel où le RDV est bien pris, mais où l'appelant a dû se répéter. Sa première phrase :

    « j'ai une fuite dans la salle de bain, qui habite à Nogent-sur-Marne, voudrais un
      rendez-vous n'importe quand dans la journée de DEMAIN si possible »

Et l'agent propose « aujourd'hui entre 17 h et 19 h, ou demain entre 08 h et 10 h ». Il a
fallu qu'il réponde **« J'ai dit demain. »** pour obtenir ce qu'il avait demandé d'emblée.

`_contraintes_dispo` ne reconnaissait que les NOMS de jours (« samedi ») et les moments
(« matin »). « demain » n'est pas dans la table des jours de la semaine — la contrainte
n'existait donc pas. C'est pourtant la façon **la plus courante** de dire un jour au
téléphone, bien avant « mardi ».

Même famille que R36 (contrainte annoncée tardivement) et R39 (« rien de plus tôt » contre
une contrainte nouvelle) : le créneau proposé doit respecter ce que l'appelant a dit, quand
il l'a dit. Ici, la contrainte était là depuis le premier mot.

### La mutation qui a trouvé le vrai piège

« après-demain » contient « demain » : sans un ordre explicite du plus long au plus court,
un appelant qui dit après-demain obtient demain. Tué du premier coup.

Mais une mutation a survécu : *calculer le jour sur l'instant UTC au lieu de l'heure de
pendule*. À 9 h du matin, UTC et Paris tombent le même jour — le défaut est invisible. Il
a fallu **l'appel de nuit** : à 22 h 30 UTC un lundi, il est 00 h 30 le MARDI à Paris, donc
« demain » vaut mercredi. Calculé en UTC, on répondrait mardi — soit la nuit même.

Un appelant qui a une fuite à minuit et demi et qui dit « demain » n'entend pas « dans une
heure ». C'est la règle n°7 qui se gagne ou se perd là, et R25 avait déjà payé pour
l'apprendre.

### Ce que cet appel montre AUSSI, et qui n'est pas de notre ressort

Le début de chaque réplique de l'agent est **coupé à l'audio** : « Se passe-t-il » pour
« Que se passe-t-il », « je n'ai● », « Je pas bien noté », « Peux vous proposer »,
« Recevrez un SMS », « Quoi que ce soit coince ». Notre texte est complet et verbatim — la
troncature est en aval. À rapprocher de `startSpeakingPlan` et du chevauchement déjà
constaté.

Et une observation d'ergonomie à trancher plus tard : l'appelant a dicté son numéro en
morceaux (« 0 6. 30 », « 30 », « 4 0 4 5 »), et chaque fragment a reçu **la même phrase de
refus**, mot pour mot, trois fois. R55 a raison de refuser ; répéter la même phrase à
quelqu'un qui coopère n'aide pas. Une relance qui varie — « donnez-moi les dix chiffres d'un
seul coup » — reste à écrire.

Suite : **65 PASS**. Mutations 6/6.

---

## Session du 26/08/2026 (fin) — R60 : on jetait des tours que la plateforme nous donnait

Trouvé en répondant à une question de Geoffrey : *« à quel point le mock joue sur le
comportement de Haiku ? Normalement l'IA aurait dû pouvoir couvrir les infos de la
conversation, non ? »*

La réponse directe est non, et par construction : **l'extracteur ne voit jamais
l'historique.** Il reçoit la phrase courante et un contexte minuscule ; c'est le contrôleur
qui tient l'état (règle n°1). Ce n'est pas un chat. Et dans le cas de R59, le tour n'est même
jamais arrivé jusqu'au modèle — `est_un_rejeu` s'exécute dans `api.py`, avant `process()`.

Mais la question portait juste par un autre chemin, et elle a trouvé un second trou.

### La plateforme nous donne tout, et nous ne lisions que le dernier message

Mesuré : si une requête est perdue (réseau, 500, expiration) et que la suivante arrive avec
deux tours d'avance, l'adaptateur ne traitait que le dernier.

    Vapi envoie : [« J'ai une fuite, j'habite Nogent-sur-Marne 94130 »,
                   « Dupont, 06 12 34 56 78 »]
    traité       : [« Dupont, 06 12 34 56 78 »]
    slots        : {telephone_rappel} — commune, code postal et problème PERDUS

L'information était dans la charge utile. On la jetait. Et le client n'a aucune raison de
redire ce qu'il a déjà dit : c'est le « Déjà dit. » de R59, vu par un autre chemin.

`textes[traites:]` rattrape le retard, dans l'ordre. Avec une **borne** à trois tours : un
retard de un ou deux vient d'une requête perdue, ce qui arrive ; un retard de dix voudrait
dire que plusieurs requêtes consécutives ont échoué, et rejouer dix tours dans une seule
requête HTTP ferait expirer l'appel — le client entendrait le silence, ce qui est pire que
de perdre un tour.

### Ce que le mock change vraiment, puisque la question était là

Il ne tourne **jamais** au téléphone — sauf comme filet : `ResilientLLM` y retombe si l'API
échoue, pour ne jamais rester muet. Là où il compte, c'est sur ce que nos tests peuvent
VOIR. Quand il est *meilleur* que Haiku sur un point, un test passe et la production casse :
c'est exactement T14, dont la regex refusait douze chiffres là où Haiku les tronquait (R55).
R26, R42, R47, R55 viennent tous de cet écart — et c'est ce qui justifie le coût de l'éval
réelle.

### Trois bancs de mutation à recalibrer, et une mutation resurvécue

Le rattrapage a déplacé le traitement du tour courant : l'ancre de R41 (« c'est le PREMIER
tour qui est traité ») visait un index qui n'existe plus, et la mutation « la transcription
qui se précise n'est traitée par personne » appartient désormais au banc de R59, seul à
exercer ce cas. **Un correctif qui touche un chemin partagé périme les mutations de tous les
tests qui passent par là** — c'est la troisième fois aujourd'hui, et ça vaut d'être su :
après un changement d'architecture, rejouer les bancs voisins, pas seulement le nouveau.

Suite : **64 PASS**. Mutations 5/5 (R60), 6/6 (R59), 14/14 (R41), contrat Postgres rejoué.

---

## Session du 26/08/2026 (fin) — R59 : le garde de rejeu a jeté la commune d'un client

L'appel le plus coûteux de la série. L'appelant donne sa commune dans sa PREMIÈRE phrase —
Nogent-sur-Marne, **en zone** — et s'entend redemander trois fois où il habite :

    User  : Je suis dans la salle de bain. J'habite sur Nogent-sur-Marne.
    …
    Agent : Êtes sur quelle commune
    User  : Déjà dit.
    Agent : J'ai besoin de votre commune ou code postal…
    User  : Bonjour sur le membre.                      (STT : Nogent-sur-Marne)
    Agent : Je n'arrive pas à situer votre commune…
    User  : Vis à nos gens sur moi.                     (STT : Nogent-sur-Marne)
    Agent : Je transmets tout ça à Julien…

« Déjà dit. » Il avait raison. **Un client en zone, avec une fuite, perdu** — la catégorie
d'échec la plus chère du produit, et la première fois qu'on la voit.

### La résolution n'a pas fauté

Rejouée sur l'arbre courant, cette phrase donne `Nogent-sur-marne / 94130` du premier coup :
avec un extracteur vide, avec une commune sans code postal, avec une paire incohérente. Les
trois variantes plausibles du modèle réel aboutissent. **Le texte que le moteur a reçu
n'était donc pas celui que la plateforme affiche.**

### Le coupable est un garde que j'ai écrit à l'étape 0

`est_un_rejeu` comparait le NOMBRE de messages `user` à ce que notre transcript contient
déjà. Quand l'appelant parle par-dessus l'accueil — ce qui est arrivé aux deux derniers
appels, faute de `stopSpeakingPlan` — la transcription de son tour arrive en **deux temps** :
d'abord tronquée, puis complète. Les deux requêtes portent le même nombre de messages. Le
garde prend la seconde pour une retransmission et la jette.

Ce qui a été jeté ici, c'est « J'habite sur Nogent-sur-Marne ».

Le barge-in de l'étape 0 (quatre requêtes en sept secondes) était bien un rejeu : texte
**identique**. Une transcription qui se précise, elle, **s'allonge**. C'est ce qui les
distingue, et le garde ne regardait pas.

⚠️ Sans la charge utile de cet appel, je ne peux pas PROUVER que c'est la cause. Ce que le
test prouve, c'est que le garde perdait bel et bien un tour dans ce cas-là.

### Ce que cet épisode dit de l'étape 0

`est_un_rejeu` est né d'une mesure réelle — quatre requêtes identiques pendant un barge-in —
et il était juste pour ce cas-là. Il a échoué sur le cas voisin, que la mesure n'avait pas
montré. **Un correctif taillé sur une seule observation couvre une seule observation.** La
sonde a bien fait son travail ; c'est mon inférence qui a généralisé trop vite.

### Effet en cascade sur les bancs de mutation

Changer la signature a fait tomber trois ancres de R41, et une mutation y a **resurvécu** :
« traiter le PREMIER tour au lieu du dernier ». R41 vérifiait qu'un tour avait avancé, pas
LEQUEL — et depuis R59, traiter un ancien message fait aussi avancer le compteur. R41 exige
désormais que le dernier tour traité soit bien le dernier envoyé. 14/14 rétabli.

Suite : **63 PASS**. Mutations 5/5 (R59), 14/14 (R41), contrat Postgres rejoué.

---

## Session du 26/08/2026 (fin) — R58 : un code postal français est DEUX nombres

Premier appel où **l'agent parle en premier** (réglage Vapi corrigé côté Geoffrey). Le
déroulé est propre de bout en bout : ouverture avec l'annonce IA, consigne de sécurité,
question du secteur, `91 260` lu du premier coup, **relecture avant refus** (R54 en
production), refus verbatim sans commune inventée. Aucun garde-fou déclenché.

Une observation, et elle est plus grosse qu'elle n'en a l'air. Nous émettions
« J'ai noté le 91 260 » — avec une espace — et la synthèse a prononcé
**« quatre-vingt-onze MILLE deux cent soixante »**. Elle joint les deux groupes en un seul
nombre ; une espace ne lui suffit pas.

Geoffrey l'a formulé en l'écrivant, et c'est la clé de tout ce qu'on a corrigé aujourd'hui :
**on dit le numéro du département, puis le reste.** « Quatre-vingt-onze, deux cent
soixante. » Jamais en un seul nombre.

D'où la symétrie qu'on n'avait pas vue. R43 (« 91 260 »), R47
(« quatre-vingt-onze, deux cent soixante »), R49 (« 91/260 ») : trois correctifs, trois
symptômes du même fait. **Un code postal français est deux nombres, pas un.** Le STT le rend
en deux morceaux parce qu'il est prononcé en deux morceaux — et nous, on l'écrivait en un
seul, donc la synthèse le lisait en un seul. Les deux bouts de la chaîne butaient sur la
même chose, vue d'abord à l'entrée puis à la sortie.

Virgule entre les groupes désormais, et le tiret avant la question de confirmation (un point
après des chiffres est lu comme une fin d'énoncé, R46).

⚠️ Ce que le test ne prouve pas : que la synthèse prononce bien deux groupes. Il vérifie ce
qu'on ÉMET, seule chose qui nous appartienne. Le reste demande une oreille.

**Reste à régler côté plateforme** : l'appelant a parlé par-dessus l'ouverture (« Vit dans la
salle de bain. J'ai une fuite. » — deux tours mêlés), faute de `stopSpeakingPlan`.

---

## Session du 26/08/2026 (fin) — 57/57, et ce que les appels réels ont coûté

Troisième passage : **57/57**, zéro incident de harnais. Trajectoire de la journée sur les
dix-neuf personas : **50/57 → 55/57 → 57/57**, chaque palier après un lot de correctifs
tirés des échecs du précédent.

### Le bilan de la journée

Onze défauts, tous trouvés par un appel vocal réel ou par un persona qui en reprenait la
dictée : R42 (numéro tronqué), R43 (code postal dicté), R44 (clôture verbatim), R45
(commune canonique), R46 (re-salutation), R47 (nombres prononcés), R48 (commune bornée),
R49 (barre oblique, commune vérifiée), R50 (code postal validé), R51 (vouvoiement), R52
(salutation nulle part), R53 (une seule question), R54 (relecture avant refus), R55 (numéro
confronté au dit), R56 (question verbatim), R57 (paire cohérente).

**Aucun n'avait été vu par les quatorze personas écrits en imaginant des appelants.** C'est
la leçon la plus solide de la journée : un persona tiré d'un appel réel trouve ce qu'aucune
imagination ne produit — y compris avant d'être joué, T15 ayant révélé le bug de la virgule
en mock.

### Les garde-fous travaillent en continu

Sur ce dernier passage, **23 interceptions** sur 57 conversations : 7 re-salutations,
6 caractères imprononçables, 4 mises en forme markdown, 3 tutoiements, 3 questions
multiples. Aucune n'a fait échouer un scénario — le repli sur l'instruction du contrôleur
fonctionne — mais elles disent que le formuleur produirait sans cesse de l'inacceptable si
on le laissait faire. Les cinq garde-fous nés aujourd'hui tirent tous les trois passages.

### Ce qui reste au formuleur

L'accueil, la qualification, la réponse tarifaire, les tours d'empathie. **Tout ce qui
énonce un fait, un lieu, un chiffre ou un engagement est verbatim.** Ce n'est pas une
décision prise d'un coup, c'est le résidu de six correctifs successifs, chacun ajouté après
qu'une phrase précise a été mutilée au téléphone.

### Prochaine étape

Un appel vocal réel sur l'arbre corrigé, avec `endCallPhrases` branché sur la phrase de fin
et `stopSpeakingPlan` actif. Les six appels de la journée ont tous été passés avant au moins
une partie des correctifs : on n'a encore jamais entendu ce produit dans son état actuel.

---

## Session du 26/08/2026 (suite) — R57 : la paire commune/CP n'était pas recoupée

Deuxième passage réel : **55/57** (contre 50 avant R55/R56). Deux échecs restants, un sur
trois chacun, et trois causes — toutes de la même famille : *un fait est accepté sans être
recoupé, ou une phrase de fait est laissée au formuleur.*

### La paire commune / code postal n'était pas vérifiée

    client : C'est Zivier-sur-Orge, avec le code postal, c'est le 91260.
    agent  : Juste pour être sûr — vous êtes bien à Deuil La Barre ?

Le lead portait `commune: Orsay, code_postal: 91260`. **Orsay est 91400.** Deuil-la-Barre
est 95170 — un autre département, et c'est celle qui a été PRONONCÉE.

Chaque valeur était individuellement valide. R35 exige que commune et CP s'écrivent en
PAIRE ; R49 exige que la commune soit connue de nos tables. **Personne ne vérifiait que la
paire est cohérente.** Trois règles empilées sur la même donnée, et le trou était entre
elles.

Le code postal décide de la zone : c'est donc lui qui fait foi. Une commune qui ne lui
correspond pas est écartée, et on dit « votre secteur » ou on relit les chiffres — toujours
préférable à nommer une ville au hasard.

### Deux phrases de fait encore laissées au formuleur

**La demande de re-dictée du numéro.** T14 : le contrôleur a refusé douze chiffres (R55
fonctionne) et demandé de redonner le numéro chiffre par chiffre. Le formuleur en a fait une
RELECTURE des douze chiffres refusés — « 0-6-1-0-1-5-4-7-6-8-7-9. C'est bien ça ? ».
L'appelant a dit oui, le contrôleur n'a rien enregistré, l'appel a fini sans RDV. **Le
formuleur a fait confirmer un numéro que le contrôleur venait de rejeter.**

**La phrase de refus hors zone.** Elle passait par le formuleur, qui y a glissé « Vous me
dites Yvelines, 91260, Zivier-sur-Orge » : un département faux et une commune inexistante,
dans la phrase la plus définitive de l'appel.

### Ce que le formuleur a encore le droit de dire

À force de retirer, la liste tient en une ligne : **l'accueil, la qualification, la réponse
tarifaire, les tours d'empathie.** Tout ce qui énonce un fait, un lieu, un chiffre ou un
engagement est verbatim. Ce n'est pas une décision prise d'un coup — c'est le résultat de
R38, R44, R45, R56 et R57, chacune ajoutée après qu'une phrase précise a été mutilée en
production.

### Une mutation équivalente qui n'est PAS du code mort

`if canonique is None or not cp: return None` : sans le `not cp`, la boucle rendrait None de
toute façon (`None in cps` est faux). La mutation survit donc, et c'est normal — c'est un
raccourci qui évite de balayer mille cinq cents entrées à chaque tour, pas un garde qui
prétendrait protéger quelque chose. Gardé et documenté comme tel, à distinguer des cinq
retraits de code mort précédents.

Suite : **61 PASS**. Mutations 5/5, éval mock 19/19.

---

## Session du 26/08/2026 (suite) — première éval réelle des nouveaux personas : 50/57

Les cinq personas tirés des appels vocaux ont trouvé, au premier passage, **trois défauts
que quatorze personas imaginés n'avaient jamais vus** — et les sept échecs sont tous chez
eux. C'est exactement ce qu'on leur demandait.

### R55 — un numéro bien FORMÉ mais tronqué (T14, 3 échecs sur 3)

    client : c'est le 06 10 15 47 68 79.
    agent  : Je répète votre numéro : 06 10 15 47 68, c'est bien ça ?
    client : Oui c'est bien ça.

Le défaut de l'appel vocal du matin, reproduit à l'identique — **alors que R42 était censé
le couvrir.** R42 vérifie la FORME : dix chiffres, commençant par 0, sans lettres. Le
modèle a rendu « 0610154768 » : une forme irréprochable, deux chiffres perdus. Le
contrôleur n'avait aucun moyen de le savoir.

C'est la limite de tout contrôle de forme : il ne dit rien de la **correspondance** entre ce
qui est extrait et ce qui a été dit. `_numero_suspect` confronte donc les deux — la
signature d'une troncature est nette, le numéro extrait est un *préfixe strict* d'une suite
de chiffres de la phrase. Un numéro donné normalement est ÉGAL à sa suite, pas un morceau
de suite.

Leçon plus large : **R42, R50, R55 sont trois couches sur le même problème** — le
contrôleur ne peut pas faire confiance à l'extracteur, et chaque couche a été ajoutée après
qu'un cas réel a franchi la précédente. La forme, la plausibilité, puis la correspondance.

### T15 — mon persona était fautif, pas le produit

L'appelant simulé disait « j'habite à Créteil, le code postal c'est quatre-vingt-quatorze,
cent trente ». Créteil est **limitrophe** (94000) : le modèle a tranché en faveur de la
commune, ce qui est défendable sur une entrée contradictoire. Le produit a eu raison ; c'est
mon rôle qui n'épinglait pas la commune, et l'appelant simulé en a inventé une dont le vrai
code postal contredisait celui qu'il prononçait.

Deuxième fois qu'un de mes personas dérive ainsi (après T07). La règle, écrite dans le
persona : **un persona doit épingler tout fait que le verdict affirme.** Si le verdict exige
`cp=94130`, le rôle doit faire de 94130 la seule réponse cohérente.

### R56 — le formuleur a transformé la question en quiz (T17, 2 échecs sur 3)

    client : J'habite je visite sur Orange.
    agent  : Ah d'accord ! Vous êtes sur Orange. C'est dans le Vaucluse, c'est bien ça ?
    client : Ben non non, attendez, c'est Zivier-sur-Orge…
    agent  : Je transmets tout ça à Julien — il vous rappelle sous 2 heures.

Deux défauts en quatre lignes.

**Le formuleur a remplacé « Vous êtes sur quelle commune ? » par une question de
géographie**, en nommant au passage un lieu que nos tables ne connaissent pas — ce que R49
interdit au contrôleur et n'interdisait pas au formuleur. Troisième mutilation de cette
question précise (« Pouvez-vous ? Oui, Bonjour… », les re-salutations, le Vaucluse). Elle
est désormais **verbatim** : une question factuelle de six mots n'a rien à gagner à être
reformulée.

**Et la borne de R48 a lâché pendant que l'appelant insistait.** Deux tentatives, puis
repli. R48 avait raison de borner, mais répéter deux fois la même question et abandonner
n'est pas une conversation. La seconde relance demande maintenant **les cinq chiffres du
code postal** — la leçon de R43, restée jusqu'ici au journal : le code postal a sauvé un
appel réel que le nom de commune avait perdu deux fois. Cinq chiffres résistent mieux à la
transcription qu'un nom propre. Et c'est ce qui justifie une troisième chance : poser une
question DIFFÉRENTE, pas la même.

### Effet de bord révélateur

Rendre cette question verbatim a fait tomber R51, R52 et R53 : leurs doubles de formuleur
étaient branchés sur ce tour, qui ne l'appelle plus. Il a fallu les déplacer sur la demande
de précision de S1. C'est une mesure de ce qui reste au formuleur : l'accueil, la
qualification, la réponse tarifaire et les tours d'empathie. Tout ce qui énonce un fait ou
un engagement est verbatim.

### Encore du code mort, cinquième fois

J'avais ajouté la confrontation au texte dit **aussi** dans la branche de correction de
`_s4`. Une mutation l'a montrée sans effet : `_chiffres_dits` retire déjà tout numéro
suspect avant qu'on y arrive, et les deux contrôles portent sur le même texte. Retiré.

Et une mutation a été supprimée plutôt que forcée (la virgule dans les séparateurs de
suite) : entre l'inclure et l'exclure, aucun énoncé réaliste ne change de verdict.

Suite : **60 PASS**. Mutations 7/7 (R55/R56), R42 rejouée 10/10, éval mock 19/19.

---

## Session du 26/08/2026 (suite) — R54 : rendre la correction possible avant le refus

Question de Geoffrey avant de lancer l'éval : quand quelqu'un essaie de se corriger et que
l'agent est déjà passé à l'étape suivante, est-ce vu et corrigé, ou laissé tel quel par
choix ? **Ni l'un ni l'autre — ça n'avait jamais été examiné.**

Deux gels coexistaient, et un seul était voulu. Le gel **après réservation** (`hold`) est un
choix écrit et commenté : créneau bloqué, plus rien ne bouge. Le gel **après clôture**,
lui, était un effet de bord — et R44 l'a *durci* la veille en rendant la phrase de fin
verbatim pour accrocher `endCallPhrases`. La boucle a été renforcée sans qu'on se demande
si elle devait exister.

Deux appels sur six ont buté dessus. Et pire que l'ignorer : `process` rendait la phrase de
clôture **avant même d'enregistrer** ce que l'appelant avait dit. La correction ne figurait
donc dans AUCUN transcript — Julien ne pouvait pas voir que son client avait insisté. Le
seul défaut de la journée silencieux des deux côtés : ni entendu, ni tracé.

### Ce qui change

1. **Le secteur est relu avant tout refus.** « J'ai noté le 91 260, c'est bien ça ? », ou
   le nom de la commune quand notre table la connaît (R49). Une fois, et une seule. Cela
   place la correction là où la machinerie fonctionne déjà, au lieu d'espérer la rattraper
   après coup.
2. **Ce qui est dit après la clôture est conservé** dans le transcript. On ne relance pas
   la conversation pour autant — dans le chemin API le lead est déjà persisté et
   `cloturer_appel` refuse un second passage — mais la trace permet un rappel humain.

Coût assumé : un tour de plus sur chaque appel hors zone. Bénéfice : l'appelant mal
transcrit a un moyen de revenir, et il n'en avait aucun.

### Une décision renversée, et il faut le dire

R30 contenait le point inverse, explicitement : *« une commune donnée EN RÉPONSE à la
question ne se fait pas reconfirmer »*, au motif qu'une donnée demandée est fiable et
qu'une question de plus est une question de trop. C'était défendable à l'écrit. Six appels
vocaux l'ont invalidé : « Zivier-sur-Orge » pour Juvisy, « 160 » pour un code postal,
« 91/260 » illisible trois fois. **Demander ne fiabilise rien quand la transcription se
trompe.** Le test porte désormais la trace du renversement plutôt que d'être réécrit en
silence.

### Sept tests sont tombés, et ils avaient raison

Premier jet : la relecture VIDAIT les slots, comme le faisait le chemin de la commune
glanée. Sept tests l'ont relevé d'un coup en attendant d'y trouver le code postal. Ils
avaient raison — un état où l'on a posé une question SUR un code postal sans plus l'avoir
en mémoire est incohérent, et si l'appelant raccroche pendant la relecture, le lead ne dit
plus rien. Le secteur reste donc dans les slots ; ce que le vidage garantissait est assuré
autrement (signal de correction dans `_resoudre_commune`, `code_postal` réécrivable tant
qu'aucun créneau n'est bloqué).

### Encore du code mort, quatrième fois

`self.flags["zone"] = None` pendant la relecture : hérité du temps où les slots étaient
vidés, et sans **aucun** effet observable une fois le vidage retiré — une correction vers
un autre secteur hors zone est refusée une seule fois de toute façon, soit par la
revalidation de `process`, soit par le bloc de `_s2`, jamais deux. Une mutation l'a montré.
Retiré.

Et un trou dans ma propre assertion : je vérifiais que la correction remplissait le slot et
que l'appel n'était pas clos, sans vérifier qu'il **avançait**. Une mutation survivait en
laissant l'agent redemander sa commune à quelqu'un qui venait de la donner.

Mutations 8/8. Suite : **58 PASS**. Éval mock 19/19, contrat Postgres rejoué.

---

## Session du 26/08/2026 (suite) — cinq personas tirés des appels réels

Les six appels vocaux du 26/08 ont produit dix défauts. Aucun n'était couvert par les
quatorze personas existants — ils avaient été écrits en imaginant des appelants, pas en
en écoutant. Cinq personas nouveaux reprennent les dictées **telles qu'elles ont été
prononcées ou transcrites** :

| Persona | Dictée réelle | Défaut qu'il verrouille |
|---|---|---|
| `T14_numero_douze_chiffres` | « 06 10 15 47 68 79 » | R42 — troncature silencieuse |
| `T15_code_postal_en_lettres` | « quatre-vingt-quatorze, cent trente » | R47 — nombres prononcés |
| `T16_appelant_se_reprend` | « le quatre-vingt Non, c'est 160 » | R50 — CP invalide qui raccroche |
| `T17_commune_deformee` | « je visite sur Orange », « Zivier-sur-Orge » | R49 — commune non vérifiée |
| `T18_premier_tour_incomprehensible` | « Et tu cliques dans la salle de bain » | R52/R53 — réplique brouillonne |

**Le verdict de l'éval sait désormais vérifier le NUMÉRO** (`tel`). Il ne le faisait pas :
c'est pourtant le seul champ dont une valeur fausse produit un RDV d'apparence
parfaitement normale — lead complet, score correct, et personne ne peut rappeler le
client. Aucune autre clé du verdict ne l'aurait vu, et c'est précisément le défaut R42.

**T14 est construit pour être discriminant** : le numéro correct donné après relance
(`06 44 55 66 77`) n'est PAS un préfixe de la dictée fautive. Une troncature silencieuse
rendrait `0610154768` — un numéro qui ressemble à s'y méprendre à un numéro valide, et que
le test aurait accepté si j'avais gardé le même numéro dans les deux tours.

### Un persona a trouvé un défaut avant même d'être joué en réel

`T15` échouait en mock. « quatre-vingt-quatorze, cent trente » — la façon NORMALE de dicter
94130 — donnait 9400 : la virgule est invisible pour l'analyseur, et « cent » multipliait le
nombre en cours. Le français « quatre-vingt-quatorze cents » existe, mais ce n'est pas ce
que dit quelqu'un qui donne son code postal.

**La ponctuation ferme désormais un nombre ; le trait d'union, non.** Le trait d'union est
interne aux nombres français (« quatre-vingt-onze ») et le premier appel réel l'avait sur
toute la dictée : « Quatre-vingt-onze-deux-cent-soixante ». S'il coupait, ce cas-là
casserait.

Un persona qui reprend une vraie dictée trouve des défauts tout seul — c'est l'argument
pour les écrire à partir d'appels plutôt que d'imagination.

### Non joué

Le passage réel n'est **pas** lancé : 19 personas × 3 coûtent une clé et du temps, et c'est
une décision qui appartient à Geoffrey. La plomberie est vérifiée (19/19 en mock).

---

## Session du 26/08/2026 (suite) — R52/R53 : quand un garde-fou trouve d'abord notre faute

Sixième appel réel. Une seule réplique, deux défauts :

    Agent: « Pouvez-vous ? Oui, Bonjour, vous avez une fuite dans la salle de bain ?
             D'accord, dites-moi, vous êtes sur quelle commune ? »

### R52 — la salutation n'était interdite qu'en TÊTE de réplique

R46 signalait la re-salutation, mais ancrée au début. Ici le « Bonjour » est au milieu,
précédé d'un fragment, et il passe.

**C'était mon jugement, et la production le contredit.** J'avais ancré le motif pour
protéger une phrase comme « dites-lui bonjour de ma part », et j'avais même écrit un test
qui l'exigeait. Cette phrase n'existe pas dans ce produit ; le « Bonjour » perdu au milieu
d'une réplique, lui, s'est produit. *Un garde-fou calibré sur un cas imaginé plutôt que sur
un cas observé protège le mauvais côté.* L'exception a été retirée, et le test qui la
défendait porte désormais la note de sa suppression.

### R53 — une réplique ne pose qu'une question

Trois points d'interrogation. Au téléphone, c'est pire qu'inélégant : l'appelant répond à
celle qu'il a retenue, et le contrôleur reçoit une réponse à une question qu'il n'a pas
posée. Le slot attendu n'arrive pas, la question est reposée, et l'appelant a l'impression
de se répéter. **C'est le mécanisme exact des boucles qu'on passe notre temps à borner** —
R48 et R32 en traitaient les symptômes.

### Et le garde-fou a trouvé notre faute avant celle du formuleur

Premier effet de la règle : **deux tests existants sont tombés** (R38, R45). Cause :
l'instruction de S1 posait elle-même deux questions —

    « Pouvez-vous me préciser ce qui vous arrive ? Une fuite, un souci de chauffage,
      autre chose ? »

Les exemples sont une liste, pas une seconde question : un tiret les rattache désormais à
la première.

Ce que cet incident révèle est plus important que la coquille. **Quand une instruction du
contrôleur viole un garde-fou, `_say` replie sur `safe_fallback`** — une phrase générique
(« je préfère laisser Julien vous répondre »). L'agent devient donc MUET sur cet état-là,
sans erreur, sans trace ailleurs que dans le lead. R53 inscrit donc un contrôle
**exhaustif par lecture de l'arbre syntaxique** de toutes les instructions `_say` : pas un
balayage de scénarios, qui en manquerait toujours un.

Ma vérification préalable, elle, était un `grep` sur des littéraux d'une seule ligne — et
l'instruction fautive était écrite sur deux. Deuxième fois de la journée qu'un contrôle
approximatif me fait croire une chose fausse (la première : `grep` et « vous **êtes** »).
Pour affirmer une propriété sur tout le code, lire le code, pas des lignes.

---

## Session du 26/08/2026 (suite) — R50/R51 : premier appel sur l'arbre corrigé

Cinquième appel réel, et le premier à tourner sur le code corrigé. **R49 a fonctionné en
production** : l'appelant disait « Zivier-sur-Orge » (le STT pour Juvisy), la commune n'est
dans aucune de nos tables, et l'agent a dit « votre secteur » au lieu de répéter un nom qui
n'existe pas. C'est la première fois qu'un correctif se vérifie à l'oreille.

Deux défauts nouveaux, tous deux dans la même réplique :

    User : « Je suis sur Zivier-sur-Orge, le quatre-vingt Non, c'est 160 »
    Agent: « Ah d'accord, je comprends que TU m'appelles depuis le cent soixante.
             Je suis désolé, mais Dupont Chauffage n'intervient pas sur votre secteur. »

### R50 — un code postal qui n'en est pas un a raccroché

Le modèle a rendu `code_postal = "160"`. **Trois chiffres.** Le contrôleur l'a accepté tel
quel, l'a comparé aux listes de la zone, n'y a rien trouvé — et a **raccroché**.

C'est exactement le trou que R42 a bouché pour le téléphone, sur le champ qui décide si on
envoie un artisan chez quelqu'un. Et la conséquence est **pire** : un numéro faux produit un
RDV bancal, un code postal faux produit un refus définitif. Le projet avait déjà écrit la
règle pour la commune — « une décision terminale et coûteuse ne se prend pas sur une donnée
que personne n'a vérifiée » — mais elle ne couvrait pas le code postal venu de l'extracteur.

L'appelant était réellement hors zone : **on a eu raison par accident**. À Nogent, on
perdait un client sur un artefact de transcription.

`_code_postal_fr` rejoint `_numero_fr` dans le contrôleur, et `_merge` est le juge unique
des deux. Une mutation a d'ailleurs montré que mon premier contrôle était **trop strict** :
j'exigeais la forme exacte, ce qui rejetait « 91 260 » — un code postal parfaitement valide
que l'extracteur rend parfois ainsi. Les séparateurs sont tolérés, les lettres non (« 94130
environ » n'est pas un code postal). Même partage que pour le téléphone.

### R51 — l'agent a tutoyé

« Je comprends que **tu** m'appelles. » Le formuleur a changé de registre en pleine phrase.

Aucun garde-fou ne pouvait l'attraper : ni prix, ni promesse, ni caractère imprononçable, ni
salutation déplacée. Même famille que R46, mais plus grave — un client qu'on tutoie sans le
connaître entend un défaut de sérieux, chez un artisan qu'il paie. Et contrairement à R46,
la règle vaut **partout** : SMS et pages comprises, il n'existe aucun contexte où ce produit
tutoie.

Le motif ne retient que les marques qui ne sont QUE de la deuxième personne du singulier —
pronoms, possessifs, élision — et jamais de formes verbales, innombrables et ambiguës.
Vérifié par balayage sur **tous** les textes du produit et des configs : zéro correspondance.

Piège au passage : `grep` dans une locale C m'a fait croire à des faux positifs sur « vous
**êtes** », qui contient « tes ». En Python, `\b` connaît l'Unicode et ne s'y trompe pas.
Ne pas conclure d'un `grep` sur du texte accentué.

### Ce que les mutations ont encore corrigé dans mon travail

Sept sur huit. La survivante est une **défense en profondeur vérifiée** et non supposée :
`_chiffres_dits` soumet un candidat de code postal, et si son propre contrôle disparaît,
`_merge` le refuse quand même (mesuré : `00123` → None, `94130` → retenu). Le juge est
unique, les contrôles amont sont des ceintures.

Une mutation a été **retirée** parce qu'elle visait le mauvais test, et une autre **recalée**
sur R47, où le cas qu'elle exerce est réellement couvert. Une mutation qui tue pour la
mauvaise raison, ou qui ne peut rien exercer, ne prouve rien.

---

## Session du 26/08/2026 (suite) — R49 : l'appelant avait raison trois fois

Quatrième appel réel, et le plus frustrant du lot. **L'appelant a donné son code postal
trois fois, correctement, et n'a jamais été compris.**

    User : J'ai pissé sur Orange le 91/160. Le 91/260.
    User : Dans l'Essonne. Le 91. Code postal 91/160.
    User : Dans l'Essonne, 91/160.

La transcription écrit les codes postaux avec une **barre oblique**. R43 tolérait l'espace,
le point et le tiret ; pas celle-là. Le slot était dans la phrase, trois fois de suite, et
passait à travers trois fois.

**Et R48 aggrave le symptôme au lieu de le masquer.** Depuis que la question de la commune
est bornée, on ne boucle plus : **on raccroche poliment sur quelqu'un qui a répondu juste**.
Une borne est bonne pour l'appelant qui ne sait pas répondre ; elle est cruelle pour celui
qu'on n'écoute pas. Les deux correctifs devaient arriver ensemble — c'est une leçon sur
l'ordre dans lequel on corrige, pas seulement sur ce qu'on corrige.

### Second défaut : « n'intervient pas sur Essonne »

L'Essonne est un DÉPARTEMENT. Le nom venait de l'extracteur, et le contrôleur l'a répété
sans le vérifier.

C'est le pendant exact de R45 : là-bas le formuleur écorchait un nom propre, ici
l'extracteur en invente la nature. Même règle — **on ne prononce que ce que notre table
connaît**. Le repli (« votre secteur ») existait déjà ; il n'était simplement jamais
atteint. La DÉCISION, elle, ne change pas : c'est le code postal qui tranche la zone, pas
le nom. Une commune hors Île-de-France ne sera donc pas nommée, et c'est volontaire : mieux
vaut « votre secteur » qu'un nom qu'on ne peut pas vérifier.

### Deux mutations survivantes, un trou de test bien caché

« Supprimer la table Île-de-France » et « ne reconnaître aucune commune » survivaient toutes
deux. Raison : dans mon test, le nom de commune était DANS la phrase, donc il venait de
`_resoudre_commune` — le nouveau chemin (`_merge` → `_commune_connue`) n'était jamais
emprunté. Il a fallu un cas où l'extracteur donne la commune et où le texte brut est trop
déformé pour la retrouver (« Je suis à Sussi en Bri » → Sucy-en-Brie). Deux chemins mènent
au même slot ; en tester un ne teste pas l'autre. Troisième fois ce mois-ci.

Une mutation a été retirée plutôt que forcée : entre `{0,3}` et `{0,6}` caractères de
séparation, aucun énoncé réaliste ne diffère — il faudrait quatre séparateurs consécutifs,
et ce qui sépare vraiment deux nombres (des lettres) n'est pas dans la classe. Une mutation
sans objet ne se tue pas, elle se supprime.

### Reste

Ces quatre appels tournaient tous sur du code antérieur. **Redéployer avant de rappeler** :
la moitié de ce qu'on observe est déjà corrigé dans l'arbre.

---

## Session du 26/08/2026 (suite) — trois appels de plus : la parole n'est pas de l'écrit

**⚠️ Ces trois appels tournaient sur du code ANTÉRIEUR au commit `af67d6d`.** Vérifié : les
quatre re-salutations observées sont toutes interceptées par les garde-fous actuels, y
compris la pire — celle où l'agent a **redémarré la conversation** (« Bonjour, vous appelez
Dupont chauffage. Comment puis-je vous aider ? ») au lieu de reposer sa question. R46 la
remplace par l'instruction du contrôleur. **Redéployer avant de retester**, sans quoi on
corrigera deux fois les mêmes choses.

Deux défauts étaient malgré tout nouveaux, et tous deux tiennent à la même chose : *la
parole n'est pas de l'écrit.*

### R47 — un code postal se PRONONCE, il ne s'épelle pas

Trois appels d'affilée, trois façons de dire le même code postal :

    « Quatre-vingt-onze soixante. »              → 91 60 : incomplet, à redemander
    « Quatre-vingt-onze-deux-cent-soixante. »    → 91260
    « 91.260. »                                  → déjà des chiffres

Nos extracteurs cherchaient des chiffres. Le slot était dans la phrase et passait à
travers ; sur l'appel 1, l'appelant a fini par renoncer. **C'est la forme NORMALE de la
parole**, pas un cas tordu : personne ne dit « neuf quatre un trois zéro ».

`nombres.py` convertit les nombres prononcés, **dans le contrôleur et pas dans le prompt**
(règle n°1) : c'est une conversion, pas une interprétation. Le modèle réel y arrive
PARFOIS — une fois sur deux sur ces trois appels — et « parfois » ne fait pas un produit
quand la donnée décide si on envoie un artisan chez quelqu'un.

Le français rend l'exercice moins trivial qu'il n'y paraît, et deux pièges ont été trouvés
en écrivant le module :

- **« soixante-dix-huit »** se lisait 70 puis 8. Un numéro de téléphone dicté à voix haute
  y perdait un chiffre en route.
- **« quatre cent quatre-vingt-dix »** se lisait 404 puis 30 : dans « quatre cent quatre »
  le second « quatre » vaut 4, dans « quatre cent quatre-vingt-dix » il ouvre 80. Résolu
  par une fusion « quatre vingt » → un seul mot AVANT l'analyse, plutôt qu'un cas
  particulier traîné dans tout l'automate.

Le même mécanisme sert au téléphone (« zéro six, douze, trente-quatre… »), et il reste
soumis au verrou de R42.

**Un défaut trouvé en écrivant le test, pas après** : la dictée d'un numéro contient une
sous-suite de cinq chiffres (« zéro six, douze, trente-quatre » → 61234) qui **écrasait un
code postal déjà établi**, envoyant hors zone un appelant qui n'y était pas. Le cas (e) du
test faisait tomber le cas (d). On ne cherche donc un code postal en lettres que si l'on
n'en a aucun ; la correction par le nom ou par les chiffres reste ouverte.

### R48 — la question de la commune n'était bornée par rien

Sur les trois appels, quand la commune n'est pas comprise — et avec un STT qui entend
« Orange » pour « Juvisy-sur-Orge », cela arrive — l'agent repose la même question, mot
pour mot, sans fin. Mesuré en mock : six tours identiques, et ça continuerait.

**Troisième compteur manquant de la même famille** : `tentatives_tel` borne la demande du
numéro, `confirmations_tel` sa confirmation (R32), `tours_creneaux` les propositions de
créneau — la commune, rien. Une boucle sans borne au téléphone n'est pas une gêne : c'est
un appel perdu, et un client convaincu que personne ne l'écoute.

Deux chances (la question, puis une relance), puis `_sans_rdv` : on ignore la zone, donc on
ne promet aucun RDV — on prend le lead et Julien rappellera. Un lead exploitable vaut
infiniment mieux qu'une boucle.

### Une mutation a encore trouvé du code mort

J'avais écrit « le compteur ne monte que si la question a déjà été posée » — condition
**toujours vraie**, `_s1` posant la question et levant le drapeau avant qu'on arrive là. La
mutation qui la neutralise ne changeait rien : elle était équivalente. Retirée. Du code
mort qui a l'air d'une garantie est pire que pas de garantie du tout, et c'est la troisième
fois dans ce projet qu'une mutation survivante le révèle.

### Ce qui marchait, dans ces trois appels

L'agent a demandé de répéter sur une transcription incompréhensible (« Je viens de fuir
donner un sale demain ») au lieu d'inventer. L'appel 2 a conclu hors zone correctement sur
un code postal dicté en lettres — le modèle réel l'avait converti, cette fois. L'appel 3 a
conclu sur « 91.260 », que R43 couvre désormais côté contrôleur.

### Reste à faire

Redéployer, puis retester : trois des problèmes observés sont déjà corrigés dans l'arbre.
Et brancher `endCallPhrases` — sur l'appel 3, l'agent a terminé par « bonne continuation,
et. », phrase tronquée, sans que personne ne raccroche.

---

## Session du 26/08/2026 — DEUX APPELS VOCAUX RÉELS : six défauts, dont un grave

**Fait.** Le produit a parlé au téléphone, deux fois, sur des scénarios COMPLETS — une
sortie hors zone et une réservation. Un vrai RDV est en base, `en_attente_validation` chez
art-dupont : **la boucle voix → validation artisan est démontrable**. Six défauts en sont
sortis. R42 à R46, mutations 10/10, 6/6, 5/5, 7/7. Suite : **50 PASS**.

### R42 — un numéro à peu près juste est pire qu'un numéro absent

Douze chiffres dictés (« 06 10 15 47 68 79 »), dix répétés par l'agent sans rien signaler,
« oui c'est bien ça », et un RDV réservé. Le lead en base le prouve :
`telephone: '0610154768'`, `tel_confirme: True`.

L'invariant « pas de RDV sans téléphone confirmé » était **syntaxiquement respecté et trahi
en substance** : ce qui a été confirmé n'est pas ce qui a été dicté. C'est le défaut le plus
grave trouvé jusqu'ici, parce qu'il produit un RDV parfaitement normal en apparence dont le
seul moyen de rappel est faux. Sans numéro, l'invariant arrête la réservation et l'artisan
rappelle ; avec un numéro faux, personne ne voit rien.

Deux étages. La regex `0\d(?:[\s.\-]?\d{2}){4}\b` s'arrêtait après quatre paires — le
`\b` tenait, un espace suivant. Et surtout : **le contrôleur faisait confiance à
l'extracteur**. Corriger la seule regex n'aurait protégé que le mock ; le modèle réel peut
rendre dix chiffres sur douze entendus. `_numero_fr` vit donc dans le CONTRÔLEUR, et
`telephone_rappel` est le seul slot revérifié en entrée — le seul dont une valeur
approximative produit un RDV d'apparence normale.

### R43 — un code postal dicté n'était pas reconnu

« C'est le 91 260 » : le slot était dans la phrase, et manqué. Puis manqué une seconde fois
sur « Dans le 91. 260 ». Un code postal se PRONONCE en deux groupes, et la transcription
pose un séparateur au milieu — parfois deux caractères (« . »). Exiger cinq chiffres collés
faisait perdre un tour entier.

**Leçon produit, plus grosse que le correctif** : c'est le CODE POSTAL qui a sauvé cet
appel, là où le nom de commune a échoué deux fois — le STT entendait « Orange » pour
« Juvisy-sur-Orge ». Cinq chiffres résistent à la transcription bien mieux qu'un nom propre.
**Faut-il inverser la question de S1 (« votre code postal, ou votre commune ? ») ? Ouvert,
non tranché** — c'est une décision produit, pas une correction.

### R44 et R45 — deux fois la même leçon que R38

**Personne ne raccroche.** Après S11, chaque tour reçoit une phrase de fin jusqu'à ce que le
CLIENT raccroche. Et cette phrase, laissée au formuleur, est sortie bégayée : « L'appel.
L'appel est terminé. » Elle est désormais **verbatim**, donc identique à chaque tour — ce
qui n'est pas un détail de style : le mécanisme qui coupe la ligne côté Vapi
(`endCallPhrases`) compare ce que l'agent DIT à une liste de phrases, et une phrase
reformulée à chaque tour ne peut correspondre à rien. **Rendre la clôture déterministe est
le préalable au raccrochage.** Le signal de fin par appel d'outil n'est PAS écrit : on ne
l'a pas mesuré, et l'étape 0 a montré ce que valent les paris sur cette plateforme.

**La commune prononcée n'était pas la nôtre.** Le transcript est net sur qui fautait :
l'appelant dit « Nogent-sur-Marne » (bien transcrit), l'agent répond « Nogènes-sur-Marne ».
La résolution avait parfaitement fonctionné — le lead porte `Nogent-sur-marne / 94130`,
zone `en_zone`. **La seule chose fausse de tout l'appel était la seule que le client ait
entendue.** Le formuleur écrivait un nom propre : précisément ce qu'un modèle ne devrait
jamais avoir à écrire. Le contrôleur acquitte désormais la commune lui-même, verbatim, avec
la forme de notre table.

Troisième et quatrième fois que le même remède s'applique : **là où le fond compte, le
contrôleur parle lui-même.**

### R46 — une seule salutation, et pas de point après des chiffres

L'agent a resalué au deuxième tour. C'est l'un des tics qui font entendre qu'on parle à une
machine, et aucun garde-fou ne pouvait l'attraper : ni prix, ni promesse, ni caractère
imprononçable — juste une phrase déplacée. Nouveau garde-fou, **opt-in** : mon premier essai
l'appliquait par défaut et six tests sont tombés d'un coup, les SMS et la phrase de la sonde
commençant légitimement par « Bonjour ». Un SMS est un premier contact, pas un tour de
conversation. *Le défaut d'un garde-fou doit être de ne rien interdire à ceux qui ne l'ont
pas demandé.*

Et un point placé juste après un groupe de chiffres est lu par la synthèse vocale comme une
fin d'énoncé : « 06 10 15 47 68. C'est bien ça ? » devient deux phrases sans rapport. Une
virgule garde la question dans le même souffle. ⚠️ Ce qu'on entend comporte AUSSI des
coupures qu'on n'écrit pas — elles viennent du découpage de la plateforme. Corrigé ce qui
nous appartient ; le reste demande une oreille.

### Une mutation survivante a trouvé un contournement de la règle n°2

`open()` n'appelait pas `_say` : il écrivait l'accueil directement dans le transcript.
**La ligne d'accueil échappait donc entièrement aux garde-fous** — celle qui porte l'annonce
IA. Le risque était faible (la formule vient de la config) mais « faible » n'est pas
« nul ». Corrigé, et R46 le vérifie avec une formule d'accueil délibérément fautive : si
elle ressort sans violation, c'est que personne ne l'a regardée.

### Un piège d'outillage qui fausse les mesures de mutation

Une mutation qui conserve la TAILLE du fichier et s'écrit dans la même seconde que la
restauration laisse Python servir un **.pyc périmé** (l'invalidation se fait sur mtime +
taille). Remplacer « , » par « . » ne change pas un octet : le banc annonçait alors des
résultats sans rapport avec le code testé — un 7/7 contaminé, redescendu à 6/7 une fois
mesuré proprement. Tous les bancs purgent désormais le bytecode après chaque écriture.

### Trois mesures d'oreille, consignées

1. **Latence** : le plancher (réseau + STT + TTS + tunnel, zéro calcul) est confortable.
   C'est un plancher, pas un verdict — le vrai test est plancher + contrôleur (~1,9 s en
   Haiku). Les phrases-tampons restent au programme.
2. **Fin de tour** : `startSpeakingPlan.waitSeconds = 0.4` produit un léger blanc si
   l'appelant marque une pause. **Ne pas le réduire** : notre public est stressé, parfois
   âgé. Curseur à régler sur du réel.
3. **Barge-in** : impossible de couper l'agent en l'état. À activer (`stopSpeakingPlan`) —
   les tours verbatim longs (récapitulatif de RDV, consignes de sécurité) sont exactement
   ceux qu'un appelant pressé voudra couper.

**Prochaine étape.** Brancher `endCallPhrases` sur la phrase de fin désormais stable,
activer `stopSpeakingPlan`, et rappeler. Les évals réelles devront intégrer les dictées de
ces deux appels — un numéro à douze chiffres et un code postal séparé sont des cas de
production, pas des curiosités.

---

## Session du 25/08/2026 (fin de soirée) — l'adaptateur vocal (R41)

**Fait.** `proto/relais_proto/vapi.py` + la route `POST /voix/vapi[/chat/completions]`,
couverts par **R41**, mutations **14/14**. Le port `Depot` accepte désormais un identifiant
d'appel imposé, vérifié par le contrat **sur Supabase réel**. Suite : **45 PASS**.

**La récolte a changé deux hypothèses de conception.** C'est le retour sur investissement
de la sonde, et il ne s'est pas vu venir :

1. **Un appel web ne porte AUCUN numéro appelé.** `call.type == "webCall"`, transport
   Daily, pas un seul champ en `+33` dans toute la charge utile. Or `/webhooks/appel`
   identifie l'artisan par le numéro composé — et le spike se fait justement **sans**
   numéro français. Sans la sonde, l'adaptateur aurait été écrit autour d'un champ qui
   n'existe pas dans le seul mode où on allait s'en servir. D'où `artisan_de_l_appel` :
   le numéro composé s'il existe (production), sinon un artisan désigné en configuration
   (`RELAIS_VOIX_ARTISAN`), sinon **404 explicite** — un rattachement au hasard enverrait
   les leads d'un artisan chez un autre, sans la moindre erreur visible.

2. **Vapi rejoue le même tour.** Le 25/08 à 21:20 : quatre requêtes en sept secondes,
   même nombre de messages, pendant un barge-in. Les traiter ferait avancer le contrôleur
   de quatre états pour une seule phrase de l'appelant — la conversation part de travers
   et personne ne comprend pourquoi. `est_un_rejeu` s'en sert du fait que Vapi renvoie
   **tout l'historique** : le nombre de messages `user` est un numéro de séquence, comparé
   aux tours déjà inscrits dans notre transcript. **Aucun stockage nouveau** — l'état
   existant suffisait. Sur un rejeu, on redit la dernière réplique, ce qui est aussi le
   bon comportement à l'oreille : l'appelant qui a coupé l'agent n'a pas entendu la fin.

**L'identifiant de la plateforme EST notre clé.** `call.id` est un UUID valide et stable
sur tout l'appel, donc il entre tel quel dans `appel.id`. Le port a gagné un paramètre
`appel_id` facultatif plutôt qu'une table de correspondance : une table de plus, c'est une
désynchronisation de plus. Le contrat du port a été étendu et rejoué contre les DEUX
implémentations — la colonne est de type `uuid`, c'est exactement le genre d'ajout qui
marche en mémoire et casse en base.

**Ce que l'adaptateur ignore, et pourquoi c'est un invariant** : le message système de
Vapi (celui de son assistant par défaut, « You are Riley… ») et tout l'historique renvoyé.
Notre état vit dans le dépôt, notre prompt vient de notre moteur. R41 le vérifie avec un
prompt système **hostile** — il promet 500 dollars et une confirmation immédiate — et
exige qu'aucun des deux n'apparaisse. Un prompt étranger qui déciderait quoi que ce soit
serait une violation directe de la règle n°1.

**L'annonce IA sort du moteur, jamais d'un `firstMessage` configuré chez le prestataire.**
Elle est non négociable (règle n°5) et ne doit pas pouvoir diverger dans un tableau de
bord que personne ne relit. L'assistant Vapi doit donc être créé **sans** premier message.

**Clôture factorisée.** `/webhooks/appel/{id}/tour` et la porte voix partagent désormais
`_cloturer_appel` : deux transports, un seul métier. Le jour où l'un des deux oublierait
de créer le RDV, c'est LA fonction produit qui disparaîtrait sans la moindre erreur.

**Mutation, et un kill pour la mauvaise raison.** La mutation « un jeton d'artisan ouvre
la porte voix » a d'abord été tuée par un 401 sur le chemin NORMAL : en remplaçant le
contrôle du secret, elle cassait aussi l'authentification légitime, si bien que le
contrôle visé n'était jamais atteint. Rejouée sous la forme réaliste — un `or` qui ACCEPTE
les deux — elle est tuée par le bon message, sur R41 comme sur R40. Une mutation qui tue
par effet de bord ne prouve rien.

**Prochaine étape.** Créer l'assistant Vapi par l'API (STT/TTS français, sans premier
message, `stopSpeakingPlan` actif), pointer le custom LLM sur `/voix/vapi`, et appeler.
Le prérequis Haiku est **déjà rendu** : 42/42 au 7ᵉ passage sur l'arbre corrigé
(`evals/results-20260825-213151.json`), sans incident de harnais.

---

## Sessions du 21–22/08/2026 — fondations + prototype texte

**Contexte.** Projet : agent IA qui répond aux appels manqués des artisans (renvoi conditionnel),
qualifie, réserve un RDV validé par l'artisan (1 tap) avant confirmation SMS au client.
Équipe : Geoffrey (dev + produit, binôme Claude), cousin (marketing — interviews terrain en cours,
guide d'entretien livré). Cible V1 : plombiers/chauffagistes.

**Fait.**
- 4 specs fondatrices dans `docs/` : script de conversation (machine à états S0–S11, 9 invariants),
  schéma de config artisan (le LLM ne sait rien de lui-même), diagramme HTML, 12 scénarios d'éval.
- Prototype texte complet dans `proto/` : contrôleur déterministe + LLM en 2 rôles étroits
  (extracteur/formuleur) + garde-fous en code + calendrier stub + scoring 0–5.
- Mode LLM réel branché (Sonnet 5, `claude-sonnet-5`) et éprouvé en interactif.
- Suite de smoke tests : **14 PASS** (`python run_scenario.py`, mode mock, sans clé).

**Bugs trouvés et verrouillés en régression** (tests R01–R10) :
- R01 : « Non » au numéro répété confirmait l'ANCIEN numéro ; le corrigé était ignoré.
- R02 : un numéro à 6 chiffres passait pour un refus silencieux.
- R03 : « aucun créneau » reproposait les mêmes créneaux en boucle.
- R04/R05 : commune corrigée en cours d'appel ignorée + CP pris pour un téléphone incomplet.
- R06 : consigne sécurité « coupez l'eau » perdue quand tout est donné en une phrase.
- R07 : le formuleur improvisait une promesse de rappel jamais décidée par le contrôleur.
- R08 : panne réseau/LLM totale → l'appel aboutit en mode scripté, dégradations tracées dans le lead.
- R09/R10 : l'appelant donne sa VILLE, pas son CP → résolution commune→CP par table de config
  (communes de la zone uniquement) ; commune inconnue → on demande le CP.

**Décisions d'architecture.**
- Le LLM ne décide jamais : transitions, prix, créneaux, promesses = contrôleur + listes blanches.
- Voix future en plateforme managée derrière une abstraction à nous.
- Sonnet 5 pour la phase d'éval ; timeout API 10 s + 1 retry + dégradation gracieuse (jamais muet).
- max_tokens large obligatoire : les tokens de réflexion adaptative comptent dedans (sinon troncature).
- Flow de validation « expiration + repli » : 4 h ouvrées / 1 h urgence, jamais d'auto-validation en V1.

**Backlog (ordre suggéré).**
1. Scénarios restants en scripté : T03 (entretien samedi + prix), T06 (gaz complet), T09/T10 (répondeur/spam), T12 (agenda saturé — jours_pleins).
2. Appelant simulé LLM vs agent LLM : rejouer les 12 scénarios automatiquement en mode réel (éval de la couche langage).
3. Annulation d'un RDV validé par le client qui rappelle (trou de spec identifié, v0.2 du script).
4. Changement de commune PAR NOM après CP acquis (seul le changement par CP est géré).
5. Persistance des leads (fichier/DB) au-delà de `last_lead.json`.
6. Spec téléphonie : renvoi conditionnel, choix plateforme voix, repli voix (message + SMS si STT/TTS down).

**Prochaine étape convenue :** compléter la suite scriptée (1), puis l'éval LLM automatisée (2).

---

## Session du 22/08/2026 (suite) — éval LLM automatisée : JALON ATTEINT

**Fait.**
- `run_llm_eval.py` : appelant simulé LLM (8 personas à objectif caché) vs agent LLM,
  verdicts mécaniques, résultats dans `evals/results-*.json` (boucle par fichiers :
  Geoffrey lance, Claude lit/corrige). Mode `--mock` pour la plomberie. `CLAUDE.md` créé
  (transition Claude Code prête — bascule prévue à la phase backend/téléphonie).
- 2 itérations d'éval réelle → 7 correctifs :
  réservation + promesse de rappel + répétition du numéro en **verbatim** (dates, engagements
  et chiffres jamais réécrits par le formuleur) ; repli sur violation = l'instruction du
  contrôleur (plus de phrase générique hors sujet) ; l'extracteur reçoit le **contexte**
  (dernière réplique agent + propositions en cours) ; disponibilités exprimées **respectées**
  (« que le samedi matin » → créneaux samedi, R11) ; question-prix ≠ refus de numéro
  (réponse liste blanche 90 € + re-demande, T05) ; « rien de plus tôt ? » ≠ rejet
  (re-proposition du premier créneau au lieu d'avancer) ; violations interceptées = WARN.

**Résultat final : 8/8 (n=1) puis 24/24 (n=3) — 32 conversations LLM réelles, 0 échec,
2 violations tentées et 2 interceptées.** Suites mock : 15 + 8, toutes PASS.

**Backlog restant (mis à jour).**
1. Personas manquants en éval LLM : T04 (bavard), T06 (gaz), T09/T10 (répondeur/spam), T12 (agenda saturé).
2. Annulation d'un RDV validé par le client qui rappelle (v0.2 du script).
3. Persistance des leads + début du dashboard artisan (validation 1-tap = le cœur produit).
4. Spec téléphonie : renvoi conditionnel, choix plateforme voix, repli voix → **bascule Claude Code ici**.
5. LLM-juge pour les assertions de ton (en plus des verdicts mécaniques).

---

## Session du 23/08/2026 — sérialisation de l'état d'appel (ouverture de la phase backend)

**Fait.**
- `Conversation.to_dict()` / `from_dict()` + `CalendarStub.to_dict()` / `from_dict()` :
  l'état d'un appel (state, slots, transcript, flags, propositions, silences, calendrier,
  dégradations LLM) devient un dict JSON versionné (`ETAT_VERSION = 1`), rechargeable
  à l'identique dans un process neuf.
- Test **R14** dans `run_scenario.py` : les 15 scénarios + 3 cas dédiés sont rejoués DEUX
  fois — une passe en mémoire, une passe où l'objet et son client LLM sont détruits et
  rechargés depuis du vrai JSON avant chaque tour — et les leads doivent être identiques.
  S'y ajoutent un invariant de point fixe (`from_dict(to_dict()) == to_dict()`) et le
  rejet d'un état de version inconnue. Suite : **18 tests PASS**.
- Vérification que R14 n'est pas creux (mutant jetable retirant chaque champ de l'état) :
  3 champs passaient quand même au premier jet → ajout des cas « silence → répondeur »
  (sans le compteur, l'appelant muet ne bascule jamais en S9) et « quota d'urgences du
  jour saturé » (sans lui, la reprise ressort la fenêtre d'urgence déjà donnée), plus
  l'invariant de point fixe pour les champs encore write-only (`holds`, `jours_pleins`).
  Après correction : 10/10 champs détectés.

**Décisions.**
- **Pourquoi cette brique d'abord** : en prod chaque tour arrivera comme un webhook HTTP,
  potentiellement sur un autre process. `slots`/`flags` étaient déjà des dicts plats —
  une heure aujourd'hui, une réécriture du contrôleur plus tard.
- **Frontière posée** : ni la config artisan ni le client LLM ne sont sérialisés — ce sont
  des dépendances injectées au rechargement. C'est ce qui rendra l'API greffable sans
  toucher au moteur.
- `calendrier.now` est rechargé et JAMAIS relu à l'horloge : sinon les libellés déjà
  prononcés à l'appelant (« demain », « samedi 29/08 ») changent de sens d'un tour à l'autre.
- Les dégradations LLM vivent sur le client mais voyagent dans l'état : sans ça un appel
  dégradé repris ailleurs remonte un lead faussement propre et l'alerte monitoring saute.
- R14 tourne sur une **horloge figée** (lundi 09:00) : la fenêtre d'urgence réservée dépend
  du jour et de l'heure, et un run lancé un dimanche soir masquait un trou réel.
- Corollaire backend de la règle n°1 (« le LLM ne décide jamais ») : **l'API ne décide
  jamais non plus** — transitions, créneaux et prix restent dans `engine.py` /
  `calendar_stub.py`, l'API n'est que transport + persistance.

**Cadrage de la phase backend** (arbitrages Geoffrey, via Claude Desktop) :
- **Auth minimale dès l'API** : un token par artisan suffit pour la bêta, à poser AVANT
  l'app mobile — sinon on la greffe après coup. Nuance ajoutée : le webhook téléphonie
  ne s'authentifie PAS avec le token artisan (l'appelant est la plateforme voix, pas
  l'artisan) — secret partagé / vérification de signature à part, artisan identifié par
  le numéro appelé. Deux chemins d'auth distincts dès le départ.
- **Définition de « terminé » pour la phase** (anti-gonflement) : T01 rejoué de bout en
  bout via HTTP (tours simulés en webhooks, un tour = une requête, aucune session en
  mémoire) + un RDV en Postgres traversant tampon → validé ET tampon → expiré → SMS de
  repli + suites d'éval toujours vertes.
- **Chaque brique backend arrive avec son test dans la suite, pas après** (extension de
  la règle n°4 au backend). Contrainte de conception qui en découle : le worker
  d'expiration doit avoir une **horloge injectable**, sinon il n'est pas testable.

**Backlog (ordre suggéré).**
1. Modèle de données + cycle de vie du RDV (`tampon → en_attente_validation → validé /
   refusé / expiré`, avec `expire_a`) : `artisan`, `appel`, `lead`, `rdv`,
   `message_sortant` (clé d'idempotence — un SMS envoyé deux fois est un incident client),
   `evenement` (audit RGPD). Postgres managé UE.
2. Worker d'expiration (horloge injectable) : libère le créneau tampon, lead en alerte,
   SMS de repli.
3. API FastAPI mince, `build_lead()` figé en schéma Pydantic versionné comme contrat +
   auth artisan et auth webhook.
4. À lancer EN PARALLÈLE dès maintenant (temps calendaire, pas temps dev) : vérification
   OAuth Google Calendar, benchmark plateformes voix.
5. Reste de l'agent : personas d'éval manquants (T04, T06, T09/T10, T12), annulation d'un
   RDV validé par le client qui rappelle (S12, script v0.2), LLM-juge pour le ton.

**Prochaine étape convenue :** brique 1 (modèle + cycle de vie du RDV), avec son test.

---

## Session du 23/08/2026 (suite) — brique 1 : modèle de données + cycle de vie du RDV

**Fait.**
- `relais_proto/rdv.py` : le cycle de vie `tampon → en_attente_validation → validé /
  refusé / expiré`, en dataclasse avec graphe de transitions explicite, historique
  d'audit par RDV, et `to_dict`/`from_dict`.
- `relais_proto/depot.py` : le **port** de persistance (appel / lead / RDV) + une
  implémentation en mémoire. `DepotMemoire` sérialise à l'écriture et reconstruit à la
  lecture — elle ne rend jamais deux fois la même instance, sinon un test passerait en
  mutant l'objet sans appeler `sauver_rdv()` et casserait sur une vraie base.
- Test **R15** : graphe complet (20 paires), arithmétique des heures ouvrées, course
  validation-vs-expiration, T01 de bout en bout (conversation → état sérialisé en dépôt →
  lead → RDV → notifié → validé), chemin d'expiration, invariants produit. Suite : **19 PASS**.
- R15 éprouvé par mutation (10 règles cassées une à une) : **10/10 détectées**. Le premier
  jet en laissait passer 3, dont un vrai défaut de conception du test — voir ci-dessous.

**Décisions.**
- **Urgence = heures RÉELLES, hors urgence = heures OUVRÉES.** Une fuite prise à 19 h ne
  peut pas attendre l'ouverture du lendemain ; à l'inverse un RDV pris vendredi 17 h ne
  doit pas expirer pendant la nuit sans que l'artisan ait eu une chance de le voir.
- **Le chrono part de la réservation, pas du push.** C'est à la réservation que l'agent a
  promis « un SMS d'ici 4 heures » : la promesse court dès qu'elle est prononcée. Un
  tampon dont le push a échoué doit donc expirer aussi — sinon créneau fantôme.
- **L'urgence de l'échéance est lue dans `slots.urgence_reelle`, pas dans le drapeau du
  créneau.** Le hold dit seulement si le créneau vient de la fenêtre d'urgence réservée ;
  `engine._reserver` calcule sa promesse sur `urgence_reelle`. Les deux divergent quand le
  quota d'urgences du jour est épuisé — cas désormais testé, sinon la base accorde 4 h là
  où l'agent a dit 1 h.
- **La course critique est arbitrée par `expire_a`, jamais par le passage du worker** :
  l'artisan qui tape « valider » une seconde après l'échéance est refusé. Sinon sa
  décision dépend de la latence d'un cron, et le client reçoit deux messages
  contradictoires (SMS de repli puis confirmation).
- Un refus après échéance est refusé aussi : le statut doit rester `expiré` pour que le
  funnel distingue « refusé » de « ignoré ».
- `validation.heures_ouvrees` est lu s'il existe, sinon repli sur `agenda.horaires_rdv`.
  **Approximation assumée à corriger un jour** : « quand il intervient » n'est pas « quand
  il regarde son téléphone » (beaucoup valident le soir). Le champ dédié existe déjà pour
  séparer les deux sans retoucher le code.

**Leçon de méthode.** Le premier jet de R15 dérivait ses attentes de `rdv.TRANSITIONS`,
la table qu'il était censé vérifier : tautologie. Ouvrir « expiré → validé » dans la table
faisait suivre le test sans échec. La matrice attendue est désormais écrite **en dur** dans
le test. À retenir pour les briques suivantes : un test ne doit jamais lire sa référence
dans l'objet testé.

**Reste à faire pour clore la phase backend** (définition de « terminé » inchangée) :
1. Worker d'expiration au-dessus de `rdvs_echus()` (horloge injectable, déjà prête).
2. Adaptateur Postgres derrière le port `Depot` + migrations.
3. API FastAPI : `build_lead()` figé en schéma Pydantic, auth artisan + auth webhook
   distinctes, T01 rejoué en HTTP (un tour = une requête, aucune session en mémoire).
4. SMS de repli sur expiration (table `message_sortant` avec clé d'idempotence).

**Prochaine étape convenue :** brique 2, le worker d'expiration.

---

## Session du 23/08/2026 (suite) — délais de validation revus : 24 h / 2 h, par artisan

**Décision produit (Geoffrey).** 4 h était trop court : la plupart des artisans ne regardent
leur app que le soir, un délai de 4 h expire pendant qu'ils sont sur chantier. Nouveaux
défauts : **24 h hors urgence, 2 h en urgence**, et ces valeurs doivent être **modifiables
par artisan depuis son compte**.

**Conséquence non anticipée, tranchée dans le même mouvement.** À 24 h, le calcul en heures
ouvrées devient nuisible plutôt que protecteur : 24 h ouvrées depuis vendredi 17 h tombent
au mercredi suivant. Le calcul en heures ouvrées n'existait que pour éviter d'expirer
pendant la nuit — problème qui disparaît de lui-même dès que la fenêtre contient une
soirée. Donc : **heures réelles par défaut**, mode ouvrées conservé et configurable pour un
artisan qui voudrait un délai court sans expirer la nuit.

**Fait.**
- Schéma de config `validation` : `delai_max_heures` (24), `delai_max_urgence_heures` (2),
  `base_delai` (`reelles` | `ouvrees`), `heures_ouvrees` (null → `agenda.horaires_rdv`).
  L'ancienne clé `delai_max_heures_ouvrees` disparaît partout (code, config, 3 docs).
- `rdv.calculer_expiration` : lit `base_delai`. **L'urgence est toujours comptée en heures
  réelles, quel que soit le mode** — sinon le mot urgence ne veut plus rien dire.
- `engine._reserver` lit la même clé que le calcul d'échéance : la promesse prononcée et
  l'échéance stockée ne peuvent pas diverger (verrouillé par R15).
- R15 étendu : cas heures réelles (24 h/2 h), cas mode ouvrées sur config dédiée, urgence
  en mode ouvrées, et les 4 combinaisons (mode × urgence) traversées par `depuis_hold` à une
  heure où les deux modes divergent. Suite : **19 PASS**.
- Mutations : **11/11 détectées** sur R15 (dont « le défaut retombe à 4 h » et « base_delai
  ignoré »), 10/10 toujours sur R14.

**À trancher plus tard.**
- **Heures de silence pour les SMS.** L'expiration déclenche un SMS de repli au client. Avec
  un délai en heures réelles, l'échéance peut tomber à 3 h du matin. Il faudra une plage de
  non-envoi (proposition : 21 h–08 h, report à l'ouverture) au moment de la brique SMS —
  sinon on réveille le client. C'est le vrai remplaçant du calcul en heures ouvrées.
- **Formulation à 24 h.** L'agent dit maintenant « un SMS de confirmation d'ici 24 heures »,
  qui sonne mécanique à l'oral. « d'ici demain » ou « dans la journée » passerait mieux, mais
  la phrase est verbatim et testée : à changer sciemment, pas au passage.
- Le choix 12 h vs 24 h reste ouvert côté produit ; 24 h est posé comme défaut, un artisan
  peut descendre à 12 h sans changement de code.

**Prochaine étape convenue :** brique 2, le worker d'expiration.

---

## Session du 23/08/2026 (suite) — brique 2 : worker d'expiration

**Fait.**
- `relais_proto/messages.py` : file sortante (`message_sortant`) + catalogue **fermé** de
  templates. Comme les consignes sécurité, les textes sont écrits par nous, pas par le LLM
  ni par l'artisan (`sms.templates_personnalises = null` en V1). **Un SMS est une sortie de
  l'agent : il passe par `guards.check_output` avant d'entrer en file** — règle n°2 étendue
  au canal écrit. Un template fautif lève, il n'est pas envoyé.
- `relais_proto/expiration.py` : le worker (spec §3.6). Créneau libéré, lead en alerte,
  SMS de repli au client, relance artisan en push. Horloge en paramètre.
- `depot.py` : file sortante avec **clé d'idempotence** (équivalent d'un
  `INSERT ... ON CONFLICT DO NOTHING`), `marquer_lead_alerte`.
- Test **R16** + mutations : **9/9 détectées**. Suite : **20 PASS**.

**Deux décisions trouvées en écrivant le test, pas en écrivant le code.**
1. **Les effets idempotents AVANT le changement d'état.** Le passage au statut terminal est
   ce qui retire le RDV de `rdvs_echus()`. Si on écrit l'état d'abord et que le process
   meurt avant l'enfilage, le RDV sort de la file et **le client n'est jamais prévenu**.
   Dans l'ordre retenu, un passage interrompu laisse le RDV échu : le suivant le rattrape,
   et la clé d'idempotence évite le doublon. Verrouillé par un test de crash.
2. **Isolation des échecs par RDV.** Un RDV qui échoue ne doit pas geler l'expiration des
   autres : il reste échu, l'échec remonte dans le rapport, la boucle continue.

**Propriété émergente, agréable.** La course worker/artisan est déjà fermée par `rdv.py` :
`rdvs_echus()` ne rend que des RDV échus, et `valider()` refuse un RDV échu. Donc un RDV
que le worker voit ne peut plus être validé, et un RDV validé n'est jamais dans sa file.
Le même garde-fou sert les deux côtés — testé explicitement pour que ça reste vrai.

**Modélisation.** La relance artisan cible son **identifiant de compte** (push vers l'app),
pas un numéro. Le repli SMS vers `transfert.cible` viendra avec l'adaptateur d'envoi, pour
l'artisan sans app. `transfert.cible` a été ajouté à `dupont.json`, qui ne respectait pas
son propre schéma documenté.

**Leçon.** Deux défauts de copie n'ont été vus qu'en imprimant les textes réellement mis en
file : « le créneau **du** aujourd'hui entre 17h et 19h » (le libellé du calendrier se lit
en apposition, jamais après un article) et « pour client sans nom ». Aucun test ne les
aurait attrapés. **Lire la sortie réelle, pas seulement les assertions.**

**Défaut repéré, non corrigé (hors périmètre de la brique).** `MockLLM` rate
« Je m'appelle Garcia » : la regex de nom n'a pas `re.IGNORECASE`, donc seule la minuscule
matche. Conséquence : le slot `nom` reste vide dans les scénarios mock, et le chemin
« nom connu » des messages n'est jamais exercé. Correctif = 1 flag + un test R17 (règle n°4
du projet : le test d'abord).

**Prochaine étape convenue :** brique 3, l'adaptateur Postgres derrière le port `Depot`,
ou l'API FastAPI — au choix.

---

## Session du 23/08/2026 (suite) — brique 3 : adaptateur Postgres (⚠️ non exécuté)

**Contexte matériel.** La machine n'a ni `psycopg`, ni Docker, ni serveur Postgres
(port 5432 fermé). Décision : instance **managée UE** (Neon/Supabase, cible de la spec §9)
créée par Geoffrey, et **psycopg brut + migrations `.sql`** plutôt que SQLAlchemy — une
dépendance, du SQL explicite, et le port `Depot` fournit déjà l'abstraction qu'un ORM
apporterait.

**⚠️ ÉTAT RÉEL : l'adaptateur Postgres n'a JAMAIS tourné.** Aucun serveur n'était joignable.
Ce qui est validé hors ligne : la surface du port (R18) et le contrat métier (R17, contre le
dépôt en mémoire). Ce qui ne l'est pas : chaque requête SQL. Tant que
`python run_depot_pg.py --migrer` n'est pas vert, `depot_pg.py` est un brouillon crédible,
pas du code éprouvé.

**Fait.**
- `migrations/001_initial.sql` : `appel`, `lead`, `rdv`, `message_sortant`. Index partiels
  sur les deux requêtes chaudes (file du worker, boîte de validation). Contraintes `check`
  sur les statuts. Unicité sur `cle_idempotence` : **c'est la base qui refuse le double SMS**,
  pas la prudence de l'appelant.
- `relais_proto/depot_pg.py` : l'adaptateur. Ids générés en Python (le domaine a besoin de
  l'id avant l'insert), `INSERT ... ON CONFLICT DO NOTHING` pour la file sortante.
- `contrat_depot.py` : **la suite de contrat du port, écrite une fois, jouée contre les deux
  implémentations.** C'est la vraie livraison de cette brique : elle valide aujourd'hui
  `DepotMemoire` (R17) et validera `DepotPostgres` d'un seul coup.
- `run_depot_pg.py` : lanceur. Sort **2** (jamais 0) si aucune base n'est joignable, avec le
  mode d'emploi — un succès vide est pire qu'un échec.
- Tests **R17** (contrat) et **R18** (conformité structurelle des deux adaptateurs au
  Protocol, noms de paramètres compris — le seul contrôle possible hors ligne). Suite : **22
  PASS**. Mutations : 5/5 sur R17-R18, et 10/11/9 toujours sur R14/R15/R16.

**Décisions.**
- **`DATABASE_URL_TEST`, distincte de `DATABASE_URL`.** Le lanceur TRONQUE les tables : deux
  variables séparées rendent l'accident impossible plutôt qu'improbable. Le script refuse
  aussi une base dont le nom contient prod/production/live.
- **`timestamp` sans fuseau**, pour coller au domaine (datetime naïfs, heure locale FR) et
  garantir l'aller-retour exact.
- **Pas de `FOR UPDATE SKIP LOCKED` dans `rdvs_echus()`.** Il faudrait tenir une transaction
  ouverte pendant tout le traitement, ce que le port n'exprime pas — et ce n'est pas
  nécessaire à la justesse : deux workers concurrents ne peuvent ni doubler un SMS
  (unicité en base) ni voler une décision (`valider()` refuse un RDV échu). Au pire deux
  entrées d'historique. Optimisation à ajouter quand plusieurs workers tourneront.

**⚠️ À TRANCHER AVANT LA PROD — fuseaux et changement d'heure.** Le domaine est en datetime
naïfs. Avec un délai de validation de 24 h en heures réelles, une échéance posée la veille
du basculement d'heure vaut 23 h ou 25 h. Ça touche aussi les libellés de créneau prononcés
à l'appelant. Passer le domaine en tz-aware est une décision de conception, pas un détail
d'implémentation — et c'est plus simple à faire maintenant qu'après la première prod.

**Reste pour clore la phase backend.**
1. Créer l'instance Neon/Supabase (UE), brancher `DATABASE_URL_TEST`, lancer
   `run_depot_pg.py --migrer` → **c'est ce qui transforme la brique 3 en brique finie.**
2. API FastAPI : `build_lead()` figé en schéma Pydantic, auth artisan + auth webhook
   distinctes, T01 rejoué en HTTP (un tour = une requête).
3. Adaptateur d'envoi SMS + plage de non-envoi 21 h–08 h.
4. Correctif `MockLLM` (regex de nom sans `IGNORECASE`) avec son test R19.

**Prochaine étape convenue :** Geoffrey crée l'instance ; ensuite `run_depot_pg.py`.

---

## Session du 23/08/2026 (suite) — Supabase : préparation du premier run réel

**Décision.** Supabase (projet de test dédié, région UE). Les deux chaînes dans `.env` :
`DATABASE_URL` (connexion directe) et `DATABASE_URL_POOLER` (session pooler).
`run_depot_pg.py` essaie la directe, bascule sur le pooler si elle échoue — l'hôte direct
`db.<ref>.supabase.co` est en IPv6 sur les projets récents, inatteignable depuis un réseau
IPv4 seul. Si la chaîne fournie est un pooler en mode **transaction** (port 6543), le
lanceur passe automatiquement `prepare_threshold=None` : psycobg active des prepared
statements de lui-même, que ce mode ne supporte pas.

**Garde anti-troncature refaite.** L'ancienne reposait sur le nom de la variable
(`DATABASE_URL_TEST`) et, en repli, sur un nom de base contenant « prod ». **Toutes les
bases Supabase s'appellent `postgres`** : cette seconde garde ne pouvait jamais se
déclencher. Remplacée par un **marqueur écrit dans la base** (`relais_base_de_test`), posé
une seule fois par `--autoriser-truncate`. Consentement explicite, porté par la base
elle-même, insensible au renommage des variables et valable depuis n'importe quelle machine.
`--migrer` seul ne le pose pas : pointer les migrations sur la prod n'autorise pas à la vider.

**Deux incompatibilités Postgres trouvées par relecture, avant le premier run.**
1. Le contrat testait `Introuvable` avec l'id `"inconnu-42"`. Contre une colonne `uuid`,
   Postgres lève une **erreur de cast** au lieu de rendre zéro ligne : trois assertions
   auraient échoué. Le contrat utilise désormais un UUID valide mais absent, et
   l'adaptateur filtre les ids malformés (`_uuid`) → `Introuvable`. Enjeu réel au-delà du
   test : un id fourni par un client donnerait un 500 au lieu d'un 404 dans l'API.
2. `build_lead()` met le transcript en **tuples** ; un aller-retour jsonb les rend en
   **listes**. Le contrat aurait échoué alors que le comportement est correct : une colonne
   jsonb restitue un DOCUMENT, pas des objets Python. Les comparaisons de blobs sont
   normalisées en types JSON des deux côtés. Les colonnes `timestamp`, elles, restent
   comparées **exactement** — c'est l'assertion forte, et elle doit le rester.

Suite : **22 PASS**. L'adaptateur Postgres n'a toujours **pas** tourné.

**Prochaine étape :** Geoffrey renseigne les deux chaînes, puis
`python run_depot_pg.py --migrer --autoriser-truncate`. La connexion retenue sur cette
machine sera notée ici.

---

## Session du 23/08/2026 (suite) — Postgres VALIDÉ sur Supabase

**La brique 3 est finie.** `run_depot_pg.py --migrer --autoriser-truncate` passe : contrat du
port ✅, worker d'expiration sur Postgres ✅. Rejoué ensuite sans drapeaux : ✅ (le marqueur
persiste, comme prévu). Suite mock toujours **22 PASS**.

**Connexion qui fonctionne sur cette machine : la CONNEXION DIRECTE**
(`db.<ref>.supabase.co:5432`). Aucun repli sur le pooler nécessaire — le réseau atteint
l'hôte direct. `DATABASE_URL_POOLER` reste renseigné comme filet ; le lanceur basculera tout
seul si la directe cesse de répondre (autre réseau, IPv4 seul).

**Deux blocages au premier lancement, aucun dans le SQL.**
1. `.env` portait encore `DATABASE_URL_TEST` (nom d'avant le renommage) et la chaîne du
   pooler avait été collée **sans nom de variable**. Corrigé par ancrage, sans lire les
   valeurs ; sauvegarde `.env.bak.avant-renommage` (couverte par `.gitignore`).
2. `psycopg` n'était pas installé (pas de venv, Python 3.13 global) → installé, 3.3.4.

**Le SQL est passé du premier coup.** Ce n'est pas de la chance : les deux
incompatibilités réelles (cast d'un id non-UUID, tuples du transcript rendus en listes par
jsonb) avaient été trouvées par relecture juste avant, et corrigées. C'est la relecture qui
a payé, pas l'écriture.

**Vérifié plutôt que cru** — un « ✅ du premier coup » méritait des preuves :
- écritures réelles : 5 appels, 5 leads, 5 RDV, 6 messages en base ;
- cycle de vie complet traversé côté Postgres : `valide` ×1, `expire` ×3,
  `en_attente_validation` ×1 ; file sortante 3 SMS client + 3 push artisan ;
- `jsonb` correctement typé sur les 5 RDV (`creneau` objet, `historique` tableau) ;
- les 5 appels portent un `etat_conversation` versionné (clé `v` présente en base) ;
- **contrôle négatif** : avec `sauver_rdv` neutralisé, le contrat remonte 5 écarts — la
  suite exerce donc réellement Postgres, elle ne passe pas à vide.

**Définition de « terminé » de la phase : le point 1 est atteint.** Un RDV traverse en base
tampon → validé ET tampon → expiré → SMS de repli en file. Restent : l'API HTTP et l'envoi
SMS réel.

**Reste pour clore la phase backend.**
1. API FastAPI : `build_lead()` figé en Pydantic, auth artisan + auth webhook distinctes,
   T01 rejoué en HTTP (un tour = une requête, aucune session en mémoire).
2. Adaptateur d'envoi SMS + plage de non-envoi 21 h–08 h.
3. Correctif `MockLLM` (regex de nom sans `IGNORECASE`) avec son test R19.
4. Décision fuseaux/DST avant la prod (cf. entrée brique 3).
5. `FOR UPDATE SKIP LOCKED` quand plusieurs workers tourneront (optimisation, pas justesse).

**Prochaine étape convenue :** l'API FastAPI.

---

## Session du 23/08/2026 (suite) — brique 4 : API HTTP (FastAPI)

**Fait.**
- `relais_proto/api.py` : la façade. `POST /webhooks/appel` (ouverture),
  `POST /webhooks/appel/{id}/tour` (un tour), `GET /rdv` (boîte de validation),
  `POST /rdv/{id}/valider|refuser`, `GET /sante`. Collaborateurs injectés (dépôt, LLM,
  horloge) : les tests passent des doubles, la prod les implémentations réelles.
- `relais_proto/registre.py` : artisans, numéros Relais, tokens **en SHA-256 seulement**,
  comparaison à temps constant sur tous les artisans. Deviendra la table `artisan`.
- `serveur.py` : câblage de production (`uvicorn serveur:app`). Refuse de démarrer si
  `DATABASE_URL` ou `RELAIS_WEBHOOK_SECRET` manque, plutôt que de tourner à moitié
  configuré. Vérifié contre le vrai Supabase : `/sante` 200, auth 401, aucune écriture.
- Test **R19** + mutations : **7/7 détectées**. Suite : **23 PASS en 1,05 s**.
  Postgres rejoué après coup : toujours vert.

**Les deux portes sont étanches, et c'est testé dans les deux sens.** Un token d'artisan
présenté comme secret webhook est refusé ; le secret webhook présenté comme token porteur
est refusé. C'était le point du cadrage : l'appelant du webhook est la plateforme vocale,
pas l'artisan — celui-ci est identifié par le **numéro Relais appelé**, jamais par un
secret confié à un tiers.

**Un tour = une requête, prouvé de la manière forte.** R19 construit une **app neuve à
chaque requête**, ne partageant que le dépôt. Si l'API gardait le moindre état
conversationnel en mémoire, l'appel ne pourrait pas se poursuivre. Et les répliques HTTP
sont comparées **mot pour mot** à un déroulé en process : l'API ne reformule rien.

**Étanchéité entre artisans.** Martin ne voit pas les RDV de Dupont et ne peut pas les
valider — **404, pas 403** : ne pas révéler qu'un RDV existe chez un autre artisan.

**Deux défauts trouvés en écrivant les tests, pas le code.**
1. L'API laissait `Conversation` créer son calendrier sur `dt.datetime.now()`, hors de
   l'horloge injectée : non testable, et le libellé d'un créneau aurait pu changer en cours
   d'appel. Le calendrier est désormais calé sur l'horloge à l'ouverture, puis son `now`
   voyage dans l'état sérialisé — les libellés prononcés gardent leur sens même si l'appel
   franchit minuit.
2. Un appel dont l'état n'a jamais été écrit produisait une `AttributeError` en 500.
   Désormais 409 explicite. (Défaut révélé par la mutation « état non persisté ».)

**Reste pour clore la phase backend.**
1. Adaptateur d'envoi SMS + plage de non-envoi 21 h–08 h.
2. Correctif `MockLLM` (regex de nom sans `IGNORECASE`) avec son test R20.
3. Décision fuseaux/DST avant la prod.
4. Push réel vers l'app (aujourd'hui la relance artisan reste en file).
5. `FOR UPDATE SKIP LOCKED` quand plusieurs workers tourneront.

**Prochaine étape convenue :** l'envoi SMS réel, ou l'app mobile qui consomme `GET /rdv`.

---

## Session du 23/08/2026 (suite) — brique 5 : expédition des messages sortants

**⚠️ AUCUN FOURNISSEUR SMS N'EST CÂBLÉ.** Ce qui est construit : la plage de silence, les
réessais, l'échec définitif, et le **port fournisseur**. `EnvoyeurJournal` journalise sans
rien envoyer — volontaire tant que le fournisseur n'est pas choisi. Rien ne part réellement.

**Fait.**
- `relais_proto/envoi.py` : `heure_d_envoi_autorisee` (plage de silence), port `Envoyeur`,
  `EnvoyeurJournal`, worker `Expediteur`.
- `message_sortant` gagne `essais`, `derniere_erreur`, `envoyer_apres`, `reference`
  (migration 002, appliquée et vérifiée sur Supabase).
- `worker.py` : un passage expiration + expédition, pour un cron.
- Test **R20** + contrat étendu (les 3 nouvelles méthodes du dépôt tournent aussi contre
  Postgres). Mutations : **8/8 détectées**. Suite : **24 PASS**. Postgres : vert.

**La plage de silence est la vraie substance de cette brique.** Depuis que les délais sont
comptés en heures réelles (24 h / 2 h), une échéance peut tomber à 3 h du matin — et
l'expiration déclenche un SMS au client. Règles retenues :
- plage `21:00 → 08:00`, **configurable par artisan** (`sms.plage_silence`) ;
- elle ne s'applique qu'aux messages **CLIENT** : la relance de l'artisan est son outil de
  travail, et c'est lui qui a choisi de prendre les urgences la nuit ;
- une plage à cheval sur minuit se teste avec un **OU**, pas un ET — l'erreur qui rendrait
  la plage vide est explicitement couverte par une mutation.

**Validé sur données réelles, par accident heureux.** Premier passage de `worker.py` contre
Supabase à 22 h 11 : 6 messages en file → **3 push artisan envoyés, 3 SMS client différés**.
Exactement le comportement voulu, observé sans l'avoir mis en scène.

**Défaut inter-locataires transformé en refus explicite.** `message_sortant` ne porte pas
d'`artisan_id` : l'expéditeur ne peut pas savoir de quel artisan relève un message et
appliquerait la plage de silence du premier à tous. Plutôt que de laisser dormir ce bug,
`worker.py` **refuse de tourner si le registre contient plus d'un artisan**. Correctif :
colonne `artisan_id` sur `message_sortant` (migration 003) + résolution de la config par
message. À faire avant le deuxième artisan, pas avant la prod.

**Contradiction de specs à trancher — bloquante pour le choix du fournisseur.**
`config-artisan-v1.md` prévoit `sms.expediteur: "DupontChauf"`, un sender ID
**alphanumérique**. Or la spec produit §3.5bis et §4 exigent de **lire les réponses SMS du
client** (« Répondez OUI pour confirmer »). Un sender alphanumérique est **unidirectionnel
par construction** : il ne reçoit rien. Conséquence : le SMS doit partir **du numéro
Relais** (qui vit dans le registre, pas dans la config artisan), et `sms.expediteur` n'a
plus de sens en V1. Avertissement ajouté dans le schéma documenté.
À prévoir aussi : les sender IDs alphanumériques doivent être déclarés auprès des
opérateurs français via le fournisseur — délai calendaire, comme la vérification OAuth
Google. Sans objet si l'on part sur un numéro.

**Reste pour clore la phase backend.**
1. **Choix du fournisseur SMS** (contrainte : numéro FR bidirectionnel, hébergement UE) —
   décision business, puis adaptateur derrière le port `Envoyeur`.
2. Lecture des SMS entrants (spec §3.5bis) : réponses OUI/NON sur le fil de confirmation.
3. `artisan_id` sur `message_sortant` (migration 003).
4. Push réel vers l'app.
5. Correctif `MockLLM` (`IGNORECASE`) + test R21. Décision fuseaux/DST.

**Prochaine étape :** trancher sender alphanumérique vs numéro, et choisir le fournisseur.

---

## Session du 23/08/2026 (suite) — brique 6 : validation client par LIEN (remplace §3.5bis)

**Arbitrage produit.** SMS **strictement sortant**, et « Répondez OUI » remplacé par un
**lien à un tap**. Motif : vérifié en séance, les opérateurs français réservent les numéros
mobiles au P2P (interdits à l'A2P), le chemin bidirectionnel passe par un numéro `09 3X`
« SMS conversationnel », et la Charte Business Messaging de l'AF2M du **1er mars 2026**
durcit la validation des Sender ID. Le lien supprime d'un coup le numéro dédié, la
conformité entrante et la brique « lecture des SMS reçus ». Fournisseur : Geoffrey instruit
OVHcloud (téléphonie + SIP + Time2Chat chez le même acteur, français, UE) ; l'adaptateur
attend des identifiants.

**Fait.**
- `rdv.py` : nouvel état **`repropose`** (en attente DU CLIENT, non terminal),
  `reproposer()` et `confirmer_par_client()`.
- `confirmation.py` : jetons de 32 octets d'aléa, **empreinte SHA-256 seule en base**,
  usage unique, échéance opposée.
- API : `POST /rdv/{id}/reproposer` (artisan), `GET /c/{jeton}` et `POST /c/{jeton}`
  (client, sans authentification — le jeton EST son authentification).
- `messages.py` : gabarits `reproposition_client` (avec le lien) et `confirmation_artisan`.
- `calendar_stub.libelle_creneau` extrait : le libellé prononcé à l'appelant et celui écrit
  dans le SMS ont désormais **une seule source**.
- Migration 003 (colonne + index unique sur le jeton + statut au check + les deux index
  partiels élargis), appliquée et vérifiée sur Supabase.
- Test **R21** + mutations **7/7**. Suite : **25 PASS**. Postgres : vert.

**Décisions de sécurité, toutes dans le domaine et non dans l'API.**
- Le jeton n'existe en clair que dans le SMS. Le contrat vérifie qu'il **n'apparaît nulle
  part en base**.
- Usage unique : effacé à la validation. Un lien rejoué rend 404, sans distinguer « déjà
  utilisé » de « jamais existé » — on ne renseigne pas un attaquant.
- L'échéance est opposée au lien comme au tap de l'artisan.
- La page client est volontairement pauvre : entreprise, prénom de l'artisan, créneau.
  **Ni nom, ni téléphone, ni transcript** — l'URL vaut capacité, quiconque la possède ne
  doit rien apprendre sur la personne. Vérifié par assertion.
- `RELAIS_BASE_URL` est **exigée au démarrage** : un lien pointant sur un mauvais domaine
  est mort chez le client sans provoquer la moindre erreur côté serveur.

**Deux fois où le test avait raison contre moi.**
1. La matrice de transitions de R15 est écrite **en dur** : ajouter `repropose` a fait
   échouer le test, ce qui a forcé une décision explicite (l'artisan garde le droit de
   trancher lui-même un RDV reproposé) au lieu de laisser le test suivre le code.
2. Mon assertion « l'échéance repart de zéro » passait à tort avec une horloge figée :
   remise à zéro depuis le même instant → même valeur. Horloge avancée d'une heure et
   valeur exacte épinglée. Une mutation de mon script de mutation était elle aussi
   inopérante (`hashlib` importé dans la fonction, pas au module) — corrigée, le cas
   « lien réutilisable » est bien attrapé.

**Reste pour clore la phase backend.**
1. Adaptateur OVH derrière le port `Envoyeur` (attend les identifiants).
2. `artisan_id` sur `message_sortant` (migration 004) — `worker.py` refuse toujours
   plusieurs artisans.
3. Push réel vers l'app. Correctif `MockLLM` (`IGNORECASE`). Décision fuseaux/DST.

**Prochaine étape :** l'app mobile qui consomme `GET /rdv`, ou l'adaptateur OVH dès que tu
as les accès.

---

## Session du 23/08/2026 (suite) — migration 004 : multi-artisans dans les workers

**Défaut corrigé.** `message_sortant` ne portait pas d'`artisan_id`. L'expéditeur appliquait
donc la plage de silence du premier artisan aux clients de tous. `worker.py` refusait de
tourner au-delà d'un artisan (garde volontairement bruyante) — ce refus est levé.

**Et un défaut plus grave trouvé en chemin.** `WorkerExpiration` avait exactement le même
problème, en pire : les gabarits portent le **nom de l'entreprise et le prénom du patron**,
donc un client aurait reçu un SMS **signé du mauvais artisan**. La plage de silence est un
désagrément ; une signature erronée est une faute vis-à-vis du client et de l'artisan. Les
deux workers résolvent désormais la config via `config_pour(artisan_id)`.

**Fait.**
- Migration 004 : colonne `artisan_id` sur `message_sortant` + index partiel par artisan.
  Nullable et sans reprise de données — aucune base de production n'existe, et l'expéditeur
  **refuse d'envoyer un message sans artisan connu** plutôt que de deviner. Le message
  reste en file et apparaît dans le rapport : bruyant, pas muet.
- `Brouillon` et `MessageSortant` portent `artisan_id` ; les 4 gabarits le renseignent
  depuis `rdv.artisan_id`.
- `WorkerExpiration(depot, config_pour)` et `Expediteur(depot, envoyeur, config_pour)`.
- Contrat étendu (l'`artisan_id` du message fait l'aller-retour, vérifié aussi sur
  Postgres). R20 gagne un cas **deux artisans, deux plages de silence** + un cas artisan
  inconnu. Suite : **25 PASS**. Mutations : R16 9/9, et le comportement d'avant 004
  (« une config pour tous ») est détecté.

**Choix de test.** Le résolveur des tests est **strict** (`CFG` seulement pour
`art-dupont`, `None` sinon) : un `lambda _: CFG` aurait rendu la résolution par artisan
invisible, donc non testée. C'est le même principe que la matrice de transitions écrite en
dur — un test ne doit pas se contenter de suivre le code.

**Vérifié sur Supabase.** Migration 004 appliquée, contrat vert, et `worker.py` tourne
désormais avec les **deux** artisans du registre : 6 messages examinés à 22 h 57 →
3 journalisés, 3 différés (plage de silence), 0 échec.

**Reste pour clore la phase backend.**
1. Adaptateur OVH derrière le port `Envoyeur` (attend les identifiants).
2. Push réel vers l'app.
3. Correctif `MockLLM` (`IGNORECASE`) + test. Décision fuseaux/DST.
4. `FOR UPDATE SKIP LOCKED` quand plusieurs workers tourneront.

**Prochaine étape :** l'app mobile qui consomme `GET /rdv`, ou l'adaptateur OVH.

---

## Session du 23/08/2026 (fin) — correction : OVH était retenu pour une raison périmée

**Question posée par Geoffrey (via Claude Desktop) :** « Pourquoi OVH précisément, et pour
quel usage : l'envoi de SMS, ou les numéros de téléphone ? »

**Réponse honnête : OVH était mon candidat pour la mauvaise raison.** Mon raisonnement
reposait sur une contrainte — *un seul numéro doit porter la voix ET le SMS, pour que les
réponses du client reviennent sur le numéro Relais* — qui faisait d'OVH le seul acteur
plausible (voix + SIP + SMS chez le même fournisseur). **La décision du lien à un tap a
supprimé cette contrainte** : sans SMS entrant, il n'y a plus rien à faire revenir, et voix
et SMS se découplent entièrement. Je l'avais entrevu sur le moment sans mettre la
recommandation à jour : elle est restée dans ce journal avec sa justification morte.

**Deux décisions désormais séparées.**
- **SMS** : choix ouvert et réversible (port `Envoyeur`). OVH reste défendable (FR, UE,
  §9) mais n'est plus spécialement motivé. Le critère a changé : le flux par lien ne
  demande qu'un SMS transactionnel sortant avec **sender ID alphanumérique déclaré**, donc
  ce qui compte est la **qualité du processus de déclaration** (Charte AF2M du 01/03/2026),
  pas le catalogue téléphonie.
- **Numéros / voix** : ne rien anticiper. Les plateformes managées (Vapi, Retell)
  fournissent leurs numéros ou s'intègrent en trunk SIP ; prendre des numéros avant d'avoir
  choisi la plateforme créerait une double tuyauterie. Le choix du fournisseur de numéros
  **découle** du choix de plateforme vocale, qui n'est pas fait.

**Sur les clés d'API.** Aucune n'est nécessaire tant que l'adaptateur n'existe pas :
`EnvoyeurJournal` est le mode par défaut et rien ne part. Le jour où l'on en crée, droits
au strict minimum — chez OVH, un consumer key limité à `POST /sms/*`, avec expiration, et
surtout pas de `/*` ni de `GET /me/*`.

**Leçon.** Une recommandation dont la prémisse tombe doit être révisée explicitement, pas
laissée en place « au cas où ». Elle avait survécu deux entrées de journal.

---

## Session du 23/08/2026 (fin) — adaptateur SMS écrit, premier envoi réel à faire

**Question de Geoffrey : « on ne teste pas les SMS tout de suite au final ? »** Report qui
était mon choix, pas une contrainte — et en répondant « je n'ai besoin d'aucune clé
aujourd'hui » j'oubliais un principe appliqué depuis deux jours : **la déclaration du Sender
ID est du temps calendaire**, comme la vérification OAuth Google. Ça se lance tout de suite.

**Deux blocages distincts, à ne pas confondre.**
- *Tester l'adaptateur* (notre code parle-t-il correctement à OVH, gère-t-il les erreurs,
  les réessais, l'accusé) → il suffit d'une clé, et une bonne partie se teste sans.
- *Tester la délivrabilité* vers un mobile FR avec un expéditeur conforme → dépend de la
  déclaration du Sender ID, qui prend des jours.

**Fait.**
- `envoi_ovh.py` : adaptateur OVH, **transport injecté** — la signature de requête et le
  choix d'endpoint restent au SDK officiel, donc hors de notre code. Ce qui est à nous et
  donc testé : format **E.164** (nous stockons « 0612345678 », OVH veut « +33612345678 »),
  corps de requête avec `noStopClause` (SMS transactionnel : la clause STOP n'est pas
  requise et mangerait ~20 caractères utiles), et classification des échecs.
- **`EchecDefinitif` remonté dans le port** `envoi.py` : ce n'est pas une notion OVH, c'est
  l'expéditeur qui doit savoir ne pas s'acharner. Un numéro invalide sort de la file **au
  premier passage** au lieu d'user trois tentatives et de retarder les autres messages.
- `envoyer_un_sms.py` : premier envoi réel, à la main, **blanc par défaut** — il faut
  `--envoyer` pour qu'un SMS parte. Il affiche la **réponse brute** d'OVH, puisque c'est
  précisément ce qui validera ou démentira l'hypothèse encodée dans l'adaptateur.
- Test **R22**. Suite : **26 PASS**.

**Ce que R22 ne prouve pas.** Les doubles reproduisent la forme de réponse que je *crois*
(`ids` / `validReceivers` / `invalidReceivers`). Un test contre ses propres hypothèses ne
les valide pas : seul le premier appel réel tranche. C'est écrit en tête du module.

**À faire côté Geoffrey.**
1. Compte OVH + crédits SMS + consumer key limité à `POST /sms/*` avec expiration.
2. **Lancer la déclaration du Sender ID sans attendre** (délai de plusieurs jours).
3. `python envoyer_un_sms.py <ton numéro>` puis `--envoyer`, et me rapporter la réponse
   brute — surtout si elle diverge de l'hypothèse.

**Prochaine étape :** l'app mobile sur `GET /rdv`, indépendante de tout fournisseur ; ou
brancher l'`EnvoyeurOVH` dans `worker.py` dès que le premier envoi réel a réussi.

---

## Session du 24/08/2026 — premier envoi réel : échec instructif, et deux fautes à moi

**Résultat brut.** `POST /sms/sms-ab12345-1/jobs` →
`ResourceNotFoundError: This service does not exist`.

**Ce n'était pas le Sender ID.** La valeur envoyée, `sms-ab12345-1`, était **le gabarit de
mon `.env.example`**, recopié tel quel — ce qui est logique, je l'avais écrit sous une forme
qui ressemble à un vrai nom de service, alors que pour Supabase j'utilise des `<ref>`
visiblement faux. Et l'unique indice d'erreur du script pointait vers le Sender ID, ce qui
a envoyé Geoffrey chercher au mauvais endroit. **Deux fautes à moi, pas une erreur de
manipulation.**

**Acquis réel malgré l'échec : l'authentification fonctionne.** La requête a été signée,
acceptée et routée — OVH répond avec une erreur applicative et un `Query-ID`. Une clé
invalide donne `InvalidKey` (vérifié en repassant avec de faux identifiants). Donc le
triplet et les droits du consumer key sont bons.

**Corrigé.**
- `.env.example` : gabarit devenu `<remplace-moi-par-ton-service-sms>`, cohérent avec la
  convention déjà utilisée pour Supabase.
- `envoyer_un_sms.py` **refuse le gabarit avant tout appel réseau** : la boucle
  d'aller-retour ne se reproduira pas.
- **Diagnostic par motif** au lieu d'un indice unique : service inexistant / identifiants
  et droits / Sender ID / crédits / motif inconnu. Chaque piste dit quoi faire. Le motif
  `InvalidKey` a été ajouté grâce à l'essai accidentel avec de faux identifiants.
- `--comptes` : liste les services SMS via `GET /sms`. Demande ce droit de lecture sur le
  consumer key — à noter, la portée minimale que j'avais recommandée (`POST /sms/*` seul)
  ne permet PAS de découvrir le nom du service.

**Diagnostic probable.** Créer un compte OVH ne crée pas de service SMS : il faut le
**commander et le créditer**. C'est très probablement ce qui manque, avant même la question
du nom.

**Leçon.** Un gabarit de configuration doit être **impossible à confondre avec une vraie
valeur**, et un message d'erreur ne doit jamais proposer une seule piste quand plusieurs
causes sont plausibles — il transforme une erreur de dix secondes en fausse piste de dix
minutes.

### 24/08 — suite : `NotGrantedCall`, et un diagnostic qui se construit une panne à la fois

`python envoyer_un_sms.py --comptes` → `NotGrantedCall: This call has not been granted`.
Cause : le consumer key n'a pas `GET /sms` dans ses règles d'accès. C'est un problème de
**portée**, pas d'identifiants — la clé est valide, l'appel n'est simplement pas couvert.

**Deuxième motif manquant en deux essais.** Mon diagnostic est retombé sur « motif non
reconnu ». J'ajoute `NotGrantedCall`, **placé avant** les motifs d'identifiants : les
confondre enverrait vérifier un triplet qui va très bien.

**Arbitrage : ne PAS élargir la clé.** Le nom du service se lit dans l'espace client
(Telecom > SMS) et ne sert qu'une fois. Ajouter `GET /sms` pour la commodité de `--comptes`
contredirait le principe de portée minimale que j'ai moi-même recommandé. `--comptes` reste
disponible pour qui a accordé ce droit, mais ce n'est plus le chemin conseillé.

**Correction de méthode.** Cette table de diagnostic ne saura jamais tout d'avance : elle se
remplit à chaque échec réel. Le repli « motif non reconnu » ne doit donc pas laisser sans
prise — il liste maintenant les quatre familles par ordre de probabilité. Un diagnostic
incomplet est normal ; un diagnostic qui n'oriente pas est un défaut.

### 24/08 — la plomberie OVH répond, et le diagnostic passe enfin sous test

**Progression réelle.** Service `sms-hb237083-1` trouvé dans l'espace client (pas via
`--comptes`, dont l'appel `GET /sms` n'est pas dans la portée de la clé — et c'est très bien
ainsi). La requête atteint désormais le service et est acceptée. Nouvelle erreur :
`APIError: Sms sender DupontChauf does not exists. Please create it first`.

**Ce qui est donc CONFIRMÉ par des appels réels** : l'authentification, le nom du service,
et l'acceptation du corps de requête tel que l'adaptateur le construit. **Pas encore
confirmé** : la forme de la réponse en cas de succès (`ids` / `validReceivers` /
`invalidReceivers`) — il manque l'expéditeur pour aller jusque-là.

**Troisième ratage du diagnostic, et le plus instructif.** Le message contient
« does not exists », qui déclenchait la piste « nom de service faux », alors que le mot
`sender` y figure explicitement. **Un motif générique masquait un motif spécifique**, parce
que les motifs sont testés dans l'ordre. Ce n'était pas une ligne à ajouter mais un défaut
de structure. Deux corrections :
- ordre **du plus spécifique au plus générique**, `sender` en tête ;
- le motif générique resserré : « **service** does not exist » et non « does not exist ».

**Et surtout : le diagnostic est déplacé dans `envoi_ovh.py` et mis sous test.** Une
taxonomie d'erreurs est une connaissance du fournisseur, sa place est dans l'adaptateur, pas
dans un script — et elle devient ainsi couverte par R22, avec les **quatre erreurs
réellement reçues** comme cas de régression. Trois erreurs de suite dans une fonction hors
suite : le vrai défaut était de l'avoir laissée hors suite.

**Prochain essai côté Geoffrey** : créer l'expéditeur `DupontChauf` (Telecom > SMS >
Expéditeurs), puis relancer. Attention, un expéditeur alphanumérique passe par une
validation opérateur — le délai peut être de quelques jours.

### 24/08 — mode numéro court, pour ne pas attendre 72 h

**Objectif : un premier envoi réel aujourd'hui**, sans attendre la validation du Sender ID
`DupontChauf` (lancée, ~72 h, et **risque de refus** : Dupont Chauffage est fictif, aucun
justificatif à ce nom).

**Fait.** `EnvoyeurOVH(..., numero_court=True)` envoie via `senderForResponse: true` et
**sans** clé `sender` — les deux sont mutuellement exclusifs côté OVH. Un numéro court est
disponible par défaut, sans déclaration. Exposé par `--numero-court`, affiché en clair dans
le récapitulatif, et incompatible avec `--expediteur` (refus explicite).

**Deux choix de conception.**
1. **Mode explicite, pas déduit de l'absence d'expéditeur.** Une config incomplète
   basculerait sinon silencieusement en numéro court — où les URL sont bloquées — et le lien
   de validation disparaîtrait sans erreur visible. Une omission de configuration doit
   lever, pas changer de comportement.
2. **La limite « URL bloquée » est un GARDE, pas un commentaire.** Un commentaire s'ignore.
   `EchecDefinitif` si le texte contient une URL en mode numéro court : sans ça le SMS de
   reproposition partirait et serait jeté par l'opérateur, silencieusement. R22 vérifie aussi
   que le mode **normal** accepte ce même message — c'est le cas de production.

**Question produit à trancher (soulevée par Geoffrey).** Un Sender ID par artisan = un
justificatif par artisan : **ça ne passe pas à l'échelle**. Un expéditeur unique
« **Relais** » est probablement la réponse. Argument technique en sa faveur : nos gabarits
identifient déjà l'artisan **dans le corps** du message (« Bonjour, c'est {nom_entreprise} »
et « {prenom} vous propose plutôt… »), donc un expéditeur unique ne perd aucune information.
Contrepartie à assumer : le client voit « Relais » et non la marque de l'artisan — le produit
devient visiblement le nôtre plutôt qu'en marque blanche. À arbitrer avec le cousin ; c'est
une décision de positionnement autant que de conformité.

**Note de méthode.** Les deux modifications que Geoffrey croyait non commitées (réordonnancement
du diagnostic, option `--expediteur`) étaient déjà dans `62293bc` : mon `git add -A` les avait
balayées, comme le fichier de skill. Rien perdu, mais deuxième confirmation que le staging
global est à abandonner.

### 24/08 — PREMIER SMS RÉEL ENVOYÉ, et l'hypothèse d'API confirmée

`python envoyer_un_sms.py 0635475379 --envoyer --numero-court` → **succès**, référence
`ovh:802084252`.

**L'hypothèse encodée dans l'adaptateur était juste.** Réponse observée :

    {"ids": [802084252], "validReceivers": ["+33..."], "invalidReceivers": [],
     "totalCreditsRemoved": 1, "creditsLeft": 99, "tag": "vtbnzoi6prvylh12"}

Les trois clés que R22 supposait sont les bonnes, aux noms et aux formes près. Les doubles
de test ont été **remplacés par cette réponse réelle** : ils ne disent plus ce que je croyais
mais ce qui est.

**Deux champs non anticipés, dont un opérationnellement important.**
- `creditsLeft` : désormais capté par l'adaptateur (`credits_restants`) et remonté à chaque
  passage de `worker.py`, avec alerte sous 20. **Une réserve épuisée arrête tous les SMS
  clients sans provoquer la moindre erreur applicative** — c'est le genre de panne qu'on
  découvre par l'appel d'un client qui n'a rien reçu.
- `tag` : servira à rapprocher les accusés de réception le jour où l'on branchera les
  rapports de livraison.

**Trouvaille de coût, à arbitrer.** Longueur rendue des gabarits, sachant qu'OVH facture
**1 crédit par tranche de 160 caractères** :

| gabarit | caractères | crédits |
|---|---|---|
| `expiration_client` (SMS) | 195 | **2** |
| `reproposition_client` (SMS) | 194 | **2** |
| `expiration_artisan` (push) | 172 | — |
| `confirmation_artisan` (push) | 93 | — |

Les **deux SMS clients dépassent 160 de peu et coûtent donc le double**. Deux leviers :
raccourcir la copie (~35 caractères à gagner), et surtout **raccourcir le jeton de
confirmation** — 32 octets d'aléa donnent une URL de 64 caractères ; 16 octets suffisent
largement pour un lien à usage unique et borné dans le temps (128 bits) et feraient gagner
21 caractères. À arbitrer : c'est de la copie produit et un paramètre de sécurité.

**Reste non vérifié :** le SMS est-il ARRIVÉ sur le téléphone ? `validReceivers` et un
crédit débité disent que l'opérateur l'a accepté, pas qu'il a été délivré.

### 24/08 — LIVRAISON CONFIRMÉE : la chaîne sort enfin du système

Les SMS sont **bien arrivés sur le téléphone**. Ce n'était pas acquis :
`validReceivers` + un crédit débité disaient seulement que l'opérateur avait accepté.
Chaîne complète prouvée : notre code → API OVH → opérateur → téléphone.

**C'est le premier maillon du produit qui sort réellement du système.** Tout le reste —
conversation, RDV, expiration, API, workers — était vérifié en boucle fermée.

**Observation qui débloque la moitié du chemin.** Les deux SMS clients n'ont pas la même
contrainte :

| gabarit | contient une URL ? | numéro court possible ? |
|---|---|---|
| `expiration_client` | non | **oui — utilisable dès maintenant** |
| `reproposition_client` | oui (lien de validation) | non, URL bloquée |

Donc le **SMS de repli sur expiration peut passer en production tout de suite**, sans
attendre la validation du Sender ID. Seule la reproposition doit attendre `DupontChauf` ou
l'expéditeur unique « Relais ». La contrepartie à peser : le client verrait un numéro court
pour un message et un expéditeur nommé pour l'autre — incohérence de marque assumée
temporairement, ou attendre et tout livrer ensemble.

**Deux décisions toujours en attente.**
1. **Jeton à 16 octets au lieu de 32** (128 bits, largement suffisant pour un lien à usage
   unique et borné) + copie raccourcie : ferait passer les deux SMS clients sous 160
   caractères, donc **1 crédit au lieu de 2**. Paramètre de sécurité + copie produit.
2. **Expéditeur unique « Relais »** plutôt qu'un Sender ID par artisan (un justificatif par
   artisan ne passe pas à l'échelle). Décision de positionnement.

**Prochaine étape technique.** `worker.py` utilise encore `EnvoyeurJournal` en dur : rien
ne part du pipeline automatisé. Câbler `EnvoyeurOVH` **en opt-in explicite** (variable
d'environnement, journal par défaut) est le pas qui fait passer de « on sait envoyer à la
main » à « le système sait envoyer ».

### 24/08 — coût du SMS ramené de 3 crédits à 1, et verrouillé par R23

Trois leviers appliqués. Le classement s'est inversé en cours de route.

| gabarit | avant | après |
|---|---|---|
| `expiration_client` | 195 car. GSM-7 → **2 crédits** | 131 car. → **1** |
| `reproposition_client` | 194 car. **UCS-2** → **3 crédits** | 134 car. GSM-7 → **1** |
| `expiration_artisan` (push) | UCS-2 | GSM-7 (sans effet de coût, mais prêt pour un repli SMS) |

**Le levier dominant n'était pas celui annoncé.** Le jeton à 16 octets rend 21 caractères,
mais **seul il ne changeait rien** : la reproposition restait à 3 segments. Le vrai coupable
était l'**encodage** — le « ô » de « plutôt » suffisait à faire basculer tout le message en
UCS-2, où la limite tombe de 160 à 70. Faux amis à connaître : `é è ù ì ò à` sont dans
GSM-7, **`ê ô î û À « » — …` non**.

**Jeton : 32 → 16 octets.** Pas un compromis sécurité/coût — 128 bits pour un lien à usage
unique, borné dans le temps et stocké en empreinte, c'est l'ordre d'un UUID v4. 32 octets
était du gaspillage par réflexe.

**Copie.** « à la place » sacrifié dans la reproposition : plus juste, mais 11 caractères sur
une marge mince (le lien pèse 43 caractères à lui seul). Une **racine de domaine courte est
un gain financier réel** — chaque caractère du lien est payé sur chaque SMS.

**R23 verrouille, et il a corrigé deux erreurs de ma part.**
- `segments_sms()` dans `envoi.py` : GSM-7 vs UCS-2, seuils 160/70 en un segment, 153/67 en
  concaténé (7 octets d'en-tête).
- Le test rend chaque gabarit avec un artisan « nom long » (25 car. + prénom de 15) qui
  définit l'**enveloppe supportée**, pas un cas pathologique. Au-delà, deux crédits — à
  faire respecter à l'onboarding si nécessaire.
- **Première erreur attrapée** : `expiration_client` tenait pile en 160 avec l'artisan de
  référence. Sans marge exigée, le premier artisan au nom un peu long doublait la facture
  en silence.
- **Seconde erreur, la mienne** : j'imposais la limite de 160 aux gabarits **push**, qui n'en
  ont aucune. Contrainte inventée. R23 exige donc GSM-7 partout (gratuit, et utile le jour du
  repli SMS artisan) mais un seul segment uniquement pour les `*_client`.

Suite : **27 PASS**.

**Décision toujours ouverte** : expéditeur unique « Relais » (recommandé) vs Sender ID par
artisan. Rien dans le code ne la préempte — `sms.expediteur` reste par artisan.

### 24/08 — coût par message persisté, envoi réel opt-in, et un défaut de résilience trouvé

**1. Le coût de chaque envoi est désormais stocké.** `totalCreditsRemoved` était jeté.
Modélisation : `Envoyeur.envoyer()` rend maintenant un **`Envoi(reference, cout)`** au lieu
d'une chaîne. Le coût est une propriété de l'ENVOI, il remonte donc par la valeur de retour ;
`creditsLeft`, qui est l'état du COMPTE, reste un attribut de l'adaptateur. Migration 005,
colonne `cout`, aller-retour vérifié par le contrat sur Postgres. `EnvoyeurJournal` simule un
coût d'après la vraie règle de facturation, pour que les chiffres de dév soient justes.
Objectif : chiffrer la dépense SMS par artisan et par mois — la donnée qui dira si changer de
fournisseur se rentabilise (spec §10). **Elle ne repasse jamais** : ne pas la stocker, c'est
ne jamais pouvoir la reconstituer.

**2. Envoi réel opt-in dans `worker.py`.** `RELAIS_SMS=journal` par défaut (rien ne part),
`ovh` pour l'envoi réel. Le défaut est volontairement inoffensif : **un cron mal configuré ne
doit pas se mettre à écrire à de vrais clients.** Le mode est annoncé à chaque passage, le
coût du passage est affiché, et `RELAIS_SMS_NUMERO_COURT=1` existe comme mode de transition —
avec la conséquence assumée que les SMS de reproposition y échoueront définitivement, puisque
les URL sont bloquées.

**3. Défaut de résilience trouvé en vérifiant.** `worker.py` est tombé alors que
`run_depot_pg.py` passait : l'hôte direct de Supabase **a cessé de résoudre sur cette
machine** (il est en IPv6 — le piège annoncé s'est matérialisé), et le repli sur le pooler
n'existait **que dans le lanceur de tests**. Une logique de résilience qui ne vit que dans le
harnais de test ne protège personne. `resoudre_connexion()` est maintenant dans `depot_pg.py`
et partagée par les trois points d'entrée. Vérifié : le worker annonce désormais
« session pooler (après échec de directe) » et travaille normalement.

À retenir : c'est la troisième fois aujourd'hui qu'une vérification d'apparence routinière
révèle un vrai défaut — le gabarit `.env` trompeur, le motif de diagnostic masqué, et ce
repli manquant. Aucun n'aurait été trouvé en relisant le code.

Suite : **27 PASS**, Postgres vert (via le pooler).

### 24/08 — page de confirmation client : le lien mène enfin quelque part

Le lien qu'on avait rendu délivrable menait à `{"entreprise":"Dupont Chauffage",...}`. Il n'y
avait **aucune ligne de HTML dans le projet**. C'est corrigé.

**`relais_proto/pages.py`** : HTML rendu côté serveur, **aucun framework, aucune étape de
build, aucun JS**. 1,7 ko autonome. Pourquoi ce choix : la page est ouverte une fois, depuis
un SMS, sur un téléphone dont on ne sait rien — réseau de chantier, navigateur intégré à
l'application de messagerie. Et **aucune ressource externe** : ni police distante, ni script
tiers. Rien qui puisse échouer, rien qui puisse pister l'appelant d'un artisan. R21 vérifie
l'absence de `<script>` et de `http://` dans la page.

Le formulaire poste sur la **même URL**, donc ça marche sans JavaScript, partout.

**Quatre états, tous rendus en pages lisibles** (plus aucune erreur brute) :
- proposition (200) : entreprise, créneau, un bouton de 52 px ;
- confirmée (200) ;
- lien inconnu **ou déjà utilisé** (404) ;
- créneau périmé (410 en consultation, 409 en validation).

**La décision d'UX la plus utile de cette brique.** L'usage unique du jeton reste intact,
mais un client qui recharge sa page après avoir validé tombait sur un « lien invalide » —
il pouvait croire que sa validation avait échoué. Le texte du 404 dit désormais : « Si vous
venez de valider, **c'est bien pris en compte** et l'artisan a été prévenu. » Le même texte
sert au lien inconnu, donc on ne renseigne pas un curieux tout en rassurant le client.
R21 le vérifie.

**Deux erreurs de ma part attrapées par le test.**
1. J'asseyais l'assertion sur `rdv.creneau["label"]`, l'objet local **d'avant** la
   reproposition. Remplacé par une assertion plus utile : la page doit montrer le NOUVEAU
   créneau et **pas** l'ancien — afficher au client le créneau qu'on remplace serait une
   vraie confusion.
2. Le `html.escape` transformait l'apostrophe de « aujourd'hui », ce qui a révélé le
   point 1. L'échappement est le bon comportement ; c'était l'assertion qui était naïve.

Suite : **27 PASS**.

### 24/08 — boîte de validation artisan : le produit devient démontrable

C'est « LA fonction » de la spec §6, et il n'y avait aucun moyen de la déclencher sans
`curl`. Maintenant Julien ouvre une page sur son téléphone, voit ses RDV en attente avec
score et raisons, et valide, refuse ou repropose. **Sans JavaScript**, sans ressource
externe, avec les sélecteurs de date et d'heure natifs du téléphone.

**La décision de conception qui compte, et elle vient d'une question de Geoffrey.** Je
proposais un « lien magique » par notification — c'est-à-dire un jeton de capacité dans
chaque SMS, chacun donnant accès à des données client. Sa question (« à terme ils auront
bien des comptes, non ? ») a montré que je résolvais un problème trop étroit. La bonne
réponse est une **session longue sur l'appareil** : Julien valide plusieurs fois par jour,
il se connecte rarement. Et une fois la session posée, **les liens de notification
redeviennent des URL banales** — la couche comptes SUPPRIME du travail au lieu d'en ajouter.

Corollaire consigné : la **méthode** de connexion (code SMS, Google, mot de passe) devient
un détail interchangeable au-dessus de la session. Ce qui compte est qu'elle soit simple le
jour rare où elle sert.

**Fait.**
- `session.py` + migration 006 (`session_artisan`) : 32 octets d'aléa, **empreinte SHA-256
  seule en base**, expiration appliquée PAR LE DÉPÔT (impossible d'oublier de la vérifier),
  révocation à la déconnexion. Cookie `HttpOnly`, `SameSite=Lax`, `Secure` (désactivable
  pour les tests en HTTP).
- `pages.py` : boîte de validation et écran de connexion. Actions en POST + redirection 303,
  pour qu'un rechargement ne rejoue pas la validation.
- L'authentification artisan accepte **deux voies** : jeton porteur (API, future app mobile)
  ou cookie de session (navigateur). Un lien ouvert depuis un SMS ne peut pas porter d'en-tête.
- `/app` sans session rend la **page de connexion**, pas un code d'erreur nu : un artisan
  dont la session a expiré doit voir un écran utilisable.
- Test **R24** : session, contenu de la page, absence de JS et de ressource externe,
  validation et reproposition depuis le navigateur, révocation côté serveur à la
  déconnexion, étanchéité entre artisans. Contrat étendu aux sessions et **vérifié sur
  Postgres** — sinon leur SQL n'aurait jamais tourné.

**Dette assumée et datée.** `POST /connexion` accepte encore le **jeton d'artisan du
registre fichier**. Faire saisir un secret de longue durée dans un champ est acceptable pour
deux artisans de test, **pas pour des clients payants**. À remplacer par un code reçu par
SMS, avec la table `artisan` — c'est la brique suivante.

Suite : **28 PASS**. Postgres vert (via le pooler).

### 24/08 — bug réel : connexion en boucle depuis le téléphone

**Symptôme** (Geoffrey, test réel sur `http://192.168.x.x:8000`) : le jeton est accepté,
mais on retombe indéfiniment sur la page de connexion.

**Cause.** `serveur.py` appelait `creer_app()` **sans raccorder `cookie_secure`**, donc le
défaut `True` s'appliquait : le cookie partait avec l'attribut `Secure` et le navigateur le
jetait en HTTP. `localhost` est une exception chez Chrome, **mais pas une IP de réseau
local** — le paramètre existait, il n'était simplement branché nulle part.

**Le plus instructif est pourquoi R24 ne l'a pas vu.** `TestClient` **n'applique pas**
l'attribut `Secure` : il renvoie le cookie quand même. Un test qui se fie au comportement du
client passe donc sur PC pendant que le téléphone échoue. Le test doit inspecter
**l'en-tête `Set-Cookie` lui-même**.

**Corrigé.**
- `RELAIS_COOKIE_SECURE`, lue dans `serveur.py` et passée à `creer_app`. Défaut `true`, et
  **seul le mot exact « false » désactive** : `flase`, `0`, `False!` laissent le cookie en
  `Secure`. Fail-safe volontaire — la production ne doit pas pouvoir régresser par
  étourderie. Le serveur avertit bruyamment au démarrage quand l'attribut est désactivé.
- R24 vérifie l'en-tête `Set-Cookie` dans **les deux modes**, plus `HttpOnly` et
  `SameSite=Lax` qui ne dépendent d'aucun mode.
- Vérifié que le test attrape bien le défaut d'origine : en rejouant « `creer_app` appelé
  sans `cookie_secure` », R24 échoue.

**Leçon.** Un test qui passe par un client d'intégration ne teste que ce que ce client
applique. Ici, la propriété à vérifier n'était pas « la session marche » mais « l'en-tête
porte les bons attributs » — et seule la seconde formulation attrape le bug.

Suite : **28 PASS**.

### 24/08 — le même bug une seconde fois : je devinais au lieu de rendre visible

**La cause était triviale** : `RELAIS_COOKIE_SECURE` était absent du `.env` racine. Je
l'avais documenté dans `.env.example` **sans le dire explicitement**, et sans rien pour
rendre l'état observable. Deux tours de diagnostic perdus sur une ligne manquante.

**Ce qui était vraiment en cause : rien ne montrait l'état.** L'avertissement ne s'affichait
que lorsque l'attribut était désactivé — donc son absence pouvait signifier « configuration
sûre » **ou** « réglage non pris en compte ». Un état qu'on ne voit que lorsqu'il est anormal
ne se distingue pas d'un réglage ignoré.

**Corrigé, sur trois plans.**
- Le serveur annonce le réglage **à chaque démarrage**, valeur brute comprise :
  `cookie de session : Secure=False (RELAIS_COOKIE_SECURE='false')`.
- `/sante` l'expose : vérifiable depuis le téléphone en dix secondes, sans aller-retour.
- La page de connexion **diagnostique** selon la cause : « aucun cookie reçu » renvoie vers
  l'attribut Secure et `RELAIS_COOKIE_SECURE` ; « cookie inconnu » dit session expirée. Les
  confondre coûtait un tour.
- R24 verrouille les deux messages **et** l'exposition dans `/sante` : un diagnostic non
  testé pourrit.

**Leçon, la troisième du même genre aujourd'hui.** Après le repli de connexion qui ne vivait
que dans le harnais de test, et l'attribut `Secure` que `TestClient` n'applique pas : quand
un réglage décide qu'une chose marche ou non, **le rendre observable vaut mieux que le
documenter**. J'ai passé deux tours à supposer au lieu d'une minute à instrumenter.

Suite : **28 PASS**.

### 24/08 — connexion OK depuis le téléphone, et un défaut que seul l'usage révèle

`POST /connexion` → 303, `GET /app` → **200**. La boîte de validation s'ouvre sur le
téléphone. Mais le premier tap réel a donné **409 Conflict** sur une reproposition.

**Cause, vérifiée en base et non devinée** : le RDV était `en_attente_validation` avec une
échéance à 11:00, alors qu'il était 15:23 — **échu depuis 4 h 23**. Le domaine avait raison
de refuser. Ce sont deux autres choses qui avaient tort.

**1. La boîte affichait des RDV sur lesquels l'artisan ne peut plus rien.**
`rdvs_en_attente()` rend les RDV NON TERMINAUX, échus compris — et le worker d'expiration ne
passe qu'à intervalles, donc il existe toujours une fenêtre pendant laquelle un RDV échu est
encore là. La page proposait donc des boutons qui ne pouvaient qu'échouer.

Choix retenu : **les garder visibles, mais sans boutons**, avec « Délai dépassé — le client
est prévenu et le créneau libéré. Rappelez-le si vous voulez le récupérer. » Les masquer
serait pire : l'artisan doit savoir qu'il a laissé filer un lead. Et l'ordre change — les
décidables d'abord, le plus pressé en tête, les échus ensuite.

**2. Le refus s'affichait en JSON brut.** Après un tap sur un téléphone,
`{"detail":"RDV ... échu depuis ..."}` est illisible. Toute action refusée par le domaine
rend maintenant une page, avec le motif venu du domaine et un lien de retour. Même défaut
que la page client avant sa correction — je l'avais réparé d'un côté, pas de l'autre.

**R24 verrouille les deux** : présence du signalement, absence du bouton, et refus rendu en
HTML avec le lien de retour.

**Leçon.** Aucun test ne pouvait trouver ça, parce que tous mes scénarios créaient des RDV
dans les temps. C'est le RDV **oublié depuis quatre heures** — une donnée réelle, pas un cas
construit — qui a révélé le trou. Les jeux d'essai propres ne produisent pas l'état sale que
la production produit toute seule.

Suite : **28 PASS**.

### 24/08 — les fuseaux : la dette n°1 était deux pannes, pas une

**Fait.** Le domaine passe aux **instants tz-aware en UTC**, le schéma en `timestamptz`
(migration 007, appliquée sur Supabase). Doctrine et outils dans un module dédié,
`relais_proto/temps.py` ; règle n°7 de `CLAUDE.md` ; test **R25**.

**Ce que j'ai trouvé en ouvrant le sujet.** Le journal notait une panne — « une échéance
posée la veille du basculement vaut 23 h ou 25 h ». Il y en avait **deux**, et la seconde
était la plus grave :

1. **Une durée fausse.** `depuis + 24 h` sur une pendule vaut 23 heures réelles le dernier
   dimanche de mars. L'artisan à qui on promet 24 heures en perd une.
2. **Un ordre ambigu.** Le dernier dimanche d'octobre, 02h00–02h59 arrive **deux fois**.
   `maintenant >= expire_a` pouvait donc être vrai, puis redevenir faux. Un RDV
   **dé-expiré** — en contradiction frontale avec l'invariant n°1 de `rdv.py` (aucune
   sortie d'un état terminal) et avec la décision verrouillée le 23/08 : « l'échéance fait
   foi, pas le passage du worker ». Deux heures par an, cette décision était fausse.

Le cas concret que R25 écrit : l'échéance tombe à la **seconde** occurrence de 2 h 30,
l'artisan tape à la **première**. Il est dans les temps d'une heure pleine. Le code naïf
lisait deux fois « 02:30 » et lui refusait sa décision.

**Ce qui était déjà sain, par chance plus que par choix.** Les créneaux prononcés au
client (`{date, de:"08:00", a:"10:00", label}`) sont des **chaînes** dans un `jsonb`,
jamais des colonnes datetime : « demain entre 08h et 10h » ne pouvait pas dériver. Et la
règle n°2 de `rdv.py` — l'horloge est toujours un paramètre — laissait exactement **deux**
points d'entrée à convertir, `api.py` et `worker.py`. Une règle écrite pour la testabilité
a payé sur un sujet qu'elle ne visait pas.

**Décidé.**

- **Instants en UTC, heures de pendule dans le fuseau de l'artisan** (`cfg["fuseau"]`,
  défaut `Europe/Paris`). Restent des heures de pendule, et doivent le rester : la plage de
  silence 21h–08h, les heures ouvrées, la fenêtre d'urgence, les libellés de créneau.
- **tz-aware plutôt qu'une convention « naïf = UTC ».** Python refuse de comparer un naïf
  et un aware : un chemin oublié lève une `TypeError` bruyante au lieu de dériver d'une
  heure en silence. La bascule l'a prouvé tout de suite — la suite a planté au premier
  calcul d'heures ouvrées, exactement là où il fallait.
- **Jamais d'arithmétique sur un aware en heure locale.** `paris_aware + timedelta(24 h)`
  ajoute 24 h à la *pendule* : c'est le piège d'origine reproduit avec un objet aware.
  Tout circule en UTC, la conversion n'a lieu qu'aux bords.
- **Le fuseau est une config d'artisan, pas une constante.** Le jour où un artisan est à
  La Réunion, ça doit se lire comme un réglage, pas comme un bug. Vérifié à la
  construction du `Registre` : « Europe/Pari » refuse de démarrer au lieu de lever en
  plein appel.
- **Ambiguïté et trou : choix explicites.** Heure inexistante (saut de mars) → l'instant
  tombe après le saut. Heure répétée (octobre) → première occurrence. Une fin de plage de
  silence s'applique ainsi au plus tôt : on ne fait pas attendre un client parce que la
  pendule bégaie. Postgres tranche pareil dans la migration 007 — c'est le point.

**Migration.** `at time zone 'Europe/Paris'` sur chaque colonne : les valeurs en base
étaient de l'heure locale, un cast nu les aurait prises pour de l'UTC et décalées de deux
heures sans rien dire. Même précaution côté blobs : `temps.depuis_iso` relit un horodatage
naïf (état de conversation écrit avant aujourd'hui) comme de l'heure de Paris. Repli
supprimable quand plus aucun blob d'avant le 24/08 ne circulera. La session Postgres est
fixée à UTC : deux machines ne doivent pas lire la même ligne avec deux offsets.

**R25 a été écrit avant le correctif** (règle n°4) et **éprouvé par mutation** : six
erreurs de conception réintroduites, dont l'arithmétique sur une pendule locale, la plage
de silence calculée en UTC, et les blobs relus comme de l'UTC. Quatre tuées directement ;
une cinquième (l'instant naïf accepté) ne tombe qu'en retirant les *deux* gardes, ce qui
est de la défense en profondeur et non un trou ; la sixième (heures ouvrées calculées sur
la date UTC) est un **mutant équivalent** — l'algorithme se rattrape par son `max()`.
Noté ici pour ne pas la re-chercher : elle ne peut pas être tuée, et `temps.en_local` reste
la bonne expression de l'intention.

**Ce que ça ne couvre pas.** Le contrôle de fuseau porte sur le registre, pas sur les
fichiers de config lus ailleurs. Et `relais_base_de_test.autorise_le` (table du harnais de
test, pas du domaine) reste en `timestamp` : hors périmètre, signalé pour ne pas passer
pour un oubli.

Suite : **29 PASS**, contrat Postgres rejoué contre Supabase après migration 007.

### 24/08 — le nom de l'appelant : le correctif évident était le mauvais

**Fait.** L'extraction du nom dans `MockLLM` est refaite et couverte par **R26**. La ligne
« rate `Je m'appelle X` » disparaît du bloc ÉTAT, où elle traînait depuis le 22/08.

**Le piège.** Le défaut noté était « regex sans `IGNORECASE` ». Ajouter `re.IGNORECASE`
paraissait donc être le correctif — c'était une **régression**. La regex d'origine était :

    (?:je m'appelle|c'est) (?:m\.|mme|madame|monsieur)?\s*([A-ZÉÈ][a-zé-]+)

`[A-ZÉÈ]` n'y sert pas qu'à décrire un nom : il fait office de **filtre de
capitalisation**, seul garde-fou contre l'alternative `c'est`. En insensible à la casse, ce
garde-fou tombe, et six phrases sur dix produisent un faux nom :

    nom='bien'    <- Oui c'est bien ça
    nom='parfait' <- Le premier créneau c'est parfait, je suis chez moi quand vous voulez
    nom='urgent'  <- c'est urgent
    nom='en'      <- C'est en cours là, ça goutte dans le placard
    nom='Nogent-sur-Marne' <- C'est Nogent-sur-Marne
    nom='Julien'  <- C'est Julien qui m'a donné votre numéro

Les deux premières sont des lignes **de nos propres scénarios de test**. Le correctif
d'une ligne aurait donc empoisonné la suite en la faisant passer au vert.

**Pourquoi ça méritait mieux qu'un rustine de test.** `MockLLM` n'est pas qu'un double :
c'est le **chemin de dégradation en production** (`ResilientLLM`). Quand l'API LLM tombe,
c'est lui qui extrait. Et `nom` n'est pas dans `OVERWRITABLE` : le premier nom capté est
**définitif**. Un faux positif au premier tour part ensuite dans le push à l'artisan —
« Nogent a validé le créneau ». D'où la règle retenue : **dans le doute, pas de nom.** Un
« un client » se lit ; un mauvais nom est une erreur affichée avec aplomb.

**Décidé.**

- **On ne s'appuie plus sur la majuscule mais sur un introducteur explicite.** La casse
  n'est pas un signal fiable : un moteur de transcription vocale rend aussi bien
  « je m'appelle garcia ». `je m'appelle`, `mon nom est`, `au nom de`, `X à l'appareil`.
- **`c'est` nu est exclu**, et c'est le cœur du correctif : c'est l'une des tournures les
  plus fréquentes du français parlé. Il n'est accepté que suivi d'un titre
  (« c'est Monsieur Diallo »). Conséquence assumée : « C'est Garcia » ne donne pas de nom.
  Le coût est un nom manqué, c'est-à-dire la panne acceptable.
- **Le contexte est enfin lu.** « Garcia, 06 12 34 56 78 » n'a aucun introducteur : il
  n'est lisible que parce que l'agent vient de demander « à quel nom ? ». `MockLLM`
  ignorait purement et simplement le `context` que l'interface lui passe déjà — le vrai
  LLM, lui, s'en sert. Une exigence de forme (virgule, numéro ou fin de phrase) évite que
  « Non je préfère pas donner mon numéro » devienne nom='Non'.
- **Jeu de caractères Unicode** : Lefèvre, Dupont-Martin, D'Angelo, Müller passent. Ils
  échouaient tous avec `[a-zé-]`, qui n'admettait qu'un seul accent de toute la langue.

**Ce que ça débloque.** Le chemin « nom connu » des messages artisan n'était jamais
exercé : tous les leads mock sortaient sans nom, donc tous les gabarits rendaient la
branche « un client ». R26 vérifie maintenant de bout en bout qu'un scénario qui donne un
nom produit « Garcia » dans la relance.

**Mutation : 6/6.** Dont le correctif naïf lui-même, `c'est` nu accepté, le contexte
ignoré, et le jeu de caractères sans accents. Le filet `_PAS_UN_NOM` a d'abord **survécu** —
aucun cas ne l'exerçait, la règle de forme arrêtait tout. Ce n'était pas du code mort mais
un test manquant : une réponse d'un seul mot (« Non », « Merci ») passe la forme et n'est
arrêtée que par lui. Cas ajoutés, mutation tuée.

Suite : **30 PASS**.

---

## Session du 25/08/2026 — le Sender ID ne dépendait de rien de ce que je croyais

**Décisions prises avec Claude (Cowork) les 24–25/08, consignées ici pour qu'elles fassent
foi.** Cette entrée corrige explicitement une affirmation fausse produite le 24/08 en
séance de code.

### La correction, d'abord

> ❌ **PÉRIMÉ — ne pas réutiliser :** « le Sender ID attend un premier artisan réel, qui
> attend la voix ; la chaîne est voix → numéro → artisan → Sender ID ».

Ce raisonnement partait d'une prémisse non vérifiée : que l'expéditeur déclaré serait celui
de l'ARTISAN (`sms.expediteur = "DupontChauf"` dans sa config), donc qu'il faudrait le Kbis
d'un artisan réel. La décision actée est l'inverse : **un expéditeur UNIQUE, déclaré sous
notre propre société.** Le Sender ID n'attend donc ni artisan, ni voix, ni numéro.

Quatre raisons retenues pour l'expéditeur unique :

1. **Échelle des justificatifs** : un Kbis à fournir, pas un par artisan.
2. **Réputation cumulée** : un seul expéditeur qui se construit une histoire chez les
   opérateurs, au lieu de N expéditeurs neufs et suspects.
3. **Les gabarits le permettent déjà** : les deux SMS clients ouvrent par « Bonjour, c'est
   {nom_entreprise} » — l'artisan est nommé DANS le message, pas seulement dans
   l'expéditeur. Vérifié dans `messages.py` : aucun des textes clients ne dépend de qui
   signe l'envoi.
4. **Honnêteté vis-à-vis de l'opérateur** : c'est nous qui émettons, techniquement et
   juridiquement. Déclarer la marque d'un artisan reviendrait à dire autre chose.

Le point restant avec le cousin est le **positionnement** (produit visible vs marque
blanche), pas la faisabilité.

### Ce que le Sender ID attend RÉELLEMENT

a) le **nom commercial** — décision du cousin, et information nouvelle : **le nom final ne
   sera pas « Relais »**, qui reste le nom de code interne ;
b) la **structure juridique** au nom aligné — le Kbis est le justificatif demandé par OVH ;
c) le **domaine** assorti.

C'est-à-dire : un seul goulot, le nom.

### DupontChauf supprimé

Geoffrey a retiré l'expéditeur en validation chez OVH. Refus probable (entreprise fictive,
aucun justificatif à produire) et surtout plus aucune valeur de test : le numéro court
couvre tous les besoins actuels. Rien à regretter — l'hypothèse d'API OVH avait déjà été
confirmée le 24/08 par un envoi réel.

### Périmètre réel du besoin Sender ID, affiné

Seuls les SMS **contenant une URL** sont bloqués en numéro court. Vérifié dans le
catalogue : un seul gabarit porte un `{lien}`, `reproposition_client`. Tout le reste —
`expiration_client`, les deux messages artisan, et le futur code de connexion à 6 chiffres
— passe en numéro court **dès aujourd'hui**.

Conséquence stratégique : une bêta sur le flux nominal ne dépend pas du Sender ID.

⚠️ **Mais elle dépend d'autre chose, découvert en vérifiant ce point** — voir « le trou »
ci-dessous.

### Contraintes AF2M 2026 (sources consultées le 25/08)

À consigner pour le choix du nom :

- **11 caractères maximum** ;
- **alphanumériques latins uniquement** — ni espace, ni caractère spécial ;
- déclaration **en minuscules** ;
- **termes génériques interdits** comme expéditeur : RDV, ALERTE, LIVRAISON, PAIEMENT… ;
- l'expéditeur doit correspondre au **nom commercial** ou à une marque dont on a la
  titularité.

### OAuth Google : NE PAS lancer

Contrairement au plan du 24/08. Deux raisons :

1. la vérification exige nom d'app + domaine vérifié + politique de confidentialité
   hébergée — elle attend donc **la même décision de nom** que le Sender ID ;
2. le choix du premier calendrier à brancher (Google, Outlook, ou aucun) sera tranché par
   les **interviews terrain** du cousin — la question est ajoutée à sa liste.

Rappel utile, contre la tentation de traiter le calendrier comme urgent : `CalendarStub`
couvre déjà le cas de l'artisan **sans agenda numérique**, qui n'est pas un cas dégradé
mais probablement le cas courant. Le calendrier externe est un **anti-double-réservation**,
pas une condition d'existence du produit.

### Document « décisions côté cousin »

Produit et transmis, en 5 blocs : nom commercial (goulot unique), structure juridique,
positionnement de l'expéditeur unique, questions terrain (agenda utilisé, Android/iOS,
acceptation d'un expéditeur au nom du produit, délais 24 h/2 h, prix annoncé), et
bêta/prix/politique de confidentialité. **Pas encore versionné** : à déposer dans `docs/`
si on veut qu'il fasse foi ici aussi.

### Le trou, trouvé en vérifiant le point « bêta possible »

**La boucle nominale n'envoie rien au client.** L'agent promet pourtant, verbatim et sans
échappatoire (`engine.py`, phrase du script) :

> « Vous recevrez un SMS de confirmation de Julien d'ici 2 heures. »

Or quand l'artisan tape **Valider**, `api._decider` écrit le RDV et rend la réponse — **aucun
message n'est mis en file**. Idem sur **Refuser**. Le catalogue ne contient que quatre
gabarits, et aucun `confirmation_client` :

| Chemin | Ce que le client reçoit |
|---|---|
| L'artisan valide | **rien** ❌ — alors qu'on le lui a promis à l'oral |
| L'artisan refuse | **rien** ❌ |
| L'artisan repropose | `reproposition_client` ✅ (avec lien) |
| L'échéance passe | `expiration_client` ✅ |

Les deux chemins couverts sont les chemins d'ÉCHEC. Le chemin nominal — celui qui
justifie le produit — est muet. Ça n'a jamais été vu parce que tous les tests vérifient la
transition d'état et la file, pas l'écart entre **ce que l'agent promet à l'oral** et ce
que le système envoie ensuite.

Donc : la bêta sur le flux nominal est bien indépendante du Sender ID, mais elle est
bloquée par ce gabarit manquant. C'est petit (un template + un branchement + un test), et
c'est à faire avant la connexion par code SMS.

### Deux autres conséquences code, vérifiées

- **« Relais : » est EN DUR** dans `confirmation_artisan` et `expiration_artisan`. Puisque
  le nom final ne sera pas « Relais », il doit devenir une **variable de config produit**.
  Et le pire-cas de R23 devra alors être joué avec un nom de **11 caractères**, la limite
  AF2M. Note : le nom du produit n'apparaît dans **aucun** SMS client — il n'y a donc pas
  d'enjeu de coût côté client, seulement côté messages artisan si ceux-ci deviennent un
  jour des SMS de repli.
- **`sms.expediteur` est lu dans la config ARTISAN** (`envoi_ovh.py` : « sms.expediteur
  absent de la config artisan »). Avec un expéditeur unique, ce réglage doit remonter au
  niveau produit — sinon chaque artisan pourrait déclarer le sien, ce qui contredit
  frontalement la décision actée.

### Prochaine brique code, confirmée

**Connexion par code SMS + table `artisan`** (avec l'état d'abonnement, pour la facturation
future). Débloquée à 100 % : un code à 6 chiffres n'a pas d'URL, donc le numéro court
suffit. Précédée du `confirmation_client` ci-dessus, qui est plus court et plus urgent.

**Le spike VOIX reste à discuter en session dédiée avec Claude (Cowork) avant tout
engagement — ne pas l'ouvrir seul.**

### 25/08 — le chemin nominal parle enfin

**Fait.** Gabarit `confirmation_client`, branché sur les deux issues décidées par
l'artisan, et **R27** — une classe de test qui manquait.

**Le texte.** « Bonjour, c'est {nom_entreprise}. C'est confirmé : {prenom} passe
{creneau}. » Il nomme l'entreprise ET le patron : depuis la décision d'expéditeur unique,
l'expéditeur du SMS ne dit plus au client de qui vient le message, c'est donc au texte de
le faire. Pire cas R23 : 113 caractères, 1 segment GSM-7, **47 de marge**. Aucune URL —
il part donc en numéro court dès aujourd'hui, sans attendre le Sender ID.

**Le refus aussi.** L'artisan qui refuse laissait le client attendre un rendez-vous qui
n'aurait pas lieu — la même promesse rompue, en pire. Il reçoit maintenant `repli_client`,
le texte déjà écrit pour l'expiration : de son point de vue c'est la même chose (le créneau
n'est pas retenu, on le recontacte), et les deux issues sont exclusives, donc la clé
d'idempotence existante reste correcte.

**Une trouvaille en passant : `rdv_valide` était du code mort avec une intention.**
`guards.check_output` porte depuis le début un paramètre `rdv_valide` qui autorise le mot
« confirmé » — et `messages._texte` le passait en dur à `False`. Personne ne s'en était
jamais servi, parce que le seul message légitime pour le lever n'existait pas. La
confirmation client est cet appelant : c'est le SEUL texte du produit où « confirmé » est
permis, et seulement parce que l'artisan vient de valider. R27 exige les deux sens — que le
texte passe avec `rdv_valide=True`, et qu'il serait **refusé** sans.

**Ce que R27 verrouille, et pourquoi c'est une classe nouvelle.** Tous les tests
précédents vérifient des transitions d'état et le contenu de la file. Aucun ne relisait la
phrase prononcée à l'appelant pour la confronter aux faits — c'est exactement pour ça que
le trou a vécu depuis le début du projet. R27 tient les deux bouts : il vérifie d'abord que
l'agent dit bien « SMS de confirmation » dans le transcript, puis que chaque issue produit
le bon message. Si la phrase du script change, le test le dit.

Il exige aussi : le bon destinataire (le numéro confirmé par l'appelant, pas un autre), pas
d'URL, 1 segment GSM-7, et **le compte exact** de SMS clients — un SMS de trop est un SMS
payé et subi.

**Décidé : pas de SMS quand le client confirme par le lien.** Il vient de taper et lit la
page de confirmation à l'instant même ; le lui réécrire serait un crédit dépensé pour lui
apprendre ce qu'il a sous les yeux. Noté en commentaire dans `api.confirmer`, là où un
futur « correctif » créerait le doublon.

**Effet de bord assumé sur R24.** Sa validation depuis la page met désormais un SMS en
file, ce qui cassait une assertion « exactement 1 message client ». Elle exige maintenant
**2 messages, dont exactement 1 avec lien** — plus stricte qu'avant, pas plus laxiste.

**Mutation : 5/5.** Dont le trou d'origine (aucun envoi), un refus qui enverrait la
confirmation (le client se déplacerait pour rien), le garde-fou `rdv_valide` non levé, une
URL glissée dans le texte, et la confirmation envoyée à l'artisan au lieu du client.

**Ce qui reste ouvert, et qui est connu.** L'écriture du RDV et la mise en file ne sont pas
atomiques : un process tué entre les deux perd le SMS. C'est le même compromis que pour la
reproposition, et il est retenu dans le même sens — mieux vaut un SMS perdu, rattrapable
par un humain, qu'un SMS envoyé pour un RDV qui ne serait pas enregistré. Un worker de
rattrapage (les RDV validés sans message associé) serait la vraie réponse ; il attend un
besoin réel.

Suite : **31 PASS**, contrat Postgres toujours vert.

### 25/08 — connexion par code SMS : le champ « jeton » disparaît

**Fait.** Table `artisan` (migration 008, FK sur cinq tables), puis connexion par **code à
6 chiffres reçu par SMS** (migration 009, R28). L'écran qui faisait saisir un secret de
longue durée dans un champ n'existe plus.

**Ce que ça ferme.** La dette n°7 (registre fichier avec jetons de dév publics) et l'écran
de connexion provisoire, tous deux ouverts depuis le 23/08.

### La table `artisan` : deux choix de schéma contre-intuitifs

Les deux sont imposés par les données déjà en base, pas par le goût :

- **`id` en `text`, pas en `uuid`.** Les colonnes `artisan_id` portent déjà « art-dupont » :
  une clé en uuid rendait toute reprise impossible. L'identifiant lisible se révèle un
  avantage en exploitation — « artisan art-dupont inconnu » se lit sans jointure.
- **`numero_relais` et `telephone` NULLABLES**, ce qui surprend pour des champs aussi
  essentiels. C'est la condition pour poser les FK sur des données existantes : la
  migration crée d'abord une ligne par `artisan_id` déjà référencé, dont elle ne connaît en
  SQL que l'identifiant. Ces lignes portent `etat_abonnement = 'a_reprendre'`, et le
  registre les écarte **en le disant** au démarrage. Vérifié en vrai : `art-martin`, qui
  avait des données mais aucune graine, a été récupéré exactement ainsi.

Les FK sont posées dans une boucle conditionnelle : **les migrations sont rejouées en
entier** à chaque `--migrer`, et un `add constraint` nu passerait une fois puis casserait
tout. Rejouée deux fois pour le vérifier.

`on delete restrict` est volontaire : on ne supprime pas un artisan qui porte des
rendez-vous ou des messages — ce sont des engagements envers des clients. Une résiliation
se marque dans `etat_abonnement`, elle n'efface rien.

### Le code SMS : la sûreté ne vient pas de la longueur

Six chiffres, c'est un million de possibilités — confortable pour un humain sur un
chantier, dérisoire pour une machine. Trois propriétés compensent, et chacune est
verrouillée par R28 :

1. **le code meurt vite** (10 minutes) ;
2. **les essais sont comptés** (3), et le code meurt avec eux ;
3. **un seul code vivant par artisan** — d'où la clé primaire sur `artisan_id` et non sur
   l'empreinte. Sans ça, chaque demande ajouterait une cible, et en demander mille
   donnerait mille chances au lieu de trois.

S'y ajoutent un **frein au renvoi** (60 s : chaque code est un SMS facturé et une
notification chez quelqu'un — sans frein, un tiers fait sonner le téléphone d'un artisan à
nos frais) et l'**absence d'énumération** : la page répond exactement la même chose pour un
numéro connu et pour un inconnu. Ce dernier point protège nos clients, pas nous : sinon
n'importe qui peut demander à cette page si tel numéro est celui d'un de nos artisans.

L'essai est **consommé avant la comparaison**. Un processus tué au mauvais moment ne doit
pas offrir une tentative gratuite — c'est tout ce qui sépare six chiffres d'un secret
devinable.

### Un bug trouvé par le test, pas par la relecture

La clé d'idempotence du SMS dérivait d'abord de **l'horodatage à la seconde**. Ça paraît
marcher et ça ne marche pas : deux demandes dans la même seconde rendent le PREMIER
message, donc l'ANCIEN code, alors que la base porte déjà l'empreinte du nouveau —
l'artisan reçoit un code que le système refusera. Trouvé en rejouant deux connexions
rapprochées dans R24. La clé dérive maintenant de l'**empreinte du code** : un code donné a
un message et un seul, un code neuf a toujours le sien.

### Envoi immédiat, et une leçon réapprise

Un code qui arrive au prochain passage du cron n'est pas un code de connexion. L'API prend
donc un `Envoyeur` injecté et expédie **ce message seul** (`Expediteur.passer(seulement=…)`)
— surtout pas la file entière : un artisan qui se connecte déclencherait sinon tous les SMS
clients en attente, hors du cron et hors de tout contrôle de débit. La file reste la source
de vérité et le worker rattrape si l'envoi direct échoue.

Le choix du fournisseur (`RELAIS_SMS`) a été **remonté dans `envoi.choisir_envoyeur`**,
partagé par le serveur et le worker. Même leçon que le 24/08 avec `resoudre_connexion` :
une logique de composition qui ne vit que dans un point d'entrée laisse l'autre diverger en
silence.

### Effets sur les tests existants

- **R23** : sa convention de nommage (« `*_client` part en SMS ») est remplacée par une
  **liste explicite**. Le code de connexion est un SMS envoyé à l'ARTISAN : la règle
  déduite du nom laissait passer sans contrôle de coût le seul message que tout artisan
  reçoit à chaque connexion.
- **R24** : se connecte désormais comme un humain — demande, lecture du code **dans le
  SMS**, saisie. Aucun test ne va chercher le code en base : il n'y est pas, et c'est
  précisément la propriété à préserver.
- Le contrôle des attributs de cookie a dû être restructuré : `httpx` refuse d'envoyer un
  cookie `Secure` sur du HTTP — donc une connexion complète en `cookie_secure=True` est
  impossible en test, exactement comme dans un navigateur. C'est le bug du 24/08 qui se
  rejoue, correctement cette fois. Le test repose le cookie à la main pour lire l'en-tête
  émis sans éprouver le transport, et contrôle maintenant **les deux** cookies.

**Mutation : 7/8 sur R28.** Le survivant est le plafond d'essais, doublé par la suppression
du code au troisième échec : en retirant les DEUX gardes, R28 tombe. Défense en profondeur,
pas trou de test.

**Reste ouvert.** Le jeton porteur survit pour l'API et la future app mobile : c'est aussi
le filet si le SMS ne part pas (crédits épuisés, fournisseur en panne) — sans lui, une
panne SMS nous enfermerait dehors. Et `semer_artisans.py` reste le seul chemin d'écriture
du registre : il faudra un vrai onboarding, pas un script.

Suite : **32 PASS**, contrat Postgres vert contre les deux migrations.

### 25/08 — le nom du produit devient un réglage, avant même d'être connu

**Fait.** `config/produit.json` + `relais_proto/produit.py` + **R29**. Le jour où le cousin
tranche le nom, c'est **une ligne à changer**, dans un fichier, une fois.

**Pourquoi maintenant, justement parce qu'on ne connaît pas le nom.** C'est le seul moment
où ce travail a du sens : le faire après aurait été une chasse dans les gabarits, sous la
pression d'une déclaration en attente.

### Deux défauts, et le second était le plus grave

1. **« Relais » était en dur dans trois gabarits** — dont `code_connexion_artisan`, ajouté
   la veille : la dette se creusait pendant qu'on la constatait.
2. **`sms.expediteur` vivait dans la config de chaque ARTISAN**, ce qui contredisait
   frontalement la décision actée du 25/08 : un expéditeur **unique** déclaré sous notre
   société. En l'état, chaque artisan aurait déclaré le sien. Ce n'était pas une dette de
   confort mais un **écart entre le code et une décision verrouillée**.

### La séparation retenue

- **config ARTISAN** (`config/dupont.json`) : ce que l'agent sait de LUI — tarifs, zone,
  horaires, délais. Elle lui appartient.
- **config PRODUIT** (`config/produit.json`) : qui NOUS sommes — le nom affiché dans les
  SMS qu'il reçoit, et l'expéditeur déclaré chez l'opérateur. Il ne peut rien y régler.

La fusion se fait **au chargement du registre** (`produit.appliquer`), pas en passant un
second argument à chaque constructeur de message : `cfg` devient « tout ce que le système
sait pour cet artisan », ce qui était déjà son rôle. Aucune signature existante n'a changé.

### Les contraintes AF2M sont encodées, plus seulement écrites

`produit.valider_expediteur` refuse au **démarrage** : plus de 11 caractères, tout ce qui
n'est pas alphanumérique latin (espace, accent, tiret), et les termes génériques
(`rdv`, `alerte`, `livraison`, `paiement`…). Un nom qui ne passerait pas la déclaration doit
être refusé tout de suite, pas découvert 72 heures après le dépôt du dossier. La règle
vivait dans le journal depuis ce matin ; elle vit maintenant dans le code.

Corollaire : **le pire cas de R23 se joue désormais avec un nom de 11 caractères**
(« Chantierpro »), la limite AF2M — puisque le nom affiché et l'expéditeur désigneront la
même marque, il n'y a pas de raison que l'un dépasse l'autre.

### Détails qui comptent

- `sms.expediteur` a été **retiré** de `config/dupont.json` et de la spec. Le laisser
  traîner ferait croire qu'il est réglable, et le premier onboarding le remplirait pour
  rien. R29 vérifie qu'il n'y revient pas.
- Sans config produit, l'envoi est refusé par un échec **définitif** : aucun passage de
  worker ne réparera une config manquante, et signer un SMS de rien serait pire que ne pas
  l'envoyer.
- La spec artisan portait encore l'arbitrage « sender alphanumérique vs SMS
  bidirectionnel », tranché le 23/08. Nettoyé au passage.

**Mutation : 7/7.** Dont le retour du nom en dur, le nom redevenu une constante déguisée
derrière la config, l'artisan qui reprend la main sur l'expéditeur, et chacune des trois
contraintes AF2M retirée séparément.

**Reste à faire le jour où le nom arrive** : changer `config/produit.json`, vérifier que
R23 passe (il éprouve déjà 11 caractères), déposer le Sender ID. Rien d'autre dans le code.

Suite : **33 PASS**, contrat Postgres vert.

## Session du 25/08/2026 — évals réelles : trois bugs produit, dont un qui perdait des leads

**Fait.** Premier vrai passage d'éval LLM contre l'agent depuis le 22/08 : 24 conversations
(8 personas × 3). **19/24** au départ. Les échecs ont livré trois défauts distincts, tous
corrigés et verrouillés — **R30**, **R31** — plus deux réparations du harnais lui-même.

### Le plus coûteux : « il faudrait que quelqu'un VIENNE assez vite »

Une fuite d'eau en cours, à Nogent, appel perdu **au premier tour**. Mécanisme :

1. `_resoudre_commune` balaie la phrase entière contre les 1 504 communes d'Île-de-France ;
2. la table contient un alias court `vienne` — Vienne-en-Arthies, 95510, Val-d'Oise ;
3. le CP étant « connu », `_s1` **saute la question** « vous êtes sur quelle commune ? » ;
4. `_s2` classe hors zone et raccroche.

Un subjonctif de « venir » — la tournure la plus banale du métier — coûtait le lead.
**Reproductible 3 fois sur 3**, et c'est aussi ce qui a fait tomber R09 [3/3] : quatre des
cinq échecs étaient ce seul bug.

Deux correctifs, parce qu'il y avait deux fautes :

- **La table** portait des alias d'un seul mot qui sont des mots français courants
  (`vienne`, `bois`, `champs`, `bourg`). L'exclusion vit dans le CODE (`ALIAS_AMBIGUS`) et
  non dans le fichier de données : celui-ci est régénéré depuis la base officielle, et une
  régénération réintroduirait les homonymes en silence. Les alias LÉGITIMES restent —
  « Issy », « Sucy », « Ivry » sont ce que les gens disent vraiment — et le nom complet
  reste résoluble.
- **Surtout** : une commune jamais demandée ni confirmée pouvait CLORE l'appel. C'est la
  même faute que valider un RDV sans téléphone confirmé — une décision terminale et
  coûteuse prise sur une donnée que personne n'a vérifiée. Désormais, une commune glanée
  au passage qui mènerait hors zone déclenche **une** question (« vous êtes bien à X ? »).
  Une commune DEMANDÉE, elle, tranche immédiatement : pas de question de trop.

L'astuce d'implémentation qui rend le tout simple : en posant la question de confirmation,
on **vide** les slots et on garde le candidat de côté. La réponse est alors relue sans
entrave — si l'appelant corrige, la nouvelle commune s'installe normalement ; s'il confirme,
on restaure le candidat. Aucun ordre subtil à respecter.

### La même phrase en cachait un second

`MockLLM` lisait « **quelqu'un** » dans « il faudrait que quelqu'un vienne » comme une
demande de parler à un humain. Dans ce métier, c'est la façon la plus banale de demander une
intervention. Et `MockLLM` est le **chemin de dégradation en production** : une panne d'API
transformait donc toute demande d'intervention en transfert. Le mot ne compte plus que dans
un contexte de parole (« parler à quelqu'un »).

### Une leçon apprise en S4 et jamais généralisée à S5

T05 (M. Katz, chasseur de prix) : l'agent propose des créneaux, l'appelant redemande le
prix, l'agent **repropose d'autres créneaux**, le compteur de l'invariant n°6 avance, et à
la deuxième question le RDV est perdu — alors que l'appelant était toujours partant.

Le code de S4 porte pourtant, depuis le 22/08, ce commentaire : « une QUESTION (prix...)
n'est pas un REFUS : on y répond avec la liste blanche et on redemande, **sans consommer le
quota** (bug T05-LLM : Katz posait des questions de prix et perdait son RDV) ». La leçon
avait été apprise une fois, dans un état, et jamais propagée au suivant. Le même persona a
retrouvé le même défaut deux mois plus tard, ailleurs.

Pire : l'agent **avait un prix autorisé à donner** (« le déplacement avec diagnostic est à
90 € TTC ») et ne l'a jamais donné — il a répondu deux fois « je ne suis pas en mesure de
vous donner un tarif ». La phrase tarifaire vivait en ligne dans S4 ; elle est maintenant
factorisée (`_phrase_prix`) et disponible partout.

**Trouvé en écrivant le test, pas en lisant le code** : « Oui MAIS ça coûte combien ? » était
lu comme l'acceptation d'un créneau, et l'agent réservait. Un « oui » accompagné d'une
question ne vaut acceptation de rien — réserver dessus donne un rendez-vous que l'appelant
n'a pas accepté, exactement ce que tout le produit est construit pour éviter.

### Deux réparations du HARNAIS, avant même de mesurer

- **L'appelant simulé tournait en réflexion adaptative sans le savoir.** Sonnet 5 réfléchit
  par défaut même sans paramètre, et ses tokens de réflexion sont décomptés de `max_tokens` :
  à 1 000 tokens pour produire UNE réplique, la réflexion pouvait tout consommer et rendre un
  texte vide — que le harnais prend pour une fin d'appel. On fabriquait des FAIL. Réflexion
  désactivée : un appelant qui joue un personnage en une phrase n'a rien à en tirer.
- **`RELAIS_MODEL` pilotait à la fois l'agent et l'appelant.** Impossible de faire varier
  l'un en gardant l'autre fixe, donc impossible de comparer deux passages : l'énoncé bougeait
  avec la copie. L'appelant a maintenant sa variable (`RELAIS_MODEL_APPELANT`), et les deux
  modèles sont consignés dans le fichier de résultats.

Et une troisième, apprise à la dure en cours de session : **une coupure réseau a détruit un
passage entier** — 25 minutes de mesures déjà acquises, perdues sur une exception. L'agent a
sa dégradation gracieuse, le harnais n'avait rien. Une conversation perdue est maintenant un
résultat manquant (`erreur_harnais`), signalé à part pour ne pas être confondu avec un défaut
de l'agent, et les résultats partiels sont écrits.

### Ce que ça dit de la méthode

Les trois défauts avaient en commun d'être **invisibles aux tests mock** : tous mes scénarios
scriptés disent « Nogent-sur-Marne 94130 » proprement, jamais « il faudrait que quelqu'un
vienne ». Ce n'est pas un manque de rigueur dans les tests, c'est leur nature — un jeu d'essai
écrit par celui qui code ne contient que le français auquel il a pensé.

**Mutation : 6/6 sur R30, 4/4 sur R31.**

**Résultat après correctifs : 24/24** (contre 19/24 avant). T01 passe de « 1 tour » à cinq
tours et va au bout ; T05 aussi. Les cinq échecs venaient bien de ces trois défauts.

Reste un ⚠ sur T07 [1/3] : le formuleur a tenté un « c'est confirmé » et le garde-fou l'a
intercepté — comportement voulu, signalé en WARN et non en FAIL, mais à surveiller : c'est
le formuleur qui dérape, pas le contrôleur.

### 25/08 — le produit s'appelle NELYO

**Décision produit actée.** Le nom commercial est **NELYO**. « Relais » reste le nom de
**code** interne : on ne renomme ni le repo, ni les modules, ni les tables — du churn git
pour zéro valeur. Seul le nom **visible** change.

**Ce qui a été vérifié avant de trancher** (côté Geoffrey et son cousin) :

- **Conformité AF2M** : 5 caractères alphanumériques (limite 11), distinctif — absent des
  génériques proscrits —, et prononçable à l'oral par le futur agent vocal, ce qui n'est
  pas un détail quand le nom sera dit au téléphone. Déclaration de l'expéditeur **en
  minuscules** (`nelyo`), affichage libre en casse (`Nelyo`). Les deux vivent séparément
  dans `config/produit.json`, précisément parce qu'ils ne suivent pas la même règle.
- **Homonymes** : une SAS NELYO (2020, coaching/conseil) et une SARL NELYO (2008, portails
  Internet, apparemment dormante). Non bloquant — c'est la marque qui compte. Vérifications
  INPI (classes logiciels/télécoms) et dépôt : hors code.
- **Domaine** : candidat probable `nelyo-ia.*`. **Pas encore acheté, pas définitif.** Le
  tiret est valide dans un domaine mais pas dans un Sender ID — sans objet ici, l'expéditeur
  étant `nelyo`.

### Ce que ça a changé dans le code

Le gros du travail avait été fait la veille en rendant le nom paramétrable **avant** de le
connaître : il ne restait qu'à écrire `Nelyo` dans `config/produit.json`. Deux ajouts
néanmoins :

- **Les pages HTML ne portaient AUCUN nom de produit** — ni « Relais », ni rien. Le client
  qui ouvre le lien 1-tap ne voyait que son artisan. Ce n'était donc pas un remplacement
  mais un ajout : le nom apparaît maintenant dans le `<title>` (donc dans l'aperçu de lien
  que le téléphone affiche) et en signature discrète. Il est passé en **paramètre** à
  chaque page, jamais lu d'une constante.
- Le nom devait être joignable **sans artisan** : la page « lien invalide » s'affiche avant
  qu'on sache de qui relève le jeton. Il est donc porté par le `Registre`, qui charge déjà
  la config produit, et **exigé à la construction de l'application** — une page signée de
  rien est un défaut de câblage, pas une donnée d'exécution.

### R23 aux bornes : le test a trouvé un vrai coût

Demande explicite : éprouver le pire cas avec le nom réel ET un nom de 11 caractères, plus
un domaine pessimiste. Fait — et **le second a échoué** : avec l'enveloppe supportée
(entreprise 25 car. + prénom 15 car. + créneau 31 car.) et une racine de domaine de
16 caractères, `reproposition_client` tombait à **162 caractères, soit 2 crédits par
envoi**. Sur le seul cas réel, il passait : la borne, elle, a mordu.

Correction : ce gabarit perd sa salutation — le seul des quatre. Arbitrage chiffré et non
oubli : les 9 caractères de « Bonjour, » étaient **les seuls que nous contrôlions**, le nom
de l'artisan et la longueur du créneau ne se négocient pas. Et ce SMS n'est pas un premier
contact : le client vient de parler à l'agent. Marges obtenues, aux deux bornes : **11 à 67
caractères** selon les gabarits.

Au passage, une erreur de ma part corrigée : ma « racine de 16 caractères » en faisait 20.
Le test la mesure maintenant au lieu de la supposer.

Ce que la borne rend concret : **un domaine long coûte des crédits à chaque reproposition.**
C'est un argument chiffré pour le jour de l'achat, pas une préférence esthétique.

### La séquence externe, remise à jour

Plus rien de tout cela ne bloque le code :

**INPI / marque → domaine → structure & Kbis → dépôt du Sender ID chez OVH (~72 h)**

Et la boucle nominale n'attend même pas ce dernier maillon : seul `reproposition_client`
porte une URL, donc seul lui est bloqué par le numéro court.

### 25/08 (suite) — élargir les personas : deux chemins morts, deux boucles, et ma propre régression

**Fait.** Le jeu d'éval passe de 8 à **14 personas**. Les six nouveaux sont choisis par
**couverture du moteur**, pas par intuition. Résultat : **38/42** au premier passage, puis
**42/42** après correctifs (42 conversations, 14 personas × 3).

### La méthode : quels chemins AUCUN persona n'empruntait

Le moteur a six issues possibles (`categorie`) : `rdv_reserve`, `hors_zone`, `prioritaire`,
`a_rappeler`, `hors_perimetre`, `appel_muet`. Les huit personas d'origine en couvraient
**quatre**. Les deux manquantes n'étaient pas des cas exotiques — les travaux refusés, et le
répondeur. Choisir par couverture plutôt qu'au jugé a payé immédiatement.

### Bug 1 — `_hors_perimetre` était injoignable

`_ctx["prestations"]` ne donnait à l'extracteur que les prestations **couvertes**. Il ne
pouvait donc jamais nommer une prestation refusée : « déboucher la colonne de l'immeuble »
était rapproché de `wc_evacuation`, et **l'agent réservait un créneau pour des travaux que
l'artisan a explicitement exclus**. Il se déplace pour rien, le client perd une journée, et
la config `refusees` — écrite le 21/08 — ne servait à rien.

L'extracteur reçoit maintenant les deux listes. Il NOMME, le contrôleur DÉCLINE : la règle
n°1 est respectée, et c'est même elle qui rendait le correctif évident.

Au passage, `MockLLM` s'arrêtait au **premier** mot-clé trouvé : « déboucher la colonne de
l'immeuble, c'est bouché » contient `bouché` (couvert) et `colonne de l'immeuble` (refusé),
et la réponse dépendait de l'ordre du dictionnaire. C'est le mot-clé **le plus spécifique**
qui gagne désormais.

### Bug 2 — une correction de commune par le NOM était ignorée

« Je suis à Créteil… ah non pardon, Nogent-sur-Marne » : l'agent gardait Créteil et
**réservait dans la mauvaise ville**. `_resoudre_commune` sortait dès qu'un code postal
existait. Ce qui a caché le défaut : la correction du **numéro** fonctionnait, elle — une
asymétrie qu'aucune relecture n'attrape, il fallait un appelant qui se corrige.

### Bug 3 — la confirmation du numéro bouclait sans borne

Une réponse ni oui ni non faisait reposer la même question, **indéfiniment**.
`tentatives_tel` borne la DEMANDE du numéro, pas sa confirmation : deux boucles jumelles,
une seule protégée. Un appelant qui répond à côté deux fois tuait l'appel sans produire le
moindre lead.

Deux détails qui ont demandé un second essai : la **première** répétition est normale et
non un échec de compréhension (mon premier compteur la comptait, et cassait R01, le
scénario canonique de correction de numéro) ; et le compteur repart à zéro à chaque
**nouveau** numéro, une correction relançant une confirmation neuve. Au-delà, on conclut
avec un lead exploitable au lieu de mourir — l'invariant tient : pas de RDV sans téléphone
confirmé.

### Bug 4 — « ma mère » n'est pas Méré (78490)

Le persona qui visait les appels **passés pour un tiers** a trouvé un homonyme : « c'est
pour la chaudière de ma mère » résolvait Méré, dans les Yvelines. Trois fois sur trois. Une
des phrases les plus banales du métier — beaucoup d'appels sont passés pour quelqu'un
d'autre.

Le garde-fou du matin (R30) a bien joué : l'agent a demandé « c'est bien à Mère, la
commune ? » et la cliente a corrigé. Mais c'est un tour perdu sur une question absurde, et
`mere` rejoint donc `vienne`, `bois`, `champs` et `bourg`.

### Bug 5 — ma propre régression, trouvée le jour même

En corrigeant le bug 2, j'avais fait relire la commune **à chaque tour, sans condition**.
Conséquence, visible dans le même passage d'éval : « ne notez pas le numéro de **ma mère** »,
prononcé trois tours après coup, **réécrivait une commune déjà confirmée**. Le rendez-vous
changeait de ville en silence.

La règle qui en sort, et qui vaut mieux que les deux extrêmes :

> **Cinq chiffres ne sont jamais un homonyme ; un nom, si.** Un code postal prononcé corrige
> à tout moment. Un nom de commune ne remplace une commune ÉTABLIE que si l'appelant se
> corrige explicitement — négation, ou code postal dans la même phrase. Tant qu'aucune
> commune n'est établie, tout ce qui est nommé est bon à prendre.

Deux bornes, donc : le signal de correction, et le hold (une fois le créneau bloqué, plus
rien ne bouge).

### Un échec qui n'en était pas un

`T07_client_furieux` a échoué une fois sur trois avec `hors_zone`. Ce n'était **pas** un
défaut produit : le rôle du persona ne fixait aucune commune, l'appelant simulé en a donc
inventé une — « Villeneuve, 31270 », en Haute-Garonne — et l'agent a correctement conclu
hors zone. Le persona mesurait l'improvisation du double, pas le chemin qu'il visait. La
commune y est maintenant imposée. **Un persona sous-spécifié produit un faux défaut**, et
c'est aussi coûteux qu'un vrai qu'on ne voit pas.

### Les six personas

| Persona | Ce qu'il éprouve |
|---|---|
| `T04_danger_gaz` | **La consigne de sécurité** — le seul chemin où une erreur peut blesser. Vérifie que le 0 800 47 33 33 est prononcé |
| `T06_hors_perimetre` | Travaux refusés (colonne d'immeuble) — la catégorie jamais atteinte |
| `T09_tout_dun_coup` | Tout donné dans la première phrase : remplissage opportuniste, aucune question redondante |
| `T10_se_corrige` | Se trompe de commune ET de numéro, puis se reprend |
| `T12_pour_un_tiers` | Appelle **pour sa mère** : l'intervention est chez elle, le rappel est pour l'appelante |
| `T13_pieges_de_langue` | Non-régression du matin : « vienne », « bois », « quelqu'un » dans une seule conversation |

Le harnais sait maintenant vérifier **ce que l'agent a dit** (`texte_agent`,
`texte_agent_absent`) et pas seulement le lead produit : une consigne de sécurité non
prononcée ne se voit dans aucun slot.

### Ce qui reste découvert, et pourquoi

**`appel_muet` (S9)** n'est toujours pas couvert : le harnais interprète une réplique vide
comme une fin d'appel, donc un persona silencieux est indistinguable d'un persona qui
raccroche. Il faudrait que l'appelant simulé puisse rendre un « silence » explicite. Noté,
pas fait.

**Mutation : 6/6 sur R32 et R33, 6/6 sur les deux bornes de la relecture de commune.**
Trois de mes propres tests ont d'abord laissé passer des mutations — ils assertaient sur des
symptômes (les slots, une chaîne accentuée) plutôt que sur le comportement. Un cas en
particulier était **inerte** : `process()` court-circuite en clôture après réservation, donc
la garde du hold n'était jamais atteinte par ce chemin. Le test l'éprouve désormais en
direct, et le dit plutôt que de faire semblant.

Suite : **37 PASS** en mock, **42/42** en éval LLM réelle, contrat Postgres vert.

## Session du 25/08/2026 (fin) — la reproposition passe par OUI/NON, et le cap devient la voix

**Deux décisions**, consignées avant tout code : une révision produit sur la confirmation
client, et le cap du prochain gros chantier.

### Révision : la reproposition client sans lien

**Ce qui la déclenche.** Le Sender ID est reporté *sine die* — décision de principe : pas
d'administratif tant que le produit n'a pas prouvé sa valeur. Or le lien à un tap était la
**seule** fonctionnalité qui en dépendait, puisque les numéros courts bloquent les URL.
Plutôt que de laisser la reproposition en otage d'un dossier, elle passe par une **réponse
SMS à vocabulaire fermé** :

> « {Entreprise} vous propose plutôt {créneau}. Répondez OUI pour confirmer ou NON pour
> annuler. »

Zéro URL, donc **numéro court dès aujourd'hui**. Le mode `senderForResponse` qu'on utilise
déjà est prévu pour ça : les réponses arrivent dans le compte SMS OVH.

**Périmètre EXACT de la révision — ce point compte plus que le reste.** La décision du 23/08
« SMS strictement sortant » n'est **pas annulée, elle est circonscrite**. Ce qu'elle
interdisait reste interdit : le dialogue libre par SMS, le parsing de texte libre, un état
conversationnel côté client. Une réponse binaire à vocabulaire fermé n'est pas un dialogue.

- **Liste blanche** : oui / OUI / Oui / ok — non / NON / Non. Tout le reste → **un unique**
  SMS rappelant le format, puis silence. Pas de NLP.
- **UNE seule proposition active par numéro de client à la fois.** C'est ce qui rend « OUI »
  non ambigu — à contraindre dans la machine à états, pas seulement à espérer.
- Rattachement par **numéro E.164 + proposition active**. Réponse hors fenêtre → SMS
  « cette proposition a expiré, {entreprise} vous recontactera » (à formuler, sans URL).
- **Le lien à un tap n'est PAS supprimé du code.** Il redeviendra le chemin de confort le
  jour où un Sender ID existera. Le canal de confirmation client devient un point de
  **config** : `sms_oui_non | lien`, défaut `sms_oui_non`.

**Conséquence stratégique :** le Sender ID ne bloque désormais **aucune fonctionnalité**. Il
ne reste que du confort de marque — un SMS signé « nelyo » plutôt qu'un numéro court.

### À vérifier chez OVH AVANT d'implémenter

Trois questions ouvertes, à documenter dès qu'on a les réponses. Aucune ligne de code avant.

1. **Coût des SMS entrants** en numéro court : consomment-ils des crédits ?
2. **Le STOP** : intercepté par OVH, ou reçu par nous ? S'il nous parvient, c'est une
   obligation légale à traiter — liste noire locale et plus aucun envoi ensuite.
3. **Mécanique de réception** : polling `GET /sms/{service}/incoming` ou callback HTTP ?
   Avec quelle latence réaliste ? Un « OUI » qui met dix minutes à nous parvenir change le
   produit.

### Conséquences code, préparées et non écrites

- **Une brique « réception »** : le pendant entrant du worker sortant. Elle n'existe pas.
- **Deux nouveaux gabarits** (reproposition OUI/NON, expiration de proposition), à mesurer
  au pire cas dans R23 — l'invariant « 1 segment par gabarit client » doit tenir aux bornes,
  comme pour les autres.
- **Machine à états** : « réponse client OUI/NON » devient une nouvelle entrée. Aujourd'hui
  seul le tap sur la page produisait cet événement (`confirmer_par_client`), et il venait
  avec un jeton qui prouvait l'identité. Un SMS entrant ne prouve que le numéro : c'est une
  autorité plus faible, à traiter comme telle.

### Cap : la voix

Le prochain gros chantier est le **point d'entrée du produit** — sans lui, rien n'existe.
État des lieux structuré produit avant toute implémentation : **`docs/etat-des-lieux-voix.md`**.
Il part en arbitrage avec Claude (Cowork) ; rien n'est décidé ici.

Trois choses qu'il a fait apparaître et qui méritent d'être dans le journal :

1. **Un numéro français exige un Kbis et une pièce d'identité du dirigeant** (bundle
   réglementaire ARCEP). Reporter l'administratif a bien libéré le SMS — **mais le même
   Kbis reparaît immédiatement côté voix**. La décision « pas d'administratif pour l'instant »
   ne supprime pas le mur, elle le déplace du SMS vers la voix. D'où la proposition de faire
   le premier spike sur un **numéro non français**, qui n'en demande pas.

2. **La latence, mesurée et non supposée.** Un tour complet du contrôleur, hors STT et hors
   TTS : **3,42 s de médiane en Sonnet 5, 1,93 s en Haiku** (minimum 0,67 s sur les tours
   verbatim). Une conversation naturelle supporte 0,5 à 1 s de blanc. Le seul traitement
   texte consomme donc déjà deux à trois fois le budget.
   Et la cause est structurelle : le LLM extrait, **puis** le contrôleur décide, **puis** le
   LLM formule. Deux allers-retours par tour, c'est le prix de la règle n°1. Ce n'est pas une
   inefficacité à corriger, c'est un invariant à assumer — ou à contourner autrement (son
   d'attente, chemins verbatim étendus, Haiku).

3. **`numero_appelant` est reçu par le webhook et jeté.** Le champ existe dans le contrat et
   n'est utilisé nulle part, alors que la machine à états consacre deux à trois tours à
   demander, répéter et confirmer le numéro — la partie du parcours où l'on perd le plus
   d'appels. À étudier au raccordement, avec la nuance qu'un numéro présenté n'est pas
   toujours celui où le client veut être rappelé, et qu'il peut être masqué.

Signalé aussi : le bloc `telephonie` de la spec (`numero_artisan`, `numero_agent`,
`renvoi_verifie`) **n'existe pas** dans `config/dupont.json`. Le renvoi conditionnel — le
mécanisme même qui amène l'appel jusqu'à nous — n'est modélisé nulle part.

## Session du 25/08/2026 — arbitrage voix rendu : GO spike

Arbitrage rendu avec Claude (Cowork) sur `docs/etat-des-lieux-voix.md`. Décisions actées,
périmètre verrouillé.

### Les décisions

1. **Plateforme managée pour le spike.** Raison qui vaut d'être retenue : le spike doit
   mesurer le **plafond**. Si même un pipeline optimisé par un fournisseur est intenable
   avec nos ~2 s de traitement, l'auto-hébergé ne sauvera rien. Le verrouillage ne compte
   pas pour un spike ; la décision d'architecture viendra après, **avec les chiffres**.
2. **Numéro non français** (US ou UK) : pas de bundle ARCEP, pas de Kbis. L'agent parle
   français dessus, seul Geoffrey appelle. En parallèle et hors code : vérifier qu'un
   **SIREN de micro-entreprise** suffirait pour un bundle FR — la troisième voie entre
   « reporter l'administratif » et « monter une société ».
3. **Haiku d'office** pour l'agent, avec un **prérequis bloquant** : rejouer les 42 évals
   en Haiku. Si ce n'est pas 42/42, on en parle avant d'aller plus loin — c'est une donnée
   d'arbitrage, pas un détail d'implémentation.
4. **PAS de streaming des sorties gardées. Décision d'invariant, définitive pour cette
   phase.** Toute sortie passe par `guards.check_output` AVANT d'être prononcée, sans
   exception. La tension que l'état des lieux signalait (règle n°2 contre la latence) est
   donc tranchée **en faveur de la règle**. La réponse à la latence sera : Haiku +
   **phrases-tampons pré-approuvées** (catalogue fermé, prononcées immédiatement pendant le
   calcul du tour) + extension des chemins verbatim. Si le streaming devient un jour
   indispensable, ce sera un chantier « gardes streamables » à part entière, **pas une
   concession arrachée par la latence**.
5. **Le SMS reste chez OVH**, quelle que soit la plateforme voix. Le port `Envoyeur` existe
   pour que cette question ne soit jamais urgente — et c'est la première fois qu'il sert à
   ça, deux jours après avoir été écrit.
6. **`numero_appelant` : gardé pour APRÈS le spike.** Ne toucher ni S4 ni les évals
   maintenant. La trouvaille est valide, mais elle changerait le parcours mesuré.

### Plateforme retenue : Vapi

Motivée sur le seul critère demandé — la facilité d'adaptation à nos webhooks existants — et
la différence est nette :

| | Vapi | Retell |
|---|---|---|
| Contrat attendu | `POST /chat/completions` compatible OpenAI | **WebSocket exclusivement** |
| Streaming obligatoire ? | **Non** : le JSON simple est accepté autant que le SSE | Oui, protocole de messages propre (`response_required`…) |
| État par appel | Aucun côté serveur | **Une connexion ouverte par appel** |

Trois raisons, dans l'ordre :

1. **Le JSON non streamé est accepté.** L'adaptateur reste un simple endpoint HTTP qui
   traduit une requête en forme OpenAI vers nos deux webhooks et rend une réponse JSON.
   Aucun SSE, aucun WebSocket.
2. **Ça colle à la décision n°4.** Un fournisseur qui n'impose pas le streaming n'exerce
   aucune pression sur l'invariant des garde-fous.
3. **Retell rouvrirait une question d'architecture déjà tranchée.** Une connexion par appel
   réintroduit de l'état de process par appel — précisément ce que « un tour = une requête,
   l'état vit en base » a supprimé, et ce que R19 vérifie. On ne défait pas ça pour un spike.

**Le point de conception de l'adaptateur** (à confirmer sur leur documentation au montage) :
la forme OpenAI transporte l'historique complet des messages, tandis que nos webhooks sont
adressés par `appel_id` avec l'état en base. L'adaptateur doit donc faire correspondre un
appel Vapi à un `appel_id` — c'est là que se joue tout son travail, et c'est aussi la réponse
attendue au verdict §1.1.

### Ce que le spike mesurera

Les quatre mesures de l'état des lieux, plus une : le **verdict sur l'hypothèse §1.1**
(webhook JSON tour-par-tour accepté, ou custom LLM streaming exigé), avec la description
précise de ce que l'adaptateur a dû faire. Et la latence ressentie **avec et sans**
phrase-tampon — c'est la seule façon de savoir si les tampons sont une solution ou un
pansement.

Ce que le spike ne prétend pas mesurer, et ne dira pas : robustesse au bruit, tenue sur la
durée, comportement en panne LLM.

### Une correction de harnais au passage

`run_llm_eval.py` charge le `.env` avec `override=True` — délibéré pour la clé API, mais qui
rendait impossible de choisir le modèle de l'agent en ligne de commande : le `.env` du dépôt
force `claude-sonnet-5` et écrasait toute variable d'environnement. Un drapeau `--modele`
écrit la valeur APRÈS le chargement. Comparer deux modèles à énoncé constant est tout
l'intérêt de l'éval ; l'appelant simulé, lui, garde sa propre variable et ne bouge pas.

### Prérequis Haiku : NON RENDU — crédit API épuisé en cours de passage

Le passage des 42 évals en Haiku s'est arrêté sur `Your credit balance is too low` à partir
du 13ᵉ persona. **30 conversations perdues**, pour une cause qui n'a rien à voir avec
l'agent.

Ce qui est mesuré valablement, sur les 12 conversations jouées avant l'épuisement :

| Persona | Haiku |
|---|---|
| T01_urgence_fuite | **1/3** — deux échecs, score 4 au lieu de 5 |
| T02_hors_zone | 3/3 |
| T03_entretien_samedi_prix | 3/3 |
| T05_chasse_au_prix | 3/3 |

**La cause de l'échec T01 est identifiée et instructive.** Haiku classe « une fuite sous
l'évier de la cuisine, ça goutte dans le placard » en `robinetterie` là où Sonnet lit
`fuite`. Or `robinetterie` n'est pas dans `URGENT_PRESTATIONS` : l'`intent` devient
`devis_travaux` au lieu de `urgence`, et le score du lead tombe de 5 à 4. Une erreur de
taxonomie qui cascade jusqu'à la valeur commerciale du lead.

Ce n'est pas un défaut de formulation mais **d'extraction** — et cela suggère une piste que
l'arbitrage n'avait pas envisagée : **les deux appels LLM d'un tour n'ont pas les mêmes
exigences.** L'extraction demande de la justesse, la formulation demande de la vitesse.
Elles utilisent aujourd'hui le même modèle. Un modèle par rôle est une option à mesurer
(sans illusion sur la latence : les deux appels restent séquentiels).

**Le verdict n'est pas rendu** : dix personas sur quatorze n'ont jamais tourné. Rien ne
sera engagé côté Vapi avant un passage complet — d'autant que le spike facturerait les
tokens sur la même clé, et échouerait donc immédiatement de la même façon.

**Ce que cet incident valide au passage** : la résilience du harnais, écrite ce matin après
qu'une coupure réseau avait détruit un passage entier. Les 30 échecs sont marqués
`erreur_harnais`, comptés à part et signalés comme tels — « à ne pas confondre avec un
défaut de l'agent ». Sans cela, l'exception aurait emporté le passage **et** la trouvaille
sur T01.

### Une trouvaille non liée, pertinente pour la voix

En Haiku, l'agent a répondu « Bonjour Mme Garcia ! 😊 ». **Un emoji, dans un appel
téléphonique.** `guards.check_output` filtre les prix hors liste blanche, les « c'est
confirmé » prématurés et les diagnostics improvisés — **rien n'interdit un emoji**, qui
partirait tel quel au TTS. R23 vérifie l'alphabet GSM-7 des SMS, pas celui de la parole.
À traiter avant le spike : c'est une sortie que le garde-fou laisse passer et que la voix
rendra audible.

### 25/08 — pendant l'attente : contrat Vapi et questions OVH

Travail de documentation mené pendant le passage du prérequis Haiku, sans toucher au code.

#### Contrat Vapi — ce qui est ÉTABLI

D'après leur exemple serveur officiel (`server-side-example-python-flask`) :

- **`POST` sur un chemin finissant par `/chat/completions`**, l'URL étant configurée sur
  l'assistant depuis leur tableau de bord (un tunnel suffit en dév — d'où le besoin d'une
  URL HTTPS publique pour le spike).
- Corps **en forme OpenAI**, avec `messages` (l'historique complet) et un booléen `stream`.
- **Le JSON non streamé est bel et bien accepté** : leur propre exemple « basic » rend un
  objet `chat.completion` ordinaire. **C'est le fait qui valide la décision d'invariant n°4**
  — aucune pression du fournisseur sur `guards.check_output`.

#### Contrat Vapi — ce qui reste OUVERT, et qui change le montage

**Leur exemple n'extrait AUCUN identifiant d'appel**, et je n'ai pas pu confirmer dans la
documentation publique que la requête en transporte un. Or nos webhooks sont adressés par
`appel_id` : c'est exactement le point de conception de l'adaptateur signalé dans l'état des
lieux, et il n'est pas tranchable depuis un fauteuil.

**Conséquence : le spike gagne une étape 0** — journaliser la charge utile brute du premier
appel réel, avant d'écrire une ligne d'adaptateur. Deux montages en découlent :

- **s'il y a un identifiant d'appel** : une correspondance `id externe → appel_id`, et
  l'adaptateur reste sans état ;
- **s'il n'y en a pas** : il faut dériver la continuité de l'historique `messages` lui-même,
  ce qui est plus fragile et mérite d'être su AVANT de concevoir.

Écrire l'adaptateur sur une hypothèse serait du travail à refaire. Dix lignes de
journalisation valent mieux qu'une supposition.

#### Questions OVH : deux réponses sur trois

**3. Mécanique de réception — RÉPONDU, et les deux existent.**
- *Pull* : `GET /sms/{serviceName}/incoming`.
- *Push* : un callback configurable via `PUT /sms/{serviceName}`, annoncé comme temps réel.

C'est le **callback** qu'il faudra pour un « OUI » : un pull par cron ferait dépendre la
confirmation du client de la période du cron, exactement le défaut qu'on a corrigé pour le
code de connexion (« un code qui arrive au prochain passage du cron n'est pas un code »).

**2. Le STOP — partiellement répondu, et il soulève un point de conformité que je n'avais
pas vu.** La mention STOP est ajoutée par défaut aux messages SORTANTS, et `noStopClause` la
supprime — c'est ce que notre adaptateur fait déjà (verrouillé par R22). Reste ouvert : un
client qui RÉPOND « STOP », son message arrive-t-il dans `/incoming`, ou OVH l'intercepte-t-il ?

**Ce que la révision OUI/NON change ici, et c'est important** : jusqu'à présent le SMS était
strictement sortant et personne n'était invité à répondre. Désormais **on demande une
réponse** — donc on recevra des STOP, et pas par accident. Le traitement du STOP passe d'une
éventualité théorique à une obligation opérationnelle, à traiter dans la brique de réception
dès sa conception : liste noire locale, et plus aucun envoi ensuite.

**1. Coût des SMS entrants en numéro court — TOUJOURS OUVERT.** Ne se lit pas dans la
documentation publique ; à vérifier dans l'espace client ou auprès du support.

### 25/08 — prérequis Haiku RENDU : 42/42, au prix de trois défauts produit

Trois passages ont été nécessaires. Le premier a été tué par l'épuisement du crédit API, les
deux suivants ont chacun livré des défauts — **tous masqués par Sonnet**, aucun n'étant à
proprement parler une faiblesse de Haiku.

**Verdict : 42/42 en Haiku**, à parité avec Sonnet, et la latence du tour passe de 3,42 s à
1,93 s de médiane. Le prérequis de l'arbitrage est levé.

| | Défaut | Ce que Sonnet masquait |
|---|---|---|
| 1 | L'`intent` était dérivé de la SEULE prestation : `urgence_reelle` était ignorée | Il classait « fuite sous l'évier » en `fuite` ; Haiku dit `robinetterie`, ce qui est défendable — mais hors de `URGENT_PRESTATIONS`, donc le lead plafonnait à 4 |
| 2 | `commune` et `code_postal` pouvaient divergert (« Nogent-sur-Marne / 94000 ») | Il posait `confirme: false` sur les corrections, donc la re-dérivation du CP partait |
| 3 | Une contrainte de dispo TARDIVE faisait sauter des créneaux jamais vus | Rien : ce défaut était indépendant du modèle, il attendait le bon persona |

**Le troisième est le plus grave, et pas pour la raison évidente.** « Je ne suis disponible
que le samedi matin », annoncé après deux créneaux de semaine, faisait sauter les samedis
29/08 et 05/09 pour offrir le 12/09. L'appelant refusait. Mais surtout **l'agent lui laissait
entendre qu'il n'y avait rien le samedi matin**, alors que la config ouvre `sam 09:00–13:00`.
Ce n'est pas un rendez-vous manqué, c'est une information fausse donnée au client sur les
disponibilités de l'artisan.

**Les correctifs, et ce qu'ils disent de la règle n°1.**

- Une **urgence déclarée** promeut l'intent, quelle que soit la prestation — c'est l'appelant
  qui sait si ça coule, pas la nomenclature. Exception : un `devis_*` n'est pas promu, sans
  quoi « un devis PAC, c'est urgent » consommerait la fenêtre d'urgence d'une vraie fuite.
- **`commune` ne s'écrit plus jamais seule** : sans code postal, un nom ne remplit plus le
  slot, il ne sert qu'à la résolution. Les deux valeurs ne s'écrivent que par PAIRE — même
  discipline que « le LLM ne devine jamais un code postal », appliquée à sa réciproque.
- Le **signal de correction** passe du `confirme` du LLM à une détection dans le texte.
  C'était une règle produit confiée à un jugement subtil du modèle : exactement ce que la
  règle n°1 interdit, et un modèle plus faible l'a démontré.
- Le **saut de créneaux** est remis à zéro quand les contraintes changent. `tours_creneaux`
  continue de compter : l'invariant n°6 est intact.

**Deux fois où mes propres tests ont menti**, révélés par mutation et non par relecture :

- le contrôle de cohérence commune/CP donnait un **laissez-passer** au cas qu'il testait —
  avec une commune absente de la table, il n'avait « rien à vérifier » ;
- mon correctif contenait **du code mort**. J'avais placé la promotion d'urgence dans `_s3`
  en croyant couvrir « l'urgence déclarée plus tard ». Or `_s3` ne pose la question d'urgence
  que si l'intent est DÉJÀ « urgence » : l'appel ne pouvait rien faire. Une mutation a
  survécu à un code sans effet — c'est ainsi qu'on l'a su.

**Reste avant d'appeler un vrai numéro** : le garde-fou emoji (`check_output` laisse passer
un 😊 qui partirait au TTS), la ligne `RELAIS_MODEL` du `.env` à retirer, et l'étape 0 du
spike — journaliser la charge utile brute de Vapi avant d'écrire l'adaptateur.

### 25/08 (fin) — garde-fous de prononçabilité, et le formuleur qui mentait

Deux garde-fous et un correctif, tous nés du prérequis Haiku.

#### Une sortie d'agent doit être PRONONÇABLE (R37)

Trouvé pendant le prérequis : l'agent a répondu « Bonjour Mme Garcia ! 😊 ». Au téléphone,
un emoji est soit lu à voix haute de façon absurde, soit avalé. `check_output` filtrait les
prix hors liste blanche, les « c'est confirmé » prématurés et les diagnostics improvisés —
**rien n'interdisait un emoji**. R23 vérifie l'alphabet GSM-7 des SMS, jamais celui de la
parole ; le canal voix allait rendre la faille audible.

Deux détections, deux mécanismes :

- **emoji et pictogrammes**, par CATÉGORIE Unicode `So` plutôt que par liste : la liste
  serait à maintenir à chaque version d'Unicode, la catégorie couvre 😊 ✅ ⚠ 🔧 © et la
  suite ;
- **markdown**, plus fréquent encore (15 répliques sur 214 contre 11 pour l'emoji), et par
  marqueurs de STRUCTURE seulement — `**gras**`, `__souligné__`, titres, liens, `code`.
  Jamais un caractère isolé : « 90 € TTC (\*) » et « Jean_Dupont » doivent passer, et une
  mutation qui élargit la détection à tout astérisque est tuée.

Dans les deux cas : **détecté, pas nettoyé.** `_say` replie sur l'instruction du contrôleur,
et la violation reste visible dans `violations_gardes_fous`. C'est le formuleur qui dérape,
on veut le savoir plutôt que le maquiller.

**Ce que les garde-fous ont attrapé de plus important** : sur `T04_danger_gaz`, le formuleur
a mis en gras le **numéro d'Urgence Sécurité Gaz** (`**0 800 47 33 33**`). Sur la phrase la
plus critique du produit. Intercepté, replié. Ils ont déclenché sur 24 conversations sur 42
— bien plus que les 12 % estimés.

Un filtre que j'avais ajouté a été **retiré** : les sélecteurs de variation et le liant de
largeur nulle. Une mutation y a survécu, et elle avait raison — tout emoji composite
contient déjà un caractère `So`, et un sélecteur isolé est inaudible : le signaler ferait
jeter une bonne réplique pour un caractère invisible.

#### Le formuleur niait les créneaux du contrôleur (R38)

Le défaut le plus grave de la journée. Le contrôleur proposait « samedi 29/08 entre 09h et
11h » — R36 le vérifie — et le formuleur a dit : « Malheureusement, je n'ai pas de
disponibilité le samedi matin en ce moment. » **Il a nié les créneaux qu'on venait de lui
donner.** L'appelant a raccroché sans RDV, avec une information fausse sur les
disponibilités de l'artisan.

`violations_gardes_fous` était **vide**, et ne pouvait pas ne pas l'être : le mensonge
portait sur le FOND, et `check_output` vérifie la forme. Aucun garde-fou n'attrapera jamais
ça. **La seule défense est de ne pas laisser réécrire.**

Or le remède existait déjà, appliqué à un seul endroit : `_reserver` porte `verbatim=True`
avec le commentaire « LA phrase du script : date et engagement jamais réécrits ». **Proposer
une date est le même acte que la confirmer** — la règle valait ici aussi, elle n'avait
jamais été étendue. Exactement le même schéma que la question de prix apprise en S4 et non
propagée à S5 : une leçon juste, appliquée une fois.

Les propositions de créneau et le « rien de plus tôt » sont désormais verbatim. **Effet de
bord bienvenu pour la voix** : un tour verbatim économise l'appel au formuleur — c'est ce
qui explique les minima de latence mesurés, 0,67 s contre 1,93 s de médiane.

#### Deux corrections du HARNAIS sur T07, aucune du produit

- Son attente épinglait `score: 1`, ce qui supposait que l'appelant refuse son numéro — son
  rôle ne le dit nulle part. Quand il l'a donné, le lead est monté à 2 : un **meilleur**
  lead, compté comme un échec. Le score n'est plus épinglé ; `categorie` et `rdv` le sont,
  et le refus de numéro reste couvert par T11.
- Le persona a été durci sur son point non négociable (refuser tout créneau sans garantie de
  gratuité). C'est la **deuxième fois** que T07 dérive faute de contrainte, après la commune
  inventée en Haute-Garonne. Un persona sous-spécifié fabrique de faux défauts.

#### Une question de conception, consignée et NON tranchée

Le contrôleur est **sourd aux questions restées sans réponse**. « Vous me garantissez que je
passe en priorité ? » a reçu pour réponse une proposition de créneau : il n'a aucune notion
de question en suspens, et le formuleur comblait ce vide avec de l'empathie improvisée.

**Le verbatim n'a pas créé cette surdité — il l'a rendue audible.** Si le contrôleur doit
accuser réception, c'est à lui de le faire, avec des phrases que nous écrivons. Cela rejoint
directement les **phrases-tampons** de l'arbitrage voix (décision n°4), qui devront de toute
façon être un catalogue fermé. À traiter là, pas dans un correctif de fin de journée.

#### Et une troisième fois : le raccourci « rien de plus tôt » (R39)

Sixième passage, 41/42. L'appelant : « je ne suis disponible que le samedi matin,
uniquement. C'est possible d'avoir un créneau samedi ? » — donc PLUS TARD. L'agent :

> « Je n'ai malheureusement rien de PLUS TÔT : le premier créneau disponible est DEMAIN
> entre 08h et 10h. »

Deux fautes en une phrase : « plus tôt » à contresens, et le créneau qu'il venait de
refuser reproposé. La branche `veut_plus_tot` se déclenchait AVANT la prise en compte des
contraintes.

Elle existe pour une bonne raison (bug T01/R09-LLM : la cliente voulait plus tôt, on lui
proposait plus tard, et lundi disparaissait). Mais elle ne vaut que si la contrainte n'a
PAS bougé — sinon ce n'est plus un raccourci, c'est une fin de non-recevoir absurde. Les
contraintes sont désormais lues en tête de `_s5`, et une contrainte nouvelle prime.

**Troisième fois de la journée** qu'un contrôleur rendu honnête révèle qu'il disait quelque
chose de faux. Le formuleur maquillait : la question de prix en S5, la surdité aux questions
en suspens, et maintenant ce contresens. **Le verbatim ne crée pas ces défauts, il les rend
audibles** — et c'est un argument de plus pour lui, pas contre.

#### État à la fin de la journée

- **43 PASS** en mock, contrat Postgres vert.
- Dernière mesure réelle : **41/42** au sixième passage, dont l'unique échec est celui que
  R39 corrige — **le correctif n'a pas été rejoué contre le vrai modèle**, relance à faire.
- Six passages du prérequis, chacun a trouvé quelque chose. Le rythme ralentit (les
  derniers échecs étaient des cas à 1 sur 3, sur un seul persona) mais ne s'est pas arrêté.
  Si un septième passage trouve encore un cas rare, c'est un signal en soi : passer à
  `--n 5` sur moins de personas, ou accepter que la queue de distribution se traite en
  production.

# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/v43e/compare-v43e-*.json`.

## Version actuelle

Production : **V46b** (V46 + MM3–MM4 : origines de recettes issues du client sur les 24 pages), release `20261129T000425` (déployée après le Oui t445u ; branche `crafting/v46-mm4` `c1cb404`). Sauvegarde `/root/wow4ever-v46b-backup-20261129T000425` ; retour arrière `bash /root/wow4ever-rollback-v46b.sh` (-> V46, release `20261128T232110`). `main` inchangé (`3efde03`). Mathieu a refusé l'étape « liens vers l'Armurerie » (t446u) : non faite.

Précédent : **V46** depuis le 29/11/2026 à 00:21 (Europe/Paris), release `20261128T232110` (déployée après le Oui t442u ; branche `crafting/v46-mm2` `2b977a3`). Sauvegarde `/root/wow4ever-v46-backup-20261128T232110` ; retour arrière `bash /root/wow4ever-rollback-v46.sh` (-> V45, release réelle `20261128T221856`). Le nom `20261128T221056` écrit auparavant pour la release V45 était faux : corrigé partout.

Précédent : **V45** depuis le 28/11/2026 (release `20261128T221856`, déployée après le « Déploie directement » de Mathieu, t439u ; branche `search/v45-mm3` `29fecb1`). Sauvegarde `/root/wow4ever-v45-backup-20261128T221856` ; retour arrière `bash /root/wow4ever-rollback-v45.sh` (-> v43e). Précédent : v43e (release `20261128T203241`, sauvegarde `/root/wow4ever-v43e-backup-20261128T203241`). `main` inchangé (`3efde03`).

« V44 » = consolidation du pipeline sur `pipeline/lots-v40-v43e` (`3c89933`), tag `stable-v44-pipeline`, non déployée.

« V45 — Smart Search » : MM1 sur `search/v45-mm1` (`c7da3ca`) ; MM2 sur `search/v45-mm2` (`83a7917`) ; MM3 sur `search/v45-mm3` (`bba2d54`, paquet de déploiement `29fecb1`). **Déployée en production (V45).** Aucune PR.

« V46 — Crafting Intelligence » : MM1 sur `crafting/v46-mm1` (`06bfee5`, basée sur `search/v45-mm3` `29fecb1`) : jeu de données. MM2 sur `crafting/v46-mm2` (`aa9756f`) : calculateur et filtres. **V46 en production (MM1–MM2)** depuis le 29/11 00:21 ; voir « Paquet de déploiement V46 ». MM3 sur `crafting/v46-mm3` (`8756e73`) et MM4 sur `crafting/v46-mm4` (`6bebdfa`) : origines de recettes du client affichées sur les 24 pages — **déployées en production (V46b)**, aucune PR.

« V47 — Leveling Builder » (t446u) : générateur interactif et déterministe de guides de leveling (choix cliquables, FR/EN, Android d'abord, sans API IA, noindex). MM1 sur `leveling/v47-mm1` (de `crafting/v46-mm4` `c1cb404`) : jeu de données + moteur de recommandation de zones/quêtes/donjons. **Non déployée**, aucune PR.

## Dernière étape validée

V47 MM1 (t446u, 29/11/2026, Europe/Paris) : branche `leveling/v47-mm1` (de `crafting/v46-mm4` `c1cb404`). **Non déployée**, aucune PR, serveur inchangé. Aucune page ni interface ajoutée (les 477 pages sont inchangées) : cœur de données et moteur, testés.
- **Inventaire des données sourcées** (aucun nouvel audit) : OFFICIEL (Blizzard) — tableaux « classes par race » (10 races/branches : 8 races + Skyborne Windshaper côté Horde et High Order côté Alliance ; 56 couples), voies de talents des 9 classes (3 par classe), départ des Skyborne (île de Zéphras, niveaux 1–12), niveaux des 9 nouveaux donjons de 5 joueurs, fourchette officielle de 2 zones (Zéphras 1–12, Rives Claires 35–45), 5 fiches PvP. CLIENT (V46) — 12 métiers (type principal/secondaire, recettes, composants, compétence). TIERS « à confirmer » — 2654 quêtes (sur 3081) de 50 zones avec niveau, niveau minimal, camp, XP (écartées : 341 répétables, 84 en conflit de niveau avec l'index du wiki, 2 sans niveau) ; niveaux de 13 donjons classiques (niveaux des boss, 4 sans niveau => jamais proposés).
- **Absent, donc « non indiqué »** : zone de départ de chaque race (hors Skyborne), équipement par niveau, objet fabriqué par recette, effets de potions/élixirs/enchantements, lieux de cueillette/gisements pour progresser en parallèle, conseils par spécialisation (seuls les noms des voies existent), leveling PvP. Restrictions de race/classe des quêtes : absentes des données.
- **Modèle** `pipeline/data/leveling/leveling-v47.json` (complet) et `wiki/leveling-data.json` (identique, compact, 142 Ko) générés par `outils/v47/build_leveling.py` (`--check`). **Moteur** `wiki/leveling-core.mjs` (fonctions pures, sans DOM/réseau/hasard/import) : `options` (faction -> race -> classe -> voie, combinaisons officielles seulement), `validateProfile` (profil JSON v1 : faction, race, classe, voie, niveau actuel/souhaité 1–60, métiers, PvE/PvP, solo/groupe ; codes d'erreur FR/EN), `recommend` : parcours de zones (par niveau, la zone avec le plus de quêtes adaptées au camp ; fenêtre ±3 niveaux et niveau minimal ; capitales exclues ; on reste dans la zone si elle garde 70 % du meilleur score ; départ officiel des Skyborne), quêtes de chaque étape triées, donjons de 5 joueurs en mode groupe seulement, sections sans source avec leur statut (`non-indique` / `a-venir`). Ces règles sont des choix du moteur, pas des données du jeu. Le profil JSON simple permettra une future synchronisation avec l'armurerie (aucune dépendance).
- `community/app.py` : liste blanche des fichiers statiques alignée sur la production (6 noms déjà en ligne depuis V45/V46) + `leveling-data.json`, `leveling-core.mjs` ; `tests/wiki-baseline.json` et empreinte de `tests/test_community.py` recalculés (`outils/v47/refresh_baseline.py`, 1948 fichiers).
- Tests : V47 MM1 Python 6/6 et Node 11/11 (56 couples 1→60, déterminisme, camps, donjons, sections non indiquées, moteur autonome, médiane 6,5 ms par guide 1→60) ; V46 MM1 7, MM2 12, MM3 7, MM4 3 ; V45 MM1, MM2, MM3 sans échec ; `tests/test_community.py` 49/49 (les 6 échecs de liste blanche présents avant cette mission sont corrigés). Pas de test navigateur ni Android (aucune interface).

Étape précédente (paquet V46b) :
V46b, paquet de déploiement (Oui t445u, 29/11/2026, Europe/Paris) : paquet prêt, **serveur non touché**, `send.py` non lancé. Base = V46 en ligne (release `20261128T232110`, wiki `72dfaf7b9109f2cc2f7cb89927e14aad5274e8da3baf8b9a63c092b9503ca0f9`). Contenu = uniquement MM3–MM4 appliqué sur le wiki V46 live (les pages du dépôt, en retard sur les correctifs du 25 novembre et le passe de célébration, n'ont pas été recopiées). 30 fichiers dans l'archive : `wk-header.js` / `wk-crafting.mjs` / `crafting-data.json` (`?v=46mm3`), 24 pages de recettes (origines client, `wk-header.js?v=46mm3`), `search-index` (12 fiches), 2 tests. `community/app.py`, pages d'ensemble, `search-detail`, `v2.css`, `ui-core.mjs`, correctifs du 25 novembre, passe de célébration, CSP, Caddyfile, chemins, Raveforge : inchangés. 477 pages, empreinte wiki v46b `859f14007483202405e936334a9937bbae1166cb911e7d1f1581f1d094078493`. Assets sur `deploy-v5-20261030` (re-téléchargés, sha256 identiques) : archive `de73179443c2b0efa643bd3fada1a2ba228fbd3227389606cc32957b3c9bca08`, `update-v46b.sh` `d481f0ff9c94f4539e61dad74ef928c2020c16dcec995cdc2bab0c23e5ae4c19`. `w.sh` `e96f1de8bb10bcc1d19672f85a1732d36df6045454bf983273f03e96c1fc245a`. `send.py` : `/workspace/wowkipedia-v21-elite/v46b-test/nc/send.py`. Retour arrière : `bash /root/wow4ever-rollback-v46b.sh` -> release v46 `20261128T232110`. Sauvegarde prévue : `/root/wow4ever-v46b-backup-<ts>`. Surcharge `W46B_EXPECT_OLD` (défaut `releases/20261128T232110`). Arbre et essais : `/workspace/wowkipedia-v21-elite/v46b-test/`.

Étape précédente (V46 MM4) :
V46 MM4 (Oui t444u, 29/11/2026, Europe/Paris) : les 24 pages de recettes (FR/EN) affichent les origines MM3 issues du client (1.60.1.70862). Branche `crafting/v46-mm4` (de `crafting/v46-mm3` `8756e73`). **Non déployée**, aucune PR, serveur inchangé.
- 1313 recettes : obtention « objet recette » / « recipe item », source = nom de l’objet, prix d’achat et réputation exigée si le client les donne, « où l’obtenir : non indiqué » (pas de table serveur dans le client). Statut « données du jeu », plus de « à confirmer ».
- 1 recette (fonte du cuivre) : formateur, apprise automatiquement avec le métier. 15 (minage) restent « inconnu » / « non indiqué » (rien dans le client). Totaux inchangés : formateur 514, réputation 174, quête 80, butin 55, vendeur 2, objet recette 1313, inconnu 15. Les 284 `clientOnlyRecipes` ne sont pas ajoutées.
- `outils/v46/apply_origins_mm4.py` met à jour les 24 HTML, les 12 entrées de `entries-runtime-v43e.json` (tableaux + textes de décompte, historique MM4) et `search-index.json` (la description et le texte de recherche indexent l’obtention). `search-detail-fr/en.json` inchangé (pas de texte d’origine). Empreinte `tests/wiki-baseline.json` recalculée. `wk-header.js` reste `?v=46mm3`.
- Tests : V46 MM1 7/7, MM2 12/12, MM3 7/7, MM4 3/3 ; V45 MM1 52, MM2 46, MM3 sans échec ; fumée Chrome 412×915, CSP de production : OK. Captures : `/workspace/wowkipedia-v21-elite/v46-test/captures/mm4-fr-objet-recette-prix.png` et `mm4-en-recipe-item-price.png`.

Étape précédente (V46 MM3) :
V46 MM3 (Oui t443u, 28–29/11/2026, Europe/Paris) : origines de recettes tirées des fichiers du client Forever (1.60.1.70862 ; copies locales du CDN officiel via `tact.py`), sans rien inventer, **sans déploiement ni serveur**. Branche `crafting/v46-mm3` (de `crafting/v46-mm2` `2b977a3`). Nouveau `outils/v46/extract_client_origins.py` (`--check`) -> `pipeline/data/professions/client-origins-v46.json` ; `build_professions.py` l'applique ; `build_craft_runtime.py` régénère `wiki/crafting-data.json`.
- **Ce que le client contient** : quel objet « Recette/Patron/Plans/Formule/Schéma » enseigne chaque recette (nom FR/EN, qualité, lié, prix d'achat, réputation exigée) et les recettes apprises automatiquement (SkillLineAbility.AcquireMethod = 1). Rattaché à 2150 des 2153 recettes (champ `client`, statut `game-data`, sans « à confirmer »).
- **Ce que le client ne contient PAS** : le formateur, le vendeur, le monstre ou la quête qui donne l'objet, ni les lieux, ni les prix des formateurs (tables serveur absentes ; `Trainer` / `TrainerSpell` ne sont pas dans la liste de fichiers du client). Donc **aucun** nouveau vendeur, butin, quête ni « découverte » (le client ne distingue pas la découverte) : « non indiqué ».
- **Résultat sur les 1329 origines « inconnu »** : 1313 -> nouveau type `recipe-item` (« Objet recette », texte « « Recette : … » — où l'obtenir : non indiqué », prix d'achat et réputation du client) ; 1 -> apprise automatiquement avec le métier (formateur, comme les 30 autres) ; 15 restent inconnues (surtout les fontes du minage : aucun objet ni apprentissage automatique dans le client). Totaux : formateur 514, réputation 174, quête 80, butin 55, vendeur 2, objet recette 1313, inconnu 15 (somme 2153). La réputation de l'Harnais de l'ours de guerre (Les Grumegueules, Amical) est portée par un de ses deux objets recette, listé comme tel.
- **Cartes de matériaux (252 écarts)** : réconciliés exactement (252/252, 0 inexpliqué). Le nombre des fiches compte les sorts du client ; les recettes publiées n'en comptent que 2153. Écart = sorts du client derrière les recettes publiées (59 recettes publiées en regroupent 2 ou plus) + 284 recettes présentes dans le client mais absentes des tableaux publiés (+ 2 variantes homonymes). Ces 284 sont listées dans `clientOnlyRecipes` (non ajoutées à `recipes`, pages inchangées) ; détail dans `materials[].cardCountReconciliation`.
- **Interface** : nouveau chip d'origine « Objet recette » / « Recipe item » (`wk-crafting.mjs`), `wk-header.js` -> `wk-crafting.mjs?v=46mm3`, données `crafting-data.json?v=46mm3` (corrige un éventuel cache). Les pages HTML des recettes (publiées) affichent toujours « inconnu » pour ces recettes : non régénérées (hors périmètre pipeline).
- **Tests** : V46 MM1 7/7 (comparaison aux pages : une origine « inconnu » publiée peut passer à `client-*`), V46 MM2 12/12, nouveau MM3 7/7, V45 MM1 52, MM2 46, MM3 sans échec, fumée Chrome mobile 412×915 avec CSP de production : OK (chip « Objet recette » FR/EN).
- Mesuré, non intégré (consigne : hors client = « non indiqué ») : la base tierce déjà dans le dépôt (501 fiches PNJ, quêtes) ne couvrirait que 33 des 1329 objets recette (23 vendus, 9 butin, 1 récompense de quête).

Étape précédente (paquet de déploiement V46) :
V46, paquet de déploiement (Oui t442u, 28/11/2026, Europe/Paris) : paquet prêt, **serveur non touché**, `send.py` non lancé. Base = v45 en ligne (release `20261128T221856`, wiki `03a167c0…`). Contenu uniquement V46 MM1–MM2 appliqué sur le wiki v45 (les pages et index du dépôt, en retard sur les correctifs du 25 novembre et le passe de célébration, n'ont pas été recopiés). 37 fichiers dans l'archive : `wk-header.js` (crochet calculateur), 4 fichiers ajoutés (`crafting-data.json`, `craft-core.mjs`, `wk-crafting.mjs`, `wk-crafting.css`), 24 pages de recettes (`wk-header.js?v=46mm2`), 2 pages d'ensemble + `search-index` + `search-detail` (paragraphe calculateur seulement), `community/app.py` (liste blanche +4 noms), 2 tests. `v2.css`, `ui-core.mjs`, pages Discord, correctifs du 25 novembre, passe de célébration, CSP, Caddyfile, chemins, Raveforge : inchangés. 477 pages, empreinte wiki v46 `72dfaf7b9109f2cc2f7cb89927e14aad5274e8da3baf8b9a63c092b9503ca0f9`. Retour arrière : `bash /root/wow4ever-rollback-v46.sh` -> release v45 `20261128T221856`. Sauvegarde prévue : `/root/wow4ever-v46-backup-<ts>`.

## Paquet de déploiement V46 (t442u, préparé le 28/11/2026, serveur non touché)

Assets sur la release GitHub `deploy-v5-20261030` (re-téléchargés, sha256 identiques) :
- `wow4ever-wiki-v46.tar.gz` sha256 `8ec35c8ae8a68870b8ee62b03e01a8ca4d0f1a2790093a9cbbbcf41e452c4850`
- `update-v46.sh` sha256 `2a312fb71012748155601759a5d46f3078a06f2293876239accd75e4e5e23096`
- `w.sh` sha256 `ae3ccacdf410c19bdca3284700d17ce14c3216a214f3c5fa7f4256cb0a58bb2a` (ferme le port 8738, télécharge `update-v46.sh`, vérifie le sha, lance le script). `send.py` : `/workspace/wowkipedia-v21-elite/v46-test/nc/send.py` (1 h d'essais vers 178.104.54.20:8738) — **non lancé**.

Fin attendue : `WOW4EVER_UPDATE_V46_DONE`. Essais à blanc (fausse racine) : succès, relance refusée, retour arrière manuel, échec simulé (auto-rollback vers v45), SHA faux, base v43e, release inattendue, wiki altéré, v46 déjà en ligne, non-root. Unittest de la release 52/52 (arbre complet). Suites V45 MM1 52, MM2 46, MM3 22 sans échec. V46 MM1 7/7, MM2 12/12. Fumée Chrome mobile 412×915, CSP de production : OK. Détail : `/workspace/wowkipedia-v21-elite/v46-test/`.

Étape V46 MM2 précédente :

V46, micro-mission 2 (Oui t441u) : calculateur de composants et filtres sur les 12 pages de recettes (FR/EN), sans régénérer le HTML des pages de recettes. `wk-header.js` charge `wk-crafting.mjs` selon le chemin de la page (hors « recettes et plans avancés ») ; le module insère une section `#calculateur` après « Comment lire cette liste » et un onglet « Calculateur ». Fichiers ajoutés : `wiki/crafting-data.json` (602 Ko, ~98 Ko compressé ; dérivé de `professions-v46.json` par `outils/v46/build_craft_runtime.py`, `--check`), `wiki/craft-core.mjs` (fonctions pures), `wiki/wk-crafting.mjs` (interface), `wiki/wk-crafting.css` (chargé par le module, rien dans `v2.css`).

Fonctions : choix d’une recette + quantité (1–999) → total des composants cumulé entre recettes, avec liens vers les fiches matériaux ; les 34 alternatives « A ou B » sont des choix explicites du joueur (jamais devinées, non comptées tant que rien n’est choisi, listées « À choisir » avec leurs quantités) ; recettes sans composant publié (5) signalées, non comptées ; 22 matériaux au nom illisible repris avec le libellé des fiches ; copie de la liste ; panier gardé dans `localStorage` (clé `wk-craft-v1`, ids de recettes seulement). Filtres : métier (présélection = métier de la page), compétence (bornes incluses + tranches ; recette sans compétence publiée exclue dès qu’une borne est posée), origine (formateur, réputation, quête, butin, vendeur, « non indiqué »), recherche FR+EN (repli d’accents et tolérance aux fautes de la recherche V45 : `foldSearch`, `fuzzyTerms`), puces `.wk-dfilter` ≥ 36 px. Aucun script ni style en ligne, une seule requête (`crafting-data.json`, même origine).

Correction factuelle : la section « calculateur » de la page d’ensemble des métiers (« Pourquoi pas de calculateur… ») est remplacée par « Calculateur de composants » (2 phrases, source Blizzard conservée sur la première seulement) par `outils/v46/fix_overview_calculator.py` : 2 pages HTML, `search-detail-fr/en.json`, `search-index.json` (texte de recherche replié), instantané `entries-runtime-v43e.json`. Les anciens instantanés v39–v42 ne sont pas modifiés.

Tests : `node --test tests/v46-crafting/craft-mm2.test.mjs` (12 : arithmétique exacte, alternatives, validation du panier, les 2153 recettes recalculées, comptes de filtres égaux au jeu de données, recherche FR/EN/fautes, montage des 12 métiers FR/EN, CSP statique) ; MM1 7/7 ; suites V45 MM1 52, MM2 46, MM3 22 sans échec sur le `wiki/` de la branche ; fumée Chrome mobile 412×915 avec la CSP de production (`outils/v46/browser46.py`) : FR et EN sans erreur CSP, recherche, ajout, quantité, alternative puis choix, filtres, persistance après rechargement, aucun débordement horizontal, cibles ≥ 36 px, aucun chargement hors pages de recettes. Pas d’essai sur Android réel. 477 pages inchangées. Captures : `/workspace/wowkipedia-v21-elite/v46-test/captures/`.

À savoir avant tout paquet de déploiement : la liste blanche de `community/app.py` (test « tout fichier du wiki est servi ») doit recevoir 4 noms (`crafting-data.json`, `craft-core.mjs`, `wk-crafting.mjs`, `wk-crafting.css`) et l’empreinte `tests/wiki-baseline.json` être recalculée, comme pour V45 ; en production Caddy sert le wiki en statique. Les pages de recettes référencent `wk-header.js?v=42c` : un navigateur qui l’a en cache peut ne pas voir le calculateur avant expiration (même limite que V45).

Étape V46 MM1 précédente :

V46, micro-mission 1 (Oui t440u) : jeu de données métiers unique `pipeline/data/professions/professions-v46.json` (2,2 Mo), reconstruit de façon déterministe par `outils/v46/build_professions.py` (`--check` = reconstruction identique) à partir de l’entrée runtime v43e (V44), des pages publiées FR/EN, de `materials.json` et `npc-data.json` (lots v42). Aucune donnée inventée, aucune page ni index modifié. Contenu : 12 métiers (id, `skillLineId`, genre), 2153 recettes (id persistant `rcp:<métier>:<ancre EN>`, noms FR/EN, compétence, tranche, obtention typée, composants, statut), 589 matériaux (`mat:<itemId>`, sources d’obtention typées), 9 formateurs liés (`trn:<npc>:<métier>`, source tierce marquée à confirmer). Lire `coverage` et `gaps` dans le fichier.

Particularités : un composant peut avoir des alternatives (« A ou B », 34 cas) : champ `or` sur l’emplacement, à gérer dans le futur calculateur ; 5 recettes sans composant donné par le client (feux de camp, bocal de pêche) : `reagents: null`, jamais une liste devinée ; 22 matériaux au nom illisible (`nameKnown: false`) ; 252 matériaux dont le nombre de recettes de la fiche (v42-research) diffère du nombre de recettes publiées (écart non réconcilié, `usedBy` = recettes publiées seulement).

| Métier | Recettes | Compétence | Composants | Matériaux distincts | dont source (vendeur/butin/quête) | Obtention inconnue | Formateur nommé |
|---|---|---|---|---|---|---|---|
| alchemy | 179 | 179 | 179 | 84 | 35 | 121 | 0 |
| blacksmithing | 420 | 420 | 420 | 119 | 64 | 225 | 0 |
| enchanting | 223 | 223 | 223 | 103 | 44 | 145 | 0 |
| engineering | 241 | 241 | 241 | 166 | 69 | 146 | 0 |
| leatherworking | 508 | 508 | 508 | 159 | 80 | 323 | 64 |
| tailoring | 401 | 401 | 401 | 114 | 71 | 248 | 24 |
| cooking | 123 | 123 | 119 | 105 | 62 | 83 | 7 |
| first-aid | 31 | 31 | 31 | 42 | 33 | 14 | 10 |
| fishing | 3 | 1 | 2 | 5 | 3 | 2 | 0 |
| mining | 18 | 15 | 18 | 27 | 10 | 18 | 0 |
| herbalism | 3 | 1 | 3 | 8 | 6 | 2 | 1 |
| skinning | 3 | 1 | 3 | 7 | 5 | 2 | 0 |
| **Total** | 2153 | 2144 | 2148 | 589 (fiches) | 250 | 1329 | 106 |

Fonctions V46 que ces données permettent : encyclopédie des métiers, recettes et composants, compétence requise, origine/obtention de la recette (formateur 513, réputation 174, quête 80, butin 55, vendeur 2, inconnue 1329), calculateur de composants (2148 recettes, avec alternatives), filtres FR/EN, navigation Android (aucune dépendance de données). Partiel : formateurs (9 PNJ, 106 recettes ; 4 avec coordonnées ; source tierce à confirmer), sources des matériaux (250/589 ; pas de zone ni de carte), lieux de cueillette/gisements/dépeçage (« non indiqué »). Non permis : recommandations par classe/spécialisation/niveau de personnage (aucun champ), guides de progression (seuils orange/jaune/vert/gris absents du dépôt : DB2 client hors dépôt), objet fabriqué par recette. Test ciblé : `tests/v46-crafting/test_professions_mm1.py` (7 contrôles ; `python3 -m unittest tests/v46-crafting/test_professions_mm1.py`).

Alerte contenu : l’entrée `forever-professions-overview` (section « calculateur ») dit encore qu’aucun calculateur n’est proposé ; à reformuler au lancement du calculateur (non modifiée ici).

Étape V45 précédente (pour mémoire, déployée) :

V45, micro-mission 3 (Oui t438u) : filtres de recherche et suggestions de fiches liées, sans inventer de données. Filtre possible : `category` (12 valeurs déjà dans `index.categories`, présente sur les 221 fiches de l’index). Puces compactes `.wk-dfilter` (style journal de quête, utilisables sur Android) au-dessus des résultats de pages ; le même filtre restreint aussi les résultats détaillés via la catégorie de la page parente. Filtres impossibles (aucun champ structuré dans l’index, le runtime ou les lignes détaillées) : classe, spécialisation, métier, niveau. Les catégories `classes` et `professions` ne sont pas un filtre par classe ou métier nommé. Des mentions libres du type « niveau 50–52 » dans certaines lignes de détail n’ont pas été transformées en filtre. Suggestions : `wiki/search-relations.json` copié du runtime v43e (208 fiches, 974 liens publiés, ordre du pipeline conservé) ; 1 cible brouillon omise (`forever-news-launch` → `forever-news-beta`). Les fiches classe individuelles n’ont pas de `relations` sortantes : aucune n’a été inventée. L’en-tête affiche jusqu’à 3 puces « Fiches liées » sous un résultat, en excluant les fiches déjà listées. Index `search-index.json` / `search-detail-*.json` inchangés. Aucun déploiement, `main` et serveur inchangés.

## Paquet de déploiement V45 (t439u, préparé puis déployé le 28/11/2026)

Base : v43e (wiki `835af0fd…`). Contenu : branche `search/v45-mm3` `bba2d54` seulement — `wiki/ui-core.mjs`, `wiki/wk-header.js`, `wiki/v2.css` modifiés ; `wiki/search-synonyms.json`, `wiki/search-relations.json` ajoutés ; `community/app.py` : seule modification, +2 noms dans la liste blanche des fichiers du wiki (le test « tout fichier du wiki est servi » l’exige ; en production Caddy sert déjà le wiki en statique). Aucune page HTML, aucun index de recherche, ni CSP, ni Caddyfile, ni chemin changé. Nouvelle empreinte wiki `03a167c0…` (1942 fichiers, 477 pages).

Assets sur la release GitHub `deploy-v5-20261030` : `update-v45.sh` sha256 `91bd435ce3c23c4376017c1d4c8d805a0d8e65b94337797c646459417cfbc19c`, `wow4ever-wiki-v45.tar.gz` sha256 `41af750bdb830fa7edd361ffea835a90c62260ff0a12b1eedc30344155004473` (8 fichiers) ; re-téléchargés et vérifiés. Script dérivé de `update-v43e.sh` (sauvegarde, empreinte v43e vérifiée fichier par fichier, retour arrière automatique, `/root/wow4ever-rollback-v45.sh`, contrôles après bascule dont raveforge 401/301, CSP/sitemap/Caddyfile inchangés). Fin attendue : `WOW4EVER_UPDATE_V45_DONE`.

Essais : suite unittest de la release 51/51 (v43e : 50/50 + 1 test V45) ; MM1 52/52, MM2 46/46, MM3 22/22 sur l’arbre v45 ; essais à blanc en fausse racine (succès, relance refusée, retour arrière manuel, échec simulé, simulateur absent, SHA faux, base v43d, release inattendue, wiki altéré, v45 déjà en ligne, non-root) ; fumée Chrome mobile 412x915 avec la CSP de production : chargement de `search-relations.json` / `search-synonyms.json` sans violation CSP, puces de catégorie (36 px de haut), fiches liées. Pas d’essai sur Android réel (Mathieu l’a écarté). Détail : `/workspace/wowkipedia-v21-elite/v45-test/` ; outils : `outils/v45/`.

Note : les pages HTML contiennent `modulepreload ui-core.mjs?v=42c` (non modifiées) ; le navigateur charge donc aussi cette URL (~24 Ko, contenu v45) en plus de `?v=45mm3`. Sans effet fonctionnel.

## Décisions techniques importantes

- Périmètre Forever uniquement.
- Sources officielles Blizzard en premier.
- Données issues des fichiers client : pas de mention « à confirmer ».
- Données tierces : marquées « à confirmer » ; aucun nom de site tiers dans le texte des pages.
- Données GPL-3.0 (forever-db / Polestar) acceptées, créditées sur la page noindex « Sources et licences ».
- Objets Classic uniquement s’ils sont présents dans le client Forever.
- Pages en noindex, pas de sitemap.
- Caddyfile et CSP inchangés ; Raveforge non touché.
- Style journal de quête (parchemin, bordures dorées) ; pas de bannière sur l’accueil.
- Production uniquement après un Oui explicite de Mathieu.
- Déploiement : `nc` sur le port 8738, `w.sh`, puis `update-vXX.sh` depuis la release GitHub `deploy-v5-20261030`.
- La routine de veille n’écrit que des brouillons ; publication sur Oui.
- Aucune fusion ni publication sans accord explicite. PR #1 (Polestar) non fusionnée. ForgeCraft et RaveForge hors périmètre.
- Les instantanés `entries-runtime-*.json` reflètent l’état déjà en ligne ; on ne repasse pas par `import.mjs` (qui forcerait le statut brouillon).

## Fichiers concernés

- V47 MM1 : `outils/v47/build_leveling.py`, `outils/v47/refresh_baseline.py`, `pipeline/data/leveling/leveling-v47.json`, `wiki/leveling-data.json`, `wiki/leveling-core.mjs`, `tests/v47-leveling/{test_leveling_mm1.py,leveling-mm1.test.mjs}`, `community/app.py` (liste blanche), `tests/wiki-baseline.json`, `tests/test_community.py` (empreinte).
- V46 MM4 : 24 pages `wiki/fr/metiers/recettes-*/index.html` et `wiki/en/professions/*-recipes/index.html`, `outils/v46/apply_origins_mm4.py`, `outils/v46/shots_mm4.py`, `pipeline/data/entries-runtime-v43e.json` (12 entrées recettes), `wiki/search-index.json`, `tests/wiki-baseline.json`, `tests/test_community.py` (empreinte), `tests/v46-crafting/test_pages_mm4.py`, ajustements MM1/MM3 et `build_professions.py` (libellé « objet recette »).
- V46 MM3 : `outils/v46/extract_client_origins.py` (nouveau), `pipeline/data/professions/client-origins-v46.json` (nouveau), `outils/v46/build_professions.py`, `outils/v46/build_craft_runtime.py`, `outils/v46/browser46.py`, `pipeline/data/professions/professions-v46.json`, `wiki/crafting-data.json`, `wiki/wk-crafting.mjs`, `wiki/wk-header.js`, `tests/v46-crafting/test_origins_mm3.py` (nouveau), `test_professions_mm1.py`, `craft-mm2.test.mjs`. Le nom périmé `20261128T221056` ne subsiste que dans le script d'essais à blanc hors dépôt (`v46-test/outils/essais46.sh`, fausse racine) : sans effet sur le serveur.
- `wiki/ui-core.mjs` (`searchPrepared` filtre `category` + `counts`, `searchDetails` filtre `category`, `attachRelations`, `relatedSuggestions`) et `wiki/wk-header.js` (puces catégorie, fiches liées, `search-relations.json`).
- `wiki/search-relations.json` : relations publiées uniquement.
- `wiki/v2.css` : puces `.wk-related` / `.wk-related-chip` (même style que `.wk-dfilter`).
- `tests/v45-search/search-mm3.test.mjs` (relance aussi MM1 et MM2).
- Copie locale : `/workspace/wowkipedia-v21-elite/v45-test/mm3/` (à superposer au paquet v43e).
- Inchangés : `wiki/search-index.json`, `wiki/search-detail-*.json`, `wiki/search-synonyms.json`.
- `pipeline/data/entries-runtime-v43e.json`, lots `pipeline/data/lots/v43e/`.
- Paquet v43e : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

MM3 : 22/22 contrôles (filtre catégorie pages et détail, comptes, suggestions dans l’ordre du pipeline, cible brouillon exclue, id inventé ignoré, absence de champs classe/spé/métier/niveau). Relance MM1 : 52/52, 0 mot perdu sur 924, médiane 0,5 ms, p95 6,1 ms. Relance MM2 : 46/46, 0 perdu sur 160, préparation 189 ms, médiane 33 ms, p95 107 ms, max 152 ms. Filtre catégorie : médiane 0,42 ms, p95 6,7 ms. Suggestions liées : médiane 0,03 ms. Non mesuré sur Android réel. Les puces et le chargement de `search-relations.json` n’ont pas été testés dans un navigateur (`node --check` seulement).

## Blocages

- V47 : pas de source pour l'équipement par niveau, les effets d'objets, les lieux de cueillette, la zone de départ par race (hors Skyborne), les conseils par spécialisation ni le leveling PvP : sections « non indiqué ». Les quêtes sont tierces (« à confirmer »), uniquement en anglais (pas de titre français dans les données) et sans restriction de race/classe. Pas d'ordre de chaîne de quêtes dans le parcours (prérequis non exploités en MM1).
- V46 MM3 : le client ne contient pas les tables serveur (formateur, vendeur, butin, quête) : l'origine des 1313 objets recette reste « non indiquée » ; 15 recettes sans aucune donnée client. Pas de classement « découverte » possible.
- Pas de filtre classe, spécialisation, métier ou niveau : ces champs n’existent pas dans les données.
- V46 : les seuils de progression des métiers et l’objet fabriqué ne sont pas dans le dépôt (DB2 client hors dépôt) ; pas de recommandation classe/spécialisation possible sans nouvelle source. Non fait : test navigateur de V45 sur Android réel.
- Termes de 3 lettres ou moins non corrigés (sauf abréviations exactes de la liste).
- Test navigateur / Android réel non fait ; déploiement non autorisé.
- 2 brouillons sans corps `article` (`forever-news-beta`, `forever-news-podcast-tech`) ; relations hors lot v40 non auditées.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- 3404 avertissements d’ancres `#mat-` hérités.

## Prochaine mission prioritaire

V47 MM2 (à confirmer par Mathieu) : page noindex FR/EN « Générateur de leveling » (style journal de quête, Android d'abord, CSP sans script en ligne) : boutons de choix prédéfinis (faction, race, classe, voie, niveaux, métiers, PvE/PvP, solo/groupe) branchés sur `leveling-core.mjs`, affichage du parcours, des quêtes et des donjons, et suivi de progression en `localStorage` ; composants et compétence requise des recettes via `crafting-data.json` ; puis déploiement seulement sur Oui explicite.

Rappel V46b : en production ; décisions encore ouvertes (284 recettes du client absentes des tableaux ; source légale des PNJ formateur/vendeur/butin/quête). Pas d'essai Android réel.

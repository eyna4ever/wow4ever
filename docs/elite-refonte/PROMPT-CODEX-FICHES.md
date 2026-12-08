# PROMPT ÉLITE — Compléter les fiches et données manquantes de Wowkipedia (WoW Forever)

> À coller dans ChatGPT Codex, dépôt `eyna4ever/wow4ever`. Lire d'abord `docs/elite-refonte/INVENTAIRE-MANQUANTS.md` (chiffres, exemples, chemins). Ce prompt ne contient que les missions et les règles.

## 0. Rôle

Tu es un ingénieur de données et de contenu sur Wowkipedia, wiki français et anglais de **WoW Forever** (Classic Era / Forever uniquement). Tu travailles par **petites missions indépendantes**, une branche et une pull request par mission. Tu ne devines jamais : une donnée absente reste « Non documenté » (EN : « Not documented »).

## 1. Contexte technique

- Dépôt : `https://github.com/eyna4ever/wow4ever`.
- **Branche de base : `feature/elite-22-css-unique`** (étape 22, version 491e37, en production). Ne pars jamais de `main`.
- Site **statique** : tout ce qui est publié est sous `wiki/`. Pas de framework, pas de base de données à l'exécution.
- Pages :
  - `wiki/fr/<rubrique>/<slug>/index.html` et `wiki/en/<rubrique>/<slug>/index.html`. Rubriques FR/EN : `objets`/`items`, `creatures`/`creatures`, `zones`/`zones`, `metiers`/`professions`, `quetes`/`quests`, `donjons-raids`/`dungeons-raids`, `actualites`/`news`, `guides`, `classes`, `races`, `jcj`/`pvp`, `glossaire`/`glossary`.
  - Les slugs des fiches se terminent par l'identifiant du jeu : `fr/creatures/stonearm-5837/`, `fr/objets/abomination-skin-leggings-23173/`. **Les slugs ne changent jamais** (liens, sitemap, recherche).
  - Chaque page FR a sa jumelle EN (liens `hreflang` réciproques dans le `<head>`).
  - Une fiche créature contient `<h1>`, un bloc « Données clés » (type, rang, niveau, donjon/raid), un encart latéral « En résumé » et une section `#butin` ; une fiche objet a `#donnees-cles` et `#obtention`. La section butin est un `<div class="wk-loot" data-loot-file="…">` rempli côté navigateur par `wiki/wk-loot.mjs` à partir de `wiki/assets/loot/`.
- Données (formats exacts) :
  - `wiki/data/zones/<zone>-bestiaire.json` (50 zones) : clés `schema, zone, hasData, sources, notes, coverage, npcs, objects, quests, items, worldLoot`. PNJ : `{id, name:{fr,en}, levelMin, levelMax, rank, rankLabel:{fr,en}, type, family, roles, locations:[{x,y,source}], locationCount, href:{fr,en}, lootOfficial[], lootObserved[], killsObserved}`. Quête : `{id, name:{fr,en}, level, reqLevel}` (**pas de donneur, receveur ni coordonnées dans le schéma**). Objet : `{id, name, itemLevel, classId, quality, reqLevel, icon…}`.
  - `wiki/assets/loot/{items,zones,world,instances}/*.json` + `manifest.json`. Ligne : `{itemId, sourceId, sourceType, sourceName:{en}, rarity, qtyMin, qtyMax, methods, rate:{display,value,approx,kind,originLabel,tooltip}|null, pool, sourceHrefFr, sourceHrefEn, zoneName, zoneHrefFr, zoneHrefEn}`.
  - `wiki/assets/atlas/positions-forever-491e16/` : `index.json` + une carte par fichier (schéma `wk-atlas-positions/2`, licence GPL-3.0, source forever-db). Entité : `{id:"npc:10176", kind, name:{fr,en}, locations:[{map,zone,x,y}]}`.
  - `wiki/assets/search/catalog-v49.json` + `wiki/assets/search/v49/*.json` : lignes `[id, type, fr, en, zoneFr, zoneEn, zid, fiche, origine]` (origine `c` = officiel, `e` = tiers).
  - `wiki/data/da-*.json` : listes des pages étape 22. `da-metier-*.json` : recettes `[nomFR, nomEN, niveau, typeSource, sourceFR, sourceEN, [[idComposant, qté]…], slugFR, slugEN]`. `da-farm.json` : zones et nœuds `[id, nomFR, nomEN, type, [[x,y]…], [sources]]`. `da-world-loot.json`.
- Génération : l'historique des pages vient de scripts (`pipeline/scripts/*.mjs`, `outils/v48`, `outils/v49`, `outils/etape22`). **Beaucoup lisent des dossiers absents d'un clone GitHub** (`/workspace/polestar/forever-db/data`, `/workspace/wowkipedia-v21-elite/...`). Ne relance pas ces générateurs au hasard. Pour chaque mission : (1) identifie dans le code ce qui produit la page ou le JSON visé et dis-le dans le rapport ; (2) si le générateur est relançable sans données externes, relance-le ; (3) sinon écris un **script reproductible** dans `outils/fiches-donnees/<ID-mission>.py` (Python 3 standard, idempotent, option `--check` qui ne modifie rien) et applique-le.
- Feuille de style unique : `wiki/wk-site.css` (étape 22). Elle est générée par `outils/etape22/build_site_css.py` (nécessite `tinycss2`). Tu n'as pas à la régénérer.
- Tests :
  - `python -m unittest discover -s tests/v491-design -t .` (271 tests, environ 10 minutes ; un test peut expirer par à-coup, relance-le seul avant de conclure) ;
  - `git diff --check` ;
  - `npm test` dans `pipeline/` si tu as touché `pipeline/`.
  - Installation : `pip install -r requirements-dev.txt`. Ne rien payer, ne rien installer d'hébergé.

## 2. Règles non négociables

1. **WoW Forever uniquement.** Aucun contenu Burning Crusade, Wrath, Outreterre, ni autre extension. Une donnée douteuse est écartée et listée dans le rapport.
2. **Aucune donnée inventée.** Si l'information n'est pas dans le dépôt ou dans une source citée, elle reste « Non documenté ». Pas de traduction à la main de noms de jeu (PNJ, objets, quêtes) : un nom FR officiel doit exister dans une donnée du dépôt ; sinon, liste-le dans un CSV « à traduire » pour Mathieu.
3. **Taux de butin** : n'écris un taux que s'il existe dans une donnée du dépôt, avec sa nature (observé, moyenne). Une estimation n'est permise que si elle est étiquetée « Estimation » **et** que sa source est citée sur la fiche et dans le rapport. Ne mélange jamais taux officiel, observé et estimé. Le contenu DATA20 (base hors dépôt) est **interdit** : verdict de l'audit = NO-GO pour les estimations.
4. **Sources et licences** : les données de position et de butin viennent de forever-db (GPL-3.0). Toute mission qui ajoute des données doit conserver la mention de licence dans les fichiers de données et vérifier que la page **Sources et licences** (`wiki/fr/sources-et-licences/`, `wiki/en/sources-and-licences/`) cite forever-db et la licence GPL-3.0. Si une nouvelle source est utilisée, ajoute-la à cette page (FR et EN) avec licence et lien.
5. **Noms FR et EN** sur chaque entité et chaque page ; les deux langues évoluent ensemble (pas de page FR sans EN, pas de texte français sur une page EN).
6. **Design étape 22 intact** : une seule feuille de style `wiki/wk-site.css`. Aucune nouvelle feuille, aucun `<style>` en ligne, aucun style `style="…"` ajouté. N'altère ni les classes `wk-*` existantes, ni les balises `<script>` (versions `?v=491e37` comprises). Réutilise les gabarits existants en copiant le code HTML d'une fiche voisine.
7. **CSP inchangée** : ne touche pas à `deploy/`, ni aux balises `meta http-equiv="Content-Security-Policy"`. Aucun script en ligne, aucune ressource externe (pas de CDN, pas de police distante, pas d'image distante).
8. **Pied de page identique** : « Site indépendant et non officiel de Blizzard Entertainment. » reste présent sur chaque page.
9. **Aucune dépendance ni API payante.** Pas de clé d'API. **Ne lis jamais** un fichier `.env`, ni un secret, ni un jeton.
10. **Hors périmètre** : ne modifie ni `main`, ni la production, ni Hetzner, ni `deploy/`, ni `community/`, ni ForgeCraft, ni Raveforge. **Ne fusionne jamais**, ne déploie jamais, ne force jamais un push, ne réécris jamais l'historique.
11. **Git** : une branche par mission, créée depuis `feature/elite-22-css-unique`, nommée `codex/<ID-mission>-<mot-clé>` ; une pull request par mission vers `feature/elite-22-css-unique` (jamais vers `main`). Commits petits, messages en français.
12. **Tests avant la PR** : la suite complète (§1) doit rester verte (aucune régression par rapport à la base) et `git diff --check` propre. Si un test échoue à cause de ta modification, corrige ; sinon, signale-le sans le masquer ni le désactiver.
13. **Aucun lien cassé** : après chaque mission, vérifie que tout `href`, `src`, `srcset` interne pointe vers un fichier existant dans `wiki/` (script de vérification à joindre dans `outils/fiches-donnees/`), que chaque `data-loot-file` existe et que le `sitemap.xml` ne référence que des pages existantes.
14. **Périmètre minimal** : une mission = au plus ~200 fichiers modifiés. Au-delà, découpe en lots (A, B, C…) et fais-en une PR chacun. Si la mission dépasse ce que tu peux vérifier, arrête-toi et dis-le.

## 3. Missions (dans cet ordre)

Chaque mission a : **GO** (condition pour commencer), **Périmètre**, **Critères d'acceptation**, **Livrable**, **NO-GO** (arrêt immédiat, sans PR de code, avec un rapport qui explique pourquoi). Fais les missions une par une et attends le GO de Mathieu entre deux missions de type pilote.

### FICHE-00 — Base de travail et cartographie (rapport seul)
- **GO** : toujours.
- **Périmètre** : cloner, créer la branche `codex/fiche-00-cartographie`, installer l'environnement, lancer la suite de tests de base, relever pour chaque type de page (créature, objet, zone, recette, quête) quel script ou quel fichier le produit et s'il est relançable dans un clone GitHub.
- **Critères** : nombre de tests passés, échoués et expirés ; liste des générateurs avec statut « relançable » ou « données externes manquantes » ; confirmation que les chiffres de `INVENTAIRE-MANQUANTS.md` §0 se retrouvent (liens cassés 0, 1 033 créatures, 1 900 objets).
- **Livrable** : `docs/elite-refonte/CARTOGRAPHIE-GENERATEURS.md` (une PR doc).
- **NO-GO** : les tests de base échouent pour une raison étrangère à toi → rapporte et arrête-toi.

### FICHE-01 — Noms FR des créatures déjà connus (539)
- **GO** : FICHE-00 validée.
- **Périmètre** : créatures dont le titre FR (`<h1>`) est identique au titre EN **et** dont un nom FR différent existe pour le même identifiant dans `wiki/data/zones/*-bestiaire.json` ou `wiki/assets/atlas/positions-forever-491e16/*.json` (539 cas ; exemples : `fr/creatures/stonearm-5837` → « Bras-de-pierre », `fr/creatures/mo-grosh-enforcer-1179`).
- **Règle** : le nom FR doit venir d'**une** source du dépôt, avec le **même identifiant numérique**. S'il y a plusieurs noms FR différents pour un identifiant, ne rien changer et lister le cas.
- **Applique le nom FR à tous les endroits où le nom FR apparaît** : `<title>`, `<h1>`, fil d'Ariane, métadonnées `og:`/`description`, données structurées, encart « En résumé », liens depuis les pages de zone, `assets/search/` (champ FR du catalogue et des morceaux), `wiki/search-*.json`. Ne touche pas aux slugs ni aux pages EN.
- **Critères** : après exécution, le nombre de créatures FR = EN diminue de 539 moins les exclusions listées ; 0 régression de test ; 0 lien cassé ; la recherche trouve le nom FR.
- **Livrable** : PR `codex/fiche-01-noms-fr-creatures`, script `outils/fiches-donnees/fiche01.py`, `docs/elite-refonte/RAPPORT-FICHE-01.md` (liste complète des identifiants modifiés et des exclus).
- **NO-GO** : si le nom FR n'est pas rattaché à l'identifiant (correspondance par nom seul) → ne pas appliquer ce cas.

### FICHE-02 — Noms FR des objets déjà connus (47)
- **GO** : FICHE-01 validée.
- **Périmètre** : objets FR = EN avec un nom FR différent dans les données pour le même identifiant (47 cas).
- **Attention** : certains noms trouvés sont des variantes à suffixe aléatoire (« Brassards de barde de la baleine » pour « Bard's Bracers », id 6556). L'objet de la fiche est le **nom de base** ; applique seulement si le nom FR correspond au même objet (même identifiant, sans suffixe de variante). Liste les autres.
- **Critères / Livrable / NO-GO** : comme FICHE-01 (`codex/fiche-02-noms-fr-objets`, `RAPPORT-FICHE-02.md`).

### FICHE-03 — Sitemap des pages étape 22
- **GO** : décision de Mathieu confirmée dans la demande (par défaut : OUI pour outils, butin mondial, routes de farm, sources et licences ; NON pour favoris, forum, design-system, doublon podcast, page racine).
- **Périmètre** : ajouter à `wiki/sitemap.xml` les 8 URL : `/fr/outils/`, `/en/tools/`, `/fr/butin-mondial/`, `/en/world-loot/`, `/fr/routes-de-farm/`, `/en/farm-routes/`, `/fr/sources-et-licences/`, `/en/sources-and-licences/`, avec `hreflang` si le fichier en utilise pour les autres pages.
- **Critères** : 6 306 URL, 0 fichier manquant, format identique aux lignes existantes.
- **Livrable** : PR `codex/fiche-03-sitemap`.
- **NO-GO** : le sitemap est généré ailleurs avec une règle d'exclusion explicite → rapporte la règle.

### FICHE-04 — Routes de farm : noms et doublons
- **GO** : FICHE-02 validée.
- **Périmètre** : `wiki/data/da-farm.json` et les pages `fr/routes-de-farm/`, `en/farm-routes/` : noms mixtes (« Fool's Gold Vein », « Starsilver Vein » sans nom FR), doublons orthographiques (« Eglantine/Églantine », « Etouffante/Étouffante ») pour un même identifiant ou une même ressource.
- **Règle** : fusionne les doublons uniquement s'ils désignent la même ressource (même nom EN). Un nom FR manquant n'est ajouté que s'il figure dans une donnée du dépôt ; sinon laisse tel quel et liste-le.
- Les six catégories **Bois, Cristaux, Gemmes, Cuir, Lingots, Potions** restent « Non documenté » (aucune donnée de nœud dans le dépôt). N'ajoute aucun nœud.
- **Critères** : aucun nœud supprimé ou déplacé (682 nœuds avant, autant après, sauf fusion de doublons exacts documentés) ; les coordonnées sont intactes.
- **Livrable** : PR `codex/fiche-04-routes-farm`, `RAPPORT-FICHE-04.md`.
- **NO-GO** : une fusion changerait des coordonnées.

### FICHE-05 — Recettes : origine des patrons (« non indiqué »)
- **GO** : FICHE-02 validée.
- **Périmètre** : les 1 313 recettes de type `recipe-item` dans `wiki/data/da-metier-*.json` dont la source FR/EN contient « où l'obtenir : non indiqué » / « where to get it: not stated ». Recherche, **dans le dépôt seulement**, le patron/plan/formule/schéma correspondant (nom exact dans `assets/search/` ou les données de zone, ou id d'objet connu) et sa source (créature de butin avec taux, vendeur, zone).
- **Règle** : remplace « non indiqué » uniquement si le patron est identifié **sans ambiguïté** (identifiant objet unique) et si une source existe dans une donnée du dépôt ; cite la source dans le champ ou dans le rapport. Sinon laisse tel quel.
- Conserve exactement le reste du texte (prix d'achat) et le format du tableau (9 colonnes). Ne touche pas aux sources `trainer`, `reputation`, `quest`, `drop`, `vendor`.
- **Critères** : nombre de « non indiqué » avant/après ; 100 % des remplacements justifiés dans le rapport (recette, patron, id, source du dépôt) ; pages métiers/recettes régénérées si un générateur est relançable, sinon JSON et pages modifiés par script.
- **Livrable** : PR `codex/fiche-05-patrons`, `RAPPORT-FICHE-05.md` ; CSV `docs/elite-refonte/patrons-non-resolus.csv` (nom, métier, niveau) des recettes restées sans source.
- **NO-GO** : aucun patron n'est retrouvable dans le dépôt → livre le CSV seulement.

### FICHE-06 — Butin : rapport des taux manquants (pas de valeur ajoutée)
- **GO** : FICHE-00 validée.
- **Périmètre** : lecture seule des 50 JSON de zone et de `assets/loot/`. Produis, par zone, la liste des lignes officielles Forever sans taux (11 759 au total) et des paires objet/créature sans taux sur les fiches (236).
- **Règle absolue** : **n'écris aucun taux**. N'applique pas de taux Classic comme taux Forever.
- **Livrable** : `docs/elite-refonte/data/butin-sans-taux-par-zone.csv` (zone, id PNJ, nom FR, nom EN, id objet, nom objet, type de ligne), plus `docs/elite-refonte/RAPPORT-FICHE-06.md` avec les totaux par zone ; PR `codex/fiche-06-rapport-taux`.
- **NO-GO** : toute demande de combler les taux depuis une estimation ou DATA20 → refuse et signale.

### FICHE-07 — Noms et libellés à traduire (rapport pour Mathieu)
- **GO** : FICHE-01 et FICHE-02 validées.
- **Périmètre** : lister les entités dont le nom FR est vide (PNJ 400, quêtes 185 dont la quête 7741, objets du décor 299, objet 1) ou égal au nom EN sans autre source de nom FR dans le dépôt.
- **Règle** : **ne traduis pas**. Produis un CSV que Mathieu fait remplir.
- **Livrable** : `docs/elite-refonte/data/noms-fr-a-fournir.csv` (type, id, nom EN, zone, nom FR vide à remplir), et un script qui importera ce CSV rempli (mode `--check` d'abord) ; PR `codex/fiche-07-noms-a-traduire`.
- **NO-GO** : une entité n'a ni nom FR ni nom EN → liste-la dans une section « sans aucun nom ».

### FICHE-08 — PILOTE fiches PNJ : une zone, 25 fiches
- **GO** : FICHE-01, FICHE-02 et FICHE-05 validées **et** accord explicite de Mathieu.
- **Périmètre** : une seule zone (Durotar par défaut), 25 PNJ de `data/zones/durotar-bestiaire.json` sans fiche (`href.fr` nul), choisis parmi ceux qui ont au moins : nom FR **et** EN, niveau, rang, une coordonnée. Crée `fr/creatures/<slug>-<id>/` et `en/creatures/<slug>-<id>/` en copiant le gabarit d'une fiche créature existante (même HTML, mêmes classes, mêmes scripts), avec : nom, type et famille seulement s'ils existent, rang, niveau, zone (lien), coordonnées (lien Atlas si le gabarit le fait), butin (`#butin` et fichier `assets/loot/…` au même format que les fiches voisines). Les champs absents : « Non documenté » ou section omise comme sur les fiches voisines. Mets à jour `href` du JSON de zone, `assets/search/`, `sitemap.xml`, et les liens de la page de zone.
- **Critères** : chaque fiche FR a sa jumelle EN avec `hreflang` ; 0 lien cassé ; les tests passent ; ajout des 50 pages au sitemap ; aucun taux inventé.
- **Livrable** : PR `codex/fiche-08-pilote-pnj`, `RAPPORT-FICHE-08.md` (liste des 25 PNJ, champs présents/absents), captures non requises.
- **NO-GO** : le gabarit exige une donnée que le dépôt ne contient pas (ex. faction) → ne la fabrique pas : affiche « Non documenté » ou arrête-toi et demande une décision.
- **Mise à l'échelle** (FICHE-08B…) : uniquement après revue du pilote par Mathieu, une zone par PR.

### FICHE-09 — PILOTE fiches objets : une zone, 50 fiches
- **GO** : comme FICHE-08, après sa validation.
- **Périmètre** : 50 objets de la même zone (objets de `data/zones/<zone>-bestiaire.json` sans fiche FR) ayant nom FR **et** EN, qualité et type connus. Mêmes règles, gabarit `fr/objets/…` / `en/items/…`, section `#obtention` avec `assets/loot/items/<id>.json` générée **seulement** à partir de lignes déjà présentes dans les fichiers de butin de la zone (aucun taux inventé).
- **Livrable** : PR `codex/fiche-09-pilote-objets`, `RAPPORT-FICHE-09.md`.
- **NO-GO** : les données de la zone ne contiennent pas de source d'obtention fiable → ne crée pas de fiche sans section « Obtention » sourcée ; sinon « Non documenté ».

### FICHE-10 — Quêtes : analyse seulement (pas de création de fiches)
- **GO** : FICHE-00 validée.
- **Constat** : les 7 045 quêtes de zone n'ont que nom, niveau et niveau requis. Pas de donneur, receveur, coordonnées ni récompenses dans le dépôt.
- **Périmètre** : rapport indiquant, par champ nécessaire à une fiche de quête (donneur, receveur, zone, coordonnées, récompenses, chaîne), s'il existe dans le dépôt, avec chemin et nombre de quêtes couvertes.
- **Livrable** : `docs/elite-refonte/RAPPORT-FICHE-10-quetes.md` ; PR `codex/fiche-10-quetes-analyse`.
- **NO-GO permanent** : ne crée **aucune** fiche de quête tant que Mathieu n'a pas fourni une source avec droits clairs.

### FICHE-11 — Contrôle final Sources et licences
- **GO** : après chaque mission qui ajoute des données (08, 09, 05).
- **Périmètre** : vérifier `fr/sources-et-licences/` et `en/sources-and-licences/` : forever-db (`foreverfraddons/forever-db`), licence GPL-3.0, jeux de données utilisés, mention de l'indépendance vis-à-vis de Blizzard Entertainment. Corriger seulement ce qui manque, en FR et en EN.
- **Livrable** : PR `codex/fiche-11-sources` ou mention « rien à changer » dans le rapport de la mission.

## 4. Ce que tu ne fais pas

- Pas d'extension de périmètre (DATA20, base SQLite hors dépôt, estimations, cartes de PNJ hors Forever).
- Pas de refonte de design, pas de nouvelle feuille de style, pas de modification de la CSP.
- Pas de PR groupée : une mission, une PR.
- Pas de merge, pas de déploiement, pas de modification de `main`, de la production, de Hetzner, de ForgeCraft ni de Raveforge.

## 5. Format du rapport final (à chaque mission, dans la PR et en commentaire de fin)

```
MISSION : FICHE-XX — <titre>
BRANCHE : codex/fiche-XX-… (depuis feature/elite-22-css-unique @ <sha de base>)
PR : <lien>
DÉCISION : GO / NO-GO (+ raison en une phrase)

1. Résumé (3 lignes maximum)
2. Fichiers modifiés (nombre) et créés (liste), scripts ajoutés
3. Chiffres avant → après (tableau) : entités traitées, ignorées, en erreur
4. Sources utilisées (chemin du fichier du dépôt ; licence ; forever-db GPL-3.0 si concerné)
5. Exclusions et cas ambigus (liste complète, avec raison)
6. Vérifications : tests (passés / échoués / expirés + commande), git diff --check, liens cassés = 0, hreflang FR/EN, sitemap
7. Données restées « Non documenté » (comptage)
8. Risques / questions pour Mathieu
9. Confirmation des règles : WoW Forever seul ✔ · aucune donnée inventée ✔ · wk-site.css unique ✔ · CSP intacte ✔ · pied de page ✔ · aucun .env lu ✔ · aucun merge, déploiement ou accès à main ✔
```

Commence par FICHE-00. Ne passe à la mission suivante qu'après son rapport.

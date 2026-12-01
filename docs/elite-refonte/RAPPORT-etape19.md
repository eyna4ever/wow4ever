# RAPPORT — Étape 19 : recherche, noms horizontaux, langue choisie

Date : 1er décembre 2026, ~22:56 (Europe/Paris)  
Branche : `feature/elite-19-recherche-noms` (depuis `feature/elite-18-contraste-global` @ `30551fb9ade162ca061ecfdf6cd4578d96402e57`)  
Jeton de cache : **491e33** (`wk-design.css`, `wk-header.js`, `wk-nav-v13.js`/`css`, `wk-fiche.css`, `wk-search-catalog.mjs`)  
`main` : non touchée (`3efde03f`). **Pas de paquet de déploiement, pas de tag, pas de release, pas d’envoi serveur.** La mise en ligne attend le « Oui déploiement » de Mathieu.

Autorisation : [pt536u] (tester et corriger recherche / noms verticaux / noms FR ou EN seulement selon la version ; ne rien reconstruire, ne rien publier sans validation).

Prod au moment du travail : **491e32** (`releases/20261201T211151`). Forever uniquement. Design et CSP inchangés. Raveforge / ForgeCraft / `main` non touchés. Aucune fusion.

## Ce qui a été testé, et comment

Prévisualisation locale `python3 -m http.server` depuis `wiki/` (pas Flask `/community/`). Chromium headless Playwright (`/home/box/.cache/ms-playwright/chromium-1255/…/chrome`), viewports **1648×928** et **360×800**.

**Audit avant correctif** : 40 pages représentatives × 2 viewports = **80 combinaisons**, 3 requêtes typiques par ouverture réussie (Hogger, Durotar, monture/mount). Types couverts : accueil, objets (hub, collection montures, fiche), PNJ (liste + Hogger), quêtes, zones (Durotar), guides (hub, guide débutant), métiers, classes (hub + mage), races, encyclopédie, glossaire, actualités (index + article Ion), atlas, outils (simulateur de talents), wiki A–Z, JcJ, le jeu, communauté (`/fr/forum/`). FR et EN. Contrôles : ouverture (champ en-tête / overlay), visibilité du champ, résultats, clavier, clic sur un résultat, erreurs JS (`pageerror`), requêtes réseau en échec (chemins d’index JSON, 404), géométrie des textes « verticaux », écritures hors latin.

**Après correctif** : `tests/v491-design/test_refonte_etape19.py` (jeton, `setPanel` null-safe, catalogue langue choisie, CSS partagé, Playwright recherche + en-têtes loot 360) — **5/5 OK** (46 s). Non-régression `test_refonte_etape18.py` — **5/5 OK** (32 s). Contrôles manuels Playwright post-correctif : overlay sur pages profondes (objets, Durotar, atlas, mage, Hogger, items EN), 9 résultats Hogger, flèche bas, clic vers l’atlas, 0 `pageerror`, y compris à 360 px.

## Défauts trouvés

| # | Sujet | Gravité | Statut |
|---|---|---|---|
| 1 | Recherche : overlay ne s’ouvre pas hors accueil / A–Z | Bloquant | **Corrigé** |
| 2 | En-têtes de butin (et cellules serrées) affichés lettre par lettre à 360 px | Visible | **Corrigé** (composant partagé) |
| 3 | Faux positifs « texte vertical » : liens de citation `[4]` / `[6]` sur `/fr/objets/montures/` | Cosmétique (détecteur) | **Non un défaut** — laissés tels quels |
| 4 | Noms dans une langue autre que FR/EN dans les données servies | Demandé | **Aucun trouvé** dans les pages / index JSON ; scoring catalogue de l’autre langue (FR↔EN) **retiré** |
| 5 | `/fr/forum/` 404 sur le serveur statique de prévisualisation | Hors chrome wiki | **Non corrigé ici** (Flask non démarré, volontaire) |
| 6 | 404 `community/static/fonts/cinzel-latin.woff2` sur le serveur statique | Hors index de recherche | **Non corrigé ici** (prévisualisation, pas un 404 d’index JSON) |

**Comptes** : 4 défauts réels (1 bloquant, 1 d’affichage, 2 hors périmètre / prévisualisation). 2 corrigés. 2 non corrigés (forum Flask et police community, déjà connus). 1 faux positif. Langues tierces : 0 occurrence à retirer.

### 1. Recherche — cause

Ce n’était **pas** un problème de chemin relatif des index JSON selon la profondeur de page. `wk-header.js` résout `search-index.json`, `search-detail-{lang}.json`, `search-relations.json` et `search-synonyms.json` via `new URL(..., import.meta.url)` depuis le module à la racine du site. `data-registry` pointe correctement vers `/fr/wiki/` ou `/en/wiki/` à toutes les profondeurs. **0** 404 d’index de recherche dans l’audit. **0** erreur JS listée par le premier passage (attente trop courte / exception avalée selon les cas) ; le diagnostic ciblé a ensuite montré l’exception.

Cause réelle : `wk-header.js` mémorisait au chargement `tops = [...header.querySelectorAll('.wk-has-panel > .wk-top')]`. L’import `wk-nav-v13.js` **reconstruit** ensuite `nav.innerHTML`. Sur les pages sans champ de recherche en ligne (tout sauf accueil et A–Z, où `openSearch()` sort avant), `openSearch()` appelle `setDrawer(false)` → `closePanels()` → `setPanel` sur des boutons **détachés**. `panelOf(button)` renvoie `null` (l’`aria-controls` ne résout plus), d’où :

`TypeError: Cannot set properties of null (setting 'hidden')`

L’exception interrompait l’ouverture **avant** `overlay.hidden = false`. Le bouton existait, le champ `#wk-search-input` était dans le DOM mais restait caché.

Résultat avant : **24** requêtes OK / **94** échecs. Les 24 OK = uniquement `/fr/`, `/en/`, `/fr/wiki/`, `/en/wiki/` (8 combinaisons × 3 requêtes). Les 36 autres pages wiki (72 combinaisons) : « input not visible ». `/fr/forum/` : pas d’overlay (page d’erreur 404 du serveur statique).

Correctif commun dans `wiki/wk-header.js` : `setPanel` ignore les boutons `!isConnected` et n’écrit `.hidden` que si le panneau existe ; mêmes gardes sur le tiroir / burger.

### 2. Noms affichés de haut en bas — cause

Pas de `writing-mode` vertical. Cause : `overflow-wrap: anywhere` / `word-break: break-word` dans des colonnes de tableau **écrasées**. `html.wk-v13 body { overflow-x: hidden }` empêche le défilement horizontal de page. v13 enveloppe les tableaux (y compris `.wk-loot`) dans `.wk-v13-table-wrap` et appliquait `width: 100%; min-width: 0` plus `width: 1%` sur `th:nth-child(2)` et `th:last-child`. À 360 px, « Rareté » / « Rarity » mesurait ~17,6 px de large pour 146 px de haut (lettre à lettre). Idem Objet/Item, Qté/Qty (FR et EN, fiche Hogger).

Spécificité : `wk-fiche.css` `html[data-theme=wow] body.wk-elite-fiche .wk-loot table { width: 100% }` battait un premier `width: max-content` dans le design. Même après correctif fiche, la règle `width: 1%` du wrap v13 gardait les cellules plus étroites que leur contenu (`scrollWidth` 58 vs `clientWidth` 18).

Correctifs partagés (pas page par page) :

- `wiki/wk-design.css` (bloc étape 19) : tableaux / butin `overflow-wrap: normal; word-break: normal` ; en-têtes loot `white-space: nowrap` ; `.wk-loot` en `overflow-x: auto` ; table `width: max-content; min-width: 100%`.
- `wiki/wk-nav-v13.css` : wrap commun `width: max-content; min-width: 100%; table-layout: auto` ; règle `width: 1%` limitée par `:not(.wk-loot)` ; cellules loot `width: auto; min-width: min-content; white-space: nowrap` ; noms (`td:first-child`, `.wk-loot-name`) `white-space: normal; overflow-wrap: break-word; min-width: 8rem`.
- `wiki/wk-fiche.css` : même `max-content` / `min-width: 100%` / `table-layout: auto` sur les tables de fiche, en-têtes `nowrap`, `width: auto`. Toujours injecté uniquement par le header (`?v=491e33`).

Mesure après (Hogger FR, 360 px) : Objet 58×34, Rareté 66×34, Taux 65×34, Qté 45×34 (une ligne, `scrollWidth` = `clientWidth`). Vue carte « Butin mondial » : libellés RARETÉ / TAUX / QTÉ horizontaux.

Les citations `[4]` / `[6]` (14,8×44, `writing-mode: horizontal-tb`) ne sont pas un empilement de lettres d’un nom : ce sont des liens courts de note. Non modifiés.

### 3. Langues — ce qui a été cherché

Consigne : sur `/fr/` n’afficher que les noms FR, sur `/en/` que les noms EN ; ne pas récupérer ni afficher de noms russe, allemand, espagnol, chinois, etc. ; ne pas inventer un nom manquant.

- Index `search-index` : titres / descriptions / URL uniquement `fr` et `en`.
- Pages et JSON wiki générés : **0** alphabet cyrillique, CJK, arabe, etc. dans le texte visible ou les données d’index examinées. Les fichiers catalogue `assets/search/v49/de.json`, `ru.json`, etc. sont des **tranches de préfixe** de noms repliés (ex. « Déchireuse en arcanite »), pas des locales.
- Aucun index n’a été reconstruit (consigne « ne reconstruis rien »). Rien à retirer des JSON générés.
- Correctif code uniquement dans `wiki/wk-search-catalog.mjs` : `nameOf` / `zoneOf` / `pickLang` n’utilisent que la langue choisie, avec repli sur l’autre de FR/EN **si le nom choisi est vide** (pas d’invention). `scoreRow` ne matche plus le champ « alt » (l’autre langue). Les synonymes curatés FR↔EN sont laissés tels quels (alias, pas une troisième locale).

## Fichiers touchés

- `wiki/wk-header.js` : `setPanel` / tiroir null-safe ; imports `wk-nav-v13.js`, `wk-search-catalog.mjs`, `wk-fiche.css` en `?v=491e33`.
- `wiki/wk-search-catalog.mjs` : `TOKEN = '491e33'` ; langue choisie seule + repli FR/EN.
- `wiki/wk-design.css`, `wiki/wk-nav-v13.css`, `wiki/wk-fiche.css` : règles d’affichage horizontal des tableaux / butin.
- `wiki/wk-nav-v13.js` : `VER = '491e33'`.
- Jeton `wk-design.css?v=491e33` / `wk-header.js?v=491e33` sur les HTML wiki + `community/templates/base.html` (même périmètre que l’étape 18).
- Tests existants mis à jour pour 491e33 ; nouveau `tests/v491-design/test_refonte_etape19.py`.

## Captures

Hors dépôt, sur la machine de travail :

- Avant : `/workspace/elite-refonte/captures-etape19/avant/` (accueil, wiki, Hogger, montures, atlas, talents, Durotar, 1648 et 360, FR/EN).
- Après : `/workspace/elite-refonte/captures-etape19/apres/`
  - Overlay recherche : `apres_fr_1648_search.png`, `apres_fr_objets_1648_search.png`, `apres_fr_objets_360_search.png`, `apres_fr_zones_durotar_1648_search.png`, `apres_fr_guides_atlas-mondial_1648_search.png`, `apres_fr_classes_mage_1648_search.png`, `apres_en_items_1648_search.png`.
  - Butin Hogger 360 (après le dernier correctif `width: 1%`) : `apres_fr_hogger_loot_360.png` (liste complète, très haute), **`apres_fr_hogger_loot_360-entete.png`** (recadrage lisible des en-têtes / cartes), `apres_en_hogger_loot_360.png`, pages `apres_fr_creatures_hogger-448_360.png` et `apres_en_creatures_hogger-448_360.png`.

## Ce qui reste non testé

- `/community/` et `/fr/forum/` / `/en/forum/` en conditions réelles (app Flask, non démarrée ; `.env` non lu).
- Safari, Firefox, navigateurs iOS / Android réels (seulement Chromium headless).
- La production (491e32 en ligne) : aucun envoi, le correctif n’y est pas.
- Les ~6 308 pages une par une (échantillon représentatif + tests de non-régression seulement).
- Un basculeur clair/sombre : `theme.js` force toujours `data-theme="wow"`.
- Design-system et Armory : pas d’overlay de recherche, par conception (non régressés comme tels).
- Les synonymes FR↔EN du fichier d’alias restent actifs (curatés, pas des locales tierces).
- Recadrage visuel : sur la vue carte « Butin mondial » à 360 px, l’icône d’objet peut encore recouvrir le début de certains noms (« …hausseres en calicot ») — hors empilement vertical, non corrigé dans cette étape (à revoir si besoin).

## Décision demandée

Correctifs et tests terminés sur `feature/elite-19-recherche-noms`, jeton **491e33**. **Aucun paquet, tag, release ni `send.py`.** En attente de la validation de Mathieu, et d’un « Oui déploiement » distinct s’il souhaite la mise en ligne.

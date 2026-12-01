# RAPPORT — Étape 19 : recherche, noms horizontaux, langue choisie

Date : 1er décembre 2026, ~22:56 (Europe/Paris)  
Branche : `feature/elite-19-recherche-noms` (depuis `feature/elite-18-contraste-global` @ `30551fb9ade162ca061ecfdf6cd4578d96402e57`)  
Jeton de cache : **491e34** (après complément en-tête ; le travail recherche/noms était en **491e33**). Fichiers : `wk-design.css`, `wk-header.js`, `wk-nav-v13.js`/`css`, `wk-fiche.css`, `wk-search-catalog.mjs`, `wk-dashboard.css` (accueil).  
`main` : non touchée (`3efde03f`). **Pas de paquet de déploiement, pas de tag, pas de release, pas d’envoi serveur.** La mise en ligne attend le « Oui déploiement » de Mathieu.

Autorisations : [pt536u] (recherche, noms horizontaux, langue choisie) et [pt537u] (en-tête invisible partout — complément sur la même branche).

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
- La production (491e32 en ligne) : aucun envoi ; le correctif 491e34 n’y est pas. En prod, le chrome compact (logo, recherche, FR/EN, menu) est visible, mais le panorama ÉLITE et les écussons restent masqués.
- Les ~6 308 pages une par une (échantillon représentatif + tests de non-régression seulement).
- Un basculeur clair/sombre : `theme.js` force toujours `data-theme="wow"`.
- Design-system et Armory : pas d’overlay de recherche, par conception (non régressés comme tels).
- Les synonymes FR↔EN du fichier d’alias restent actifs (curatés, pas des locales tierces).
- Recadrage visuel : sur la vue carte « Butin mondial » à 360 px, l’icône d’objet peut encore recouvrir le début de certains noms (« …hausseres en calicot ») — hors empilement vertical, non corrigé dans cette étape (à revoir si besoin).

## Complément — en-tête « invisible » partout ([pt537u], jeton 491e34)

Date du complément : 1er décembre 2026, ~23:30 (Europe/Paris).

### Ce qui a été mesuré

Chromium headless, sans cache, sur la **production 491e32** (`https://wowkipedia.com`) et la branche locale **491e33 puis 491e34** (`http://127.0.0.1:8780`). 11 pages (accueil FR/EN, objets, fiche Cursed Felblade, Durotar, atlas, actualités, simulateur de talents, glossaire, encyclopédie, donjons-raids) × 4 largeurs (360, 768, 1648, 4K / 3840). Soit 88 combinaisons sur la prod et le même échantillon en local.

### Constat honnête — deux « en-têtes »

1. **En-tête global (bandeau chrome : logo/wordmark, recherche, FR/EN, menu, catégories v13)** : présent et visible en production et en local, à toutes les largeurs testées. Boîte mesurée (prod, identique en 491e33 avant correctif) : 54 px de haut à 360/768, 107 px à 1648 (barre + rangée de catégories), 131 px en 4K. `display:block`, `opacity:1`, `visibility:visible`, `position:sticky`, `y=0`, aucun recouvrement par un autre élément, 0 erreur JS sur le chrome. Le HTML `<header class="wk-header …" data-wk-header>` et `wk-header.js` 200 ne mentent pas : ce chrome-là n’est pas caché, pas à hauteur 0, pas hors écran.

2. **Bandeau panorama ÉLITE (illustration Alliance/Horde + écussons fournis à l’étape 03)** : **invisible partout**, en prod comme sur la branche avant correctif. L’élément `.wk-header-panorama` est bien injecté par `wk-header.js` (`is-elite-art`), mais `getComputedStyle` donne `display:none`, boîte 0×0. Les `.wk-crest` (écussons) également. C’est ce bandeau-là qui « n’est plus visible nulle part alors qu’il devrait être présent partout ».

### Cause exacte, depuis quand

Règles volontaires de l’étape 13 (chrome compact), commit `44894c8644`, 1er décembre 2026 16:08 (Europe/Paris), dans `wiki/wk-nav-v13.css` :

```css
/* Panorama d’en-tête trop haut pour le bandeau compact : on conserve le logo-w. */
html.wk-v13 .wk-header-panorama,
html.wk-v13 .wk-crest,
html.wk-v13 .wk-heroes,
html.wk-v13 .wk-art-side { display: none !important; }
```

Répétées plus loin (l. 785–787 après un correctif qui remettait `.wk-art-side` en `display: contents` pour ne pas perdre FR/EN et l’Armurerie). En complément, v13 forçait `--wk-art-min: var(--wk-v13-top)` (56–72 px), `min-height: var(--wk-v13-top) !important` sur la barre, et dans `wk-nav-v13.js` : extraction de la recherche au centre (`moveSearchToCenter`), `bar.append(tools)` hors du groupe d’art, et `el.style.display = 'contents'` sur `.wk-art-side`. Sur l’accueil seulement, `wk-dashboard.css` (étape 04b, `max-width: 800px`) réduisait encore `--wk-art-min` à 56 px.

Les anciens héros nain/tauren (`.wk-heroes`) étaient déjà remplacés par le panorama depuis l’étape 03 : les garder cachés est voulu.

**Depuis quand en production :** dès le premier paquet qui embarquait `wk-nav-v13.css`, au plus tard `deploy-v491-nav-elite-20261201` (étape 13f, jeton 491e27), puis les paquets 14 (491e28), 16, 17 et la prod actuelle 18 (491e32). Comparé à l’étape 03 / aux jetons 491e16–491e21 d’avant v13 : le panorama y était encore visible (captures `/workspace/elite-refonte/captures-etape03/`).

Pages affectées : **toutes les pages Forever** qui chargent le chrome v13 (c’est-à-dire presque tout le wiki), FR et EN, toutes largeurs. Pas un oubli sur une page profonde. Forum `.community` : hors périmètre (l’art ÉLITE n’y est pas appliqué, volontaire depuis l’étape 03).

### Correctif (point partagé, design restauré pas réinventé)

Jeton **491e34**, même branche `feature/elite-19-recherche-noms`.

- `wiki/wk-nav-v13.css` : ne plus masquer panorama ni écussons ; réappliquer les mesures de `wk-design.css` `.is-elite-art` (étape 03) : hauteur `72px` sous 700 px, `clamp(96px, 100vw * 178/2172, 178px)` au-delà (178 px en 4K) ; grille `1fr auto 1fr` pour recentrer le wordmark ; recherche en icône à gauche (référence étape 03, pas le champ large du bandeau compact). Sous 700 px : `auto minmax(0,1fr) auto` pour éviter que FR/EN ne recouvre le titre ; logo W masqué seulement sous 700 px afin que « WOWKIPEDIA » tienne en entier à 360 px. `.wk-heroes` reste caché.
- `wiki/wk-nav-v13.js` : la recherche est replacée dans `.wk-art-left` (écusson + loupe) ; plus d’extraction des outils ni de `display:contents` inline.
- `wiki/wk-dashboard.css` : suppression de `--wk-art-min: 56px` sur l’accueil mobile. Jeton dashboard des pages d’accueil passé à 491e34.

La rangée de catégories v13, le rail, FR/EN, l’Armurerie et l’ouverture de la recherche (correctif 491e33) sont conservés. CSP inchangée.

Mesures après (local 491e34) : panorama `display:block`, inView, hauteurs 72 / 96 / 135 / 178 px (360 / 768 / 1648 / 4K). Wordmark centré (écart 0 px au desktop). Écussons visibles. Recherche (loupe) : overlay + résultats Hogger toujours OK sur accueil et `/fr/objets/`, 360 et 1648.

### Captures

- Prod / état avant (chrome compact, panorama absent) : `/workspace/elite-refonte/captures-etape19/header-prod/` et `…/header-local/` (prises sur 491e32 / 491e33 avant correctif).
- Après 491e34 : `/workspace/elite-refonte/captures-etape19/header-apres/` — notamment `apres_accueil-fr_360.png`, `apres_accueil-fr_768.png`, `apres_accueil-fr_1648.png`, `apres_accueil-fr_4k.png`, plus objets, fiche, atlas, etc.
- Référence étape 03 (en-tête voulu) : `/workspace/elite-refonte/captures-etape03/`.

### Tests

`test_refonte_etape19.py` enrichi : garde CSS/JS (panorama non masqué, plus de `display:contents` / `bar.append(tools)`, plus de 56 px accueil) et test Playwright qui **échoue si l’en-tête ou le panorama est invisible** (échantillon × 360/1648, plus 768/4K sur accueil, objets, atlas). Non-régression étape 18 + recherche/loot étape 19 relancées.

## Décision demandée

Correctifs (recherche, noms, langues, et restauration de l’en-tête ÉLITE) terminés sur `feature/elite-19-recherche-noms`, jeton **491e34**. **Aucun paquet, tag, release ni `send.py`.** En attente de la validation de Mathieu, et d’un « Oui déploiement » distinct s’il souhaite la mise en ligne.

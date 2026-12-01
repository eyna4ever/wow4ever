# RAPPORT — Étape 20 : navigation (affichage au changement de page) et carte après recherche

Date : 1er décembre 2026, ~23:50 (Europe/Paris)  
Branche : `feature/elite-20-navigation-carte` (depuis `feature/elite-19-recherche-noms` @ `3cb2b6a3961acd0b6d597d6681b999a9d2a42010`)  
Jeton de cache : **491e35**. Fichiers touchés : `wk-atlas.css`, `wk-atlas.mjs`, `wk-nav-v13.css` / `wk-nav-v13.js`, `wk-header.js`, jetons `wk-header.js?v=491e35` dans les HTML, `wk-atlas.css?v=491e35` sur les deux pages Atlas.  
`main` : non touchée (`3efde03f`). **Pas de paquet de déploiement, pas de tag, pas de release, pas d’envoi serveur.** La mise en ligne attend le « Oui déploiement » de Mathieu.

Autorisation : [pt539u].

Prod au départ de cette étape : **491e34** (`releases/20261201T223049`). Forever uniquement. Design et CSP inchangés. Raveforge / ForgeCraft / `main` non touchés. Aucune fusion. Aucune reconstruction d’index, aucune nouvelle dépendance.

Prévisualisation locale : `python3 -m http.server 8780` depuis `wiki/` (pas Flask `/community/`).

## Ce qui a été testé, et comment

Chromium headless Playwright (`/home/box/.cache/ms-playwright/chromium-1255/…/chrome`), viewports **360×800**, **768×1024**, **1648×928**, FR et EN.

**Audit avant correctif** (`/tmp/v491-etape20/audit.py`, 52 lignes dans `/tmp/v491-etape20/audit.json`) :

- Recherche « Hogger » puis clic sur un résultat Atlas, depuis `/fr/`, `/fr/objets/`, `/fr/zones/durotar/`, `/fr/classes/mage/`, `/en/`, `/en/items/`, `/fr/guides/atlas-mondial/`, aux trois largeurs.
- Navigation successive par `page.goto` sur 13 types de pages (objets, fiche Hogger, Durotar, atlas, actualités, mage, encyclopédie, glossaire, donjons-raids, métiers, races, accueil EN, world-atlas) à 360 et 1648, plus deux retours arrière.
- Tentative de clic menu « Objets » à 1648 (le sélecteur tombait sur un lien de panneau encore masqué — artefact de test, pas un défaut d’affichage du bouton).

**Après correctif** : `tests/v491-design/test_refonte_etape20.py` — jeton 491e35, ratio de cadre, tuiles `eager`, `overflow-x: clip`, `pageshow`, Playwright recherche→clic (taille nulle / carte noire / overlay resté ouvert / en-tête hors vue = échec), navigation successive (clic de lien visible sinon `goto`) sur 13 types + retour arrière, ouverture du menu Catégories « Objets » puis lien du panneau. **4/4 OK** (dont le Playwright en 95 s). Non-régression `test_refonte_etape19.py` — **7/7 OK**.

Captures : `/workspace/elite-refonte/captures-etape20/avant/` et `…/apres/` (pages complètes + cadres `map_*`).

## Défauts trouvés

| # | Sujet | Gravité | Statut |
|---|---|---|---|
| 1 | Carte Atlas noire / mal cadrée après « je cherche puis je clique » (surtout 360 px ; bande noire à 768) | Bloquant (mobile) | **Corrigé** |
| 2 | En-tête disparu après arrivée sur l’Atlas (scroll + `position:sticky` cassé à 360/768) | Visible | **Corrigé** |
| 3 | Overlay recherche resté ouvert / `overflow:hidden` bloquant après le clic | Demandé | **Non reproduit** (déjà fermé au clic ; `?q=` sur l’Atlas ne rouvre pas l’overlay) |
| 4 | Taille de carte nulle | Demandé | **Non reproduit** (cadre 264×256 avant correctif, pas 0 ; le problème était le ratio) |
| 5 | Navigation par `goto` : flash FOUC, en-tête dupliqué, overlay resté, token `?v=` incohérent à l’arrivée | Demandé | **Non reproduit** sur l’échantillon |
| 6 | 404 `/community/static/fonts/cinzel-latin.woff2` sur le serveur statique | Hors périmètre / déjà connu | **Non corrigé ici** |
| 7 | Bande sombre en bas du cadre une fois zoomé sur un point tout au sud (Hogger y≈92,9) | Cosmétique possible | **Laissé** — après correctif le ratio est 1002/668 ; le bas de l’extrait correspond au bord sud de la tuile / au zoom, pas à un cadre vide |

**Comptes** : 2 défauts d’affichage réels corrigés (carte + en-tête sticky). 3 points demandés non reproduits (overlay, taille nulle, FOUC/duplication sur l’échantillon). 1 404 de prévisualisation déjà connu, non corrigé. 1 bande sombre résiduelle au zoom sud, non traitée comme un cadre cassé.

### 1. Carte — cause

Ce n’était **pas** un overlay resté ouvert, ni un `overflow:hidden` de `html.wk-search-open`, ni une taille nulle au moment de la mesure, ni des tuiles 404 (les WebP Elwynn sont présentes).

`html.wk-v13 .wk-map-frame { min-height: 16rem; }` (28rem aux très grandes largeurs) s’applique à l’Atlas, qui n’est **pas** dans `.wk-v13-fiche-band` (où l’étape 13e avait déjà forcé `aspect-ratio: 1002/668` et `min-height: 0`). À 360 px, un cadre ~264 px de large devrait faire **176 px** de haut (1002/668). Le `min-height: 16rem` le forçait à **256 px** (quasi carré). Les tuiles gardaient le ratio large ; il restait une zone vide sous l’image. `applySearchFocus` → `focusViewOnLocations` zoome jusqu’à 6× sur les positions (Hogger ≈ 25, 92,9, bord sud). Le clamp de vue montrait alors **uniquement** la zone vide : fond noir et pastilles empilées. À 768, le décalage était plus petit (bande noire sous le terrain). À 1648, largeur 1048 px → hauteur naturelle 699 px, supérieure au min-height : la carte s’affichait.

Facteurs aggravants : tuiles en `loading: 'lazy'` (cadre parfois hors écran au moment de l’insertion) ; `scrollIntoView({ block: 'center' })` qui enfonçait la page ; `applyView()` appelé **avant** `buildTiles()` (la classe `wk-a-std` n’était pas encore posée).

Correctif partagé (portée `.wk-atlas`) : même principe que l’étape 13e — `aspect-ratio` des tuiles, `min-height: 0`, tuiles et images qui remplissent le cadre, tuiles `eager`, `refitMap` sur `resize` / `ResizeObserver` / `pageshow`, `scrollIntoView({ block: 'nearest' })` + `scroll-margin-top` sous l’en-tête sticky. Les tests échouent si le cadre a une taille < 80 px, si aucune tuile n’est chargée ou visible, si une capture du cadre est presque entièrement noire, ou si l’overlay est encore ouvert.

Après correctif, le cadre vaut 264×176 (360), 672×448 (768), 1048×699 (1648) — ratio 1,50.

### 2. En-tête au changement de page / après le clic — cause

À 360 et 768, après le clic, `header.y = -1286` et `scrollY = 1286` : l’en-tête n’était pas resté sticky. Sur mobile, `html.wk-v13, html.wk-v13 body { overflow-x: hidden; }` (et la variante `.wk-v13-mobile`) fait calculer `overflow-y` à `auto`, ce qui crée un contenant de défilement. `position: sticky` ne s’accroche plus : le `scrollIntoView` du cadre Atlas emportait l’en-tête hors écran. À 1648, `overflow` restait `clip` / `visible` : l’en-tête restait en `y = 0`.

C’est le défaut d’affichage reproductible « quand je change de page » dans ce scénario (arrivée sur l’Atlas depuis la recherche, et plus généralement tout défilement mobile). L’audit par `goto` sans défilement ne le voyait pas.

Correctif : `overflow-x: clip` à la place de `hidden` sur `html`/`body` (le site utilisait déjà `clip` dans `wk-design.css` ; `clip` ne crée pas ce contenant). `pageshow` (bfcache) referme l’overlay recherche si la page est restaurée, recalcule `--v39-head`, et rappelle `fitZoneMap` / `refitMap`. Après correctif : `headerY = 0` à 360, 768 et 1648, overlay fermé, `overflow` mobile `clip visible`.

Les clics de navigation successive et le retour arrière, après correctif, n’ont pas laissé d’overlay ouvert ni d’en-tête dupliqué ou invisible sur l’échantillon.

## Chemins des captures

Avant (défaut visible) :

- `/workspace/elite-refonte/captures-etape20/avant/afterclick_fr_fr_360.png` — carte noire, en-tête hors écran
- `/workspace/elite-refonte/captures-etape20/avant/afterclick_fr_fr_768.png` — terrain + bande noire sous le cadre
- `/workspace/elite-refonte/captures-etape20/avant/afterclick_fr_fr_1648.png` — tuiles visibles, en-tête OK, chrome Atlas un peu masqué par le sticky

Après (même scénario recherche Hogger → clic) :

- `/workspace/elite-refonte/captures-etape20/apres/afterclick_fr_360.png` et `map_fr_360.png` — en-tête visible, terrain + repères
- `/workspace/elite-refonte/captures-etape20/apres/afterclick_fr_768.png` et `map_fr_768.png`
- `/workspace/elite-refonte/captures-etape20/apres/afterclick_fr_1648.png` et `map_fr_1648.png`
- Autres départs : `afterclick_fr_objets_{360,1648}.png`, `afterclick_en_{360,1648}.png`, `afterclick_fr_zones_durotar_360.png`, plus les `search_*` et `nav_atlas_1648.png` / `nav_objets_360.png`

## Ce qui reste non testé

- Navigateurs autres que Chromium headless (Safari, Firefox, appareils iOS/Android réels).
- Viewport 4K / 3840 px sur ce scénario Atlas (l’étape 19 a testé le chrome à 4K, pas le clic recherche→carte).
- Toutes les zones Atlas et toutes les fiches de zone (le correctif de ratio est partagé pour l’Atlas ; les fiches avaient déjà l’étape 13e). Autres requêtes que « Hogger ».
- Simulation réelle du bfcache (`pageshow` avec `persisted=true`) : le gestionnaire est en place, pas exercé bout-en-bout dans Playwright.
- Flash FOUC mesuré image par image pendant le chargement (seulement l’état une fois `domcontentloaded` + pause).
- Production / CDN (cette branche n’est pas déployée). Serveur statique local : pas `/community/`.
- Ancres internes et bouton « précédent » du chrome site (le test a utilisé `go_back` du navigateur).

## Décision demandée

Pas de paquet, pas d’envoi. Branche `feature/elite-20-navigation-carte`, jeton **491e35**, en attente de la validation / du « Oui déploiement ».

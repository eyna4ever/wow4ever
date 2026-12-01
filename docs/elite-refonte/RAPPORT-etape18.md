# RAPPORT — Étape 18 : contraste AA global + article Ion Hazzikostas

Date : 1er décembre 2026, ~22:00 (Europe/Paris)  
Branche : `feature/elite-18-contraste-global` (depuis `feature/elite-17-contraste` @ `459ac29846`)  
Jeton de cache : **491e32** (`wk-design.css`, `wk-header.js`, `wk-nav-v13.js`/`css`, `wk-crafting.css`, `wk-talents.css`, `wk-leveling.css`, `wk-atlas.css`)  
`main` : non touchée (`3efde03f`). **Pas de paquet de déploiement, pas de tag, pas de release, pas d’envoi serveur.** La mise en ligne attend le « Oui déploiement » de Mathieu.

Autorisations : [pt532u] (balayage / correctif de contraste) et [pt534u] (article Ion sur la même branche / futur paquet).

## Périmètre de l’audit avant correctif

- Inventaire : **6 306 pages** du wiki Forever (hubs + feuilles objets/PNJ/zones/guides, FR et EN).  
- Combinaisons : **12 612** (chaque page en 1648×928 et 360×800).  
- Attente initiale : `domcontentloaded` + 80 ms (trop courte pour le chrome JS).  
- Résultat brut : **369** paires sous AA, sur **148** pages, **0** erreur de crawl.  
- Dont artefacts à écarter :
  - **100** paires Armory `#54575D` sur `#0B0F17` (2,65:1) : couleur `:disabled` du user-agent, mesurée avant que le libellé conçu (`--wk-v13-text`) ne s’applique. Recheck à 300 ms : plus d’échec Armory.
  - **12** paires (4 textes × 2 langues × parfois les deux viewports) « Error response 404 » sur `/fr/forum/` et `/en/forum/` : le serveur statique de prévisualisation ne sert pas l’app Flask `/community/`. Ce n’est pas le chrome du site.
- Défauts partagés restants (hors artefacts) : CTA Discord or, îlots parchemin + encre sombre dans les feuilles d’outils injectées tardivement, pastilles `.v16-tag` des actualités, pastille de coordonnées de l’Atlas, bouton or « Comparer » du simulateur de talents (3,88:1).

Les pages de l’article Ion, ajoutées pendant le crawl, n’étaient **pas** dans les 6 306 ; elles ont été auditées à part (0 échec avant correctif, 0 après).

## Cause

Même famille que l’étape 17 : l’étape 02 a remappé `--q-ink` / `--c-ink` vers l’encre claire ÉLITE (`--wk-text`), mais plusieurs surfaces gardaient un fond parchemin dur, et une règle de liens gagnait sur un CTA or.

1. **CTA primaire or** `a.wk-ds-action.is-primary` (« Se connecter / Sign in with Discord ») : `html[data-theme=wow] body.v2 a` / `body.v39 a { color: var(--wk-link) }` (`#8CB8FF`) battait la couleur d’encre prévue. Ratio **1,14:1** sur `#E9BD42`.
2. **Feuilles d’outils injectées après coup** (`wk-crafting.css`, `wk-talents.css`, `wk-leveling.css`, chargées par les `.mjs` depuis `wk-header.js`) : elles redéfinissaient `--ink:#2A1C0E` et des fonds `#FBF3DF` / `#FFFAf0` / dégradés crème, et **écrasaient** le remap déjà présent dans `wk-tools.css`. Légendes et libellés `#2A1C0E` sur panneau `#0B1C2A` (**1,05:1**) ; textes clairs sur crème (**1,08–1,59:1**) ; bouton « Comparer » encre `#07131F` sur or `#866F3C` (**3,88:1**, sous 4,5:1).
3. **Pastilles d’actualité** `.v39 .v39-infobox .v16-tag` dans `v2.css` : fond `#F3E8CC` + `color: var(--c-ink)` déjà claire (**1,01:1**). La règle étape 17 de `wk-design.css` ne changeait que le `text-shadow`.
4. **Coordonnées Atlas** `.wk-atlas-xy` dans `wk-atlas.css` (chargé après `wk-design.css`) : fond `#E1D6B8` + encre claire (**1,17:1**).

Direction artistique ÉLITE conservée (navy / or, pas de retour au parchemin). CSP, Raveforge/ForgeCraft, footer, `main` : inchangés. Forever uniquement.

## Sélecteurs corrigés (composants partagés, pas page par page)

- `wiki/wk-design.css` (bloc étape 18) :
  - `a.wk-ds-action.is-primary` (y compris `:hover` / `:focus-visible`, accueil et design-system) : `color: var(--wk-elite-ink)` sur `background: var(--wk-elite-gold)` ;
  - `.v16-tag` / `.v39-infobox .v16-tag` : fond `--wk-elite-raised`, texte `--wk-elite-text`.
- `wiki/wk-crafting.css`, `wiki/wk-talents.css`, `wiki/wk-leveling.css` : jetons `--ink` / `--ink2` / `--edge` / `--gold-d` remappés vers les jetons ÉLITE ; fonds crème remplacés par `--wk-elite-panel` / `--wk-elite-raised` ; liens et alertes vers `--wk-elite-blue` / `--wk-elite-orange` / `--wk-elite-green` ; nœuds et bouton `.wk-tal-btn.is-gold` en or `#E9BD42` + encre `#07131F`.
- `wiki/wk-atlas.css` : `.wk-atlas-xy` panneau ÉLITE + texte clair.
- `wiki/wk-nav-v13.css` : couleur explicite du libellé Armory `:disabled` / `aria-disabled` (`--wk-v13-text`), pour ne plus dépendre du GrayText du navigateur pendant le chargement.
- Versions `?v=491e32` dans les `.mjs` d’outils, l’import `wk-nav-v13.js` de `wk-header.js`, les 2 pages Atlas, et **6 307** HTML (`wk-design.css` / `wk-header.js`), plus `community/templates/base.html`.

## Ratios avant / après (WCAG 2.2 AA : 4,5:1 texte normal, 3:1 grand texte)

| Couple | Avant | Après | Seuil |
|---|---|---|---|
| CTA Discord `#8CB8FF` sur or `#E9BD42` | **1,14:1** | encre `#07131F` sur `#E9BD42` **10,54:1** | 4,5 |
| Légendes d’outils `#2A1C0E` sur panneau `#0B1C2A` | **1,05:1** | `#EEEAE2` sur `#0B1C2A` **14,42:1** | 4,5 |
| Texte / muted d’outils sur crème `#FBF3DF` | **1,08:1 / 1,59:1** | `#EEEAE2` / `#B8C5D0` sur `#0B1C2A` **14,42:1 / 9,83:1** | 4,5 |
| Pastilles `.v16-tag` `#E2E8F0` sur `#F3E8CC` | **1,01:1** | `#EEEAE2` sur `#142B3C` **12,15:1** | 4,5 |
| Coordonnées Atlas `#E2E8F0` sur `#E1D6B8` | **1,17:1** | `#EEEAE2` sur `#0B1C2A` **14,42:1** | 4,5 |
| Bouton « Comparer » `#07131F` sur `#866F3C` | **3,88:1** | `#07131F` sur `#E9BD42` **10,54:1** | 4,5 |
| Armory (timing UA) `#54575D` sur `#0B0F17` | 2,65:1 à 80 ms | `--wk-v13-text` sur fond Armory (AA à 300 ms + couleur désactivée explicite) | 4,5 |

Hover / focus du CTA Discord : recontrôle Playwright (accueil FR/EN, design-system, 1648 et 360) — **0** échec après correctif (encre conservée au survol).

## Audit après correctif

- Recrawl ciblé : les pages qui échouaient avant + hubs + article Ion, **141 pages × 2 viewports = 282 combinaisons**, attente 500 ms (et sélecteur d’outils / chrome).  
- **16** paires restantes, uniquement sur `/fr/forum/` et `/en/forum/` (4 textes de la page d’erreur du serveur statique Python, 2 viewports) : **hors CSS du site**.  
- **0** échec de contraste sur le chrome Forever, les outils, l’Atlas, les actualités, l’accueil (y compris hover CTA) et les pages Ion.  
- Le recrawl intégral des 6 306 pages n’a pas été rejoué après coup (durée). Le corpus hors des 148 pages défaillantes n’avait **aucun** échec CSS dans l’audit avant (hors artefact Armory 80 ms).

## Article « Ion Hazzikostas devient producteur exécutif de World of Warcraft »

Ajout préparé sur la même branche (t534u), pour partir avec le correctif dans le **futur** paquet 491e32. Aucune donnée inventée : faits et citations issus du brouillon de veille et de la lettre officielle Blizzard (HTTP 200 vérifié le 1er décembre 2026, Europe/Paris) :

- https://news.blizzard.com/fr-fr/article/24315284/un-mot-de-holly-longdale-et-ion-hazzikostas  
- https://news.blizzard.com/en-us/article/24315284/a-note-from-holly-longdale-and-ion-hazzikostas  

Publication de la lettre : 2026-11-30T21:15Z (22:15 Europe/Paris). Date de carte / événement : 2026-11-30 ; « Mis à jour » : 2026-12-01. Les points « À confirmer » / « To be confirmed » restent non sourcés, comme dans le brouillon. Lien « à lire aussi » uniquement vers l’article de lancement déjà en ligne.

Fichiers ajoutés ou mis à jour pour l’article :

- `veille/articles/2026-12-01-ion-hazzikostas-producteur-executif-de-wow.md` (source)
- `wiki/fr/actualites/ion-hazzikostas-producteur-executif-de-wow/index.html`
- `wiki/en/news/ion-hazzikostas-wow-executive-producer/index.html`
- `wiki/fr/actualites/index.html` et `wiki/en/news/index.html` (21 articles, Ion en tête)
- `wiki/fr/index.html` et `wiki/en/index.html` (widget actualités, tuile 21→22)
- `wiki/fr/wiki/index.html` et `wiki/en/wiki/index.html` (A–Z, 16→17)
- `wiki/sitemap.xml` (6 296 → 6 298 URL)
- `wiki/search-index.json`, `wiki/search-detail-fr.json`, `wiki/search-detail-en.json`
- `wiki/assets/dashboard/dashboard-491e09.json`, `wiki/assets/dashboard/news-index-card-dates.json`

Pages locales : http://127.0.0.1:8780/fr/actualites/ion-hazzikostas-producteur-executif-de-wow/ et http://127.0.0.1:8780/en/news/ion-hazzikostas-wow-executive-producer/ (HTTP 200). Liens officiels et lien interne de lancement vérifiés.

## Futur paquet (uniquement après « Oui déploiement »)

Rien n’est empaqueté, tagué, ni envoyé à ce stade. Le paquet 491e32, s’il est autorisé, serait un overlay à partir de la prod actuelle (491e31, `releases/20261201T202235`) et contiendrait **en plus** du correctif de contraste (CSS/JS listés plus haut et jeton 491e32 sur les HTML) :

- les deux pages d’article FR/EN ;
- les index actualités, accueil, encyclopédie A–Z ;
- `sitemap.xml`, index de recherche, cartes dashboard.

Pas de merge `main`, pas de `send.py`.

## Tests

- `tests/v491-design/test_refonte_etape18.py` : jeton 491e32 (HTML, header, nav, outils, atlas), règles CSS partagées, ratios de jetons, présence de l’article / sitemap / recherche, Playwright contraste AA (accueil, design-system, actualités + Ion, Atlas, talents, leveling, recettes, montures, fiche objet, Hogger, Durotar — 360 et 1648, hover CTA).  
- Tests existants : seuls les asserts `wk-design.css?v=491e31` / `wk-header.js?v=491e31` passent à **491e32** (les jetons bestiaire 491e30 internes restent).

## Captures et prévisualisation

- Avant : `/workspace/elite-refonte/captures-etape18/avant/`
- Après : `/workspace/elite-refonte/captures-etape18/apres/` (mêmes hubs FR/EN 1648 et 360, CTA Discord + hover/focus, Armory, Atlas, simulateur de talents, générateur de leveling, recettes, article Ion + index actualités)
- Prévisualisation locale : http://127.0.0.1:8780/ (non déployée)

## Ce qui n’a pas été testé / n’est pas corrigé

- L’app Flask live `/community/` (templates `community/` reçoivent le jeton 491e32 dans `base.html`, mais l’instance n’a pas été démarrée — pas de lecture `.env`). `/fr/forum/` et `/en/forum/` restent une 404 du serveur statique en local.
- Pas Safari / Firefox / iOS (Chromium Playwright seulement).
- `prefers-color-scheme` : le site force `data-theme="wow"` (`theme.js`) ; il n’y a pas de mode clair distinct.
- Densités ultra/confort/TV : les couleurs corrigées ne dépendent pas de la densité ; pas de nouvelle matrice complète densité × page.
- Capture rapprochée Armory à 360 px : le champ n’est pas visible (libellé masqué en CSS mobile, même constat à l’étape « avant »). Hover / focus du CTA Discord à 360 px : obtenus au second essai (fichier `apres_fr_cta-discord-hover_360.png` et `-focus_360.png`). Le recrawl 360 a mesuré le contraste du CTA (0 échec).
- Recrawl intégral 6 306 pages non rejoué après correctif (voir ci-dessus).
- Pas la production, pas de manette (hors périmètre).

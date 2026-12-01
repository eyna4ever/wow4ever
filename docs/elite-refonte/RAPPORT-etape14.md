# Étape 14 — Finalisation UX/UI, corrections techniques

**Branche :** `feature/elite-14-finalisation` (créée depuis `feature/elite-13-nav` @ `bd2907120`)  
**Jeton :** `wk-header.js?v=491e28` (`VER` de `wk-nav-v13.js` 491e28)  
**Date :** 1er décembre 2026, Europe/Paris  
**Pas de fusion `main`, pas de déploiement, pas de release GitHub, pas d’envoi serveur, pas de Raveforge / ForgeCraft.**  
`main` reste à `3efde03f`. La 491e27 est déjà en production ; cette branche n’y touche pas.

Modifications mutualisées dans les composants partagés (`wiki/wk-nav-v13.js`, `wiki/wk-nav-v13.css`) plus jeton de cache, pages de bascule `/fr/forum/` et `/en/forum/`, et tests. Aucune donnée inventée, CSP inchangée, pied « Site indépendant et non officiel de Blizzard Entertainment. » conservé, cartes interactives conservées, **aucune compatibilité manette / télécommande**.

Prévisualisation locale : `python3 -m http.server 8014` sur `wiki/` — http://127.0.0.1:8014/ (aussi noté dans `/workspace/elite-refonte/captures-etape14/preview-url.txt`).

## P1 — UX/UI (fait)

Référence : `/workspace/elite-refonte/ref-nav/reference-apres-durotar.png`, comparée au tableau d’écarts de l’étape 13 et aux captures 13f.

- **Sommaire de fiche zone (PC ≥ 1100 px, y compris 4K)** : titre + texte publié à gauche, panorama existant au-dessus de l’encart à droite, puis carte | lieux | encart. Mesuré à 1648×928 et 3840×2160, FR et EN (Durotar). À 1024 px le hero reste compact (pas de split) pour garder les lieux au-dessus du pli (sommet mesuré à 401 px / 768 de haut).
- **Encart** : icônes SVG de champs (continent, faction, niveau, capitale, type), nom sourcé, valeurs inchangées (Durotar : Kalimdor, Horde, 1–14, Orgrimmar, Type « Zone »). Pas de « Zone extérieure » ni de 1–15 (non sourcés). L’image de l’encart réutilise le panorama déjà publié. Marque de faction : pictogramme SVG, pas un écusson bitmap (droits non tranchés).
- **Lieux principaux** : une colonne sur grand écran, libellés et résumés déjà sourcés. **Pas de miniatures inventées.**
- **Bandeau des catégories** : icônes un peu plus grandes, espacement et centrage rapprochés de la maquette, 6 entrées, Monde actif souligné.
- **Rail rétractable** : cadre doré, bouton actif (icône visible sur fond sombre, liseré or), flyout Monde sans Outreterre, préférence `localStorage['wk-rail']` inchangée, icône forum à la place du « F ».
- **Harmonisation des fiches** : les encarts `.v39-infobox` / `.v2-infocard` (ex. Hogger « En résumé ») reprennent la typo et le cadre de l’encart de zone, via une classe partagée.
- **Mobile / PC / 4K** : pas de débordement horizontal mesuré (voir tests). Mobile : hero en bandeau conservé, fil d’Ariane lisible à 360.

Texte sous le titre : présentation déjà publiée (« 90 PNJ… »), **pas** le paragraphe marketing de la maquette.

## P2 — Technique (fait, dans cet ordre après P1)

- **Forum.** Dans le dépôt, les liens de menu, de pied et de rail pointent déjà vers `/community/` (route Flask `forum()` dans `community/app.py`). Aucun `href="/fr/forum/"` trouvé dans le wiki ou le chrome. Pour le 404 constaté en prod sur `/fr/forum/`, deux pages statiques `wiki/fr/forum/index.html` et `wiki/en/forum/index.html` redirigent vers `/community/` (`refresh` + `location.replace`, `noindex,nofollow`, hors sitemap). **Non déployé** : le 404 prod ne changera qu’après un « Oui » de mise en ligne. Le forum lui-même n’a pas été modifié.
- **Cache / perf.** Jeton de cache 491e28 sur le header et le chrome (SEARCH_V 491e08, design 491e21, HEADER_V 491e08 inchangés). Chargement différé (`loading=lazy`) des images du `main` qui ne sont ni prioritaires (`fetchpriority=high`) ni dans le hero / panorama / encart. Aucune dépendance nouvelle, rien de payant.
- **Droits des illustrations** — uniquement ce qui est étayé dans le dépôt, rien d’affirmé sans preuve :
  - Écussons et panorama d’en-tête (`wiki/assets/header/`) : déjà inventoriés dans `docs/elite-refonte/ecussons-et-panorama.md` (étape 12). **Origine / licence non vérifiées.** Ils restent masqués dans le bandeau compact v13.
  - Panoramas de zones (ex. `wiki/assets/durotar-panorama-*.webp/.avif`) : le HTML publié porte la légende « Illustration d’ambiance — ne constitue pas une source ». **Auteur et licence non établis dans le dépôt.**
  - Pictogrammes du chrome et de l’encart : tracés SVG ajoutés dans `wk-nav-v13.js` (pas des assets bitmap).
  - Nain / tauren `.wk-heroes` : toujours présents dans certains HTML, masqués par le chrome compact ; droits non relus ici (pas de nouvel audit global).
- **Échantillon de fiches** (Playwright, serveur local wiki, pas la prod) : liste/fiche objet, montures, liste/fiche PNJ (Hogger), quêtes, encyclopédie FR/EN, guides, métiers, simulateur de talents, atlas, zone Durotar FR/EN. Forum : lien `/community/` et page de bascule `/fr/forum/` testés en unitaire ; l’app Flask n’est pas servie par le `http.server` du wiki.

## P3 — Données (non traité)

P1 et P2 sont terminés, mais les six libellés anglais, les 5 factions et les 9 hubs manquants avaient déjà été cherchés à l’étape 13e/13f dans forever-db (et Classic_zones pour la faction). Aucune source supplémentaire n’a été ouverte ici (consigne : pas de recherche redondante, ne jamais inventer). Ces écarts restent donc en l’état :

- Traductions FR absentes de loc forever-db : Fishing Village, Plaguewood Tower, Southshore Ferry, Tidegear Coast, Not Used Deadmines, Temple of Ahn'Qiraj.
- Factions non affichées (zones Forever / absentes de Classic_zones) : Hyjal, Shen'dralas, Île de Zéphras, Rives Claires, Vallée d’Alterac.
- Hubs : 41/50 ; les 9 restants sans Key Town / taxi sourcé.
- Niveaux des 6 capitales : volontairement vides (quêtes 1–60 non représentatives).

## Tests (ce qui a vraiment été mesuré)

- Unitaires `tests/v491-design/test_refonte_etape14.py` (7) + `test_refonte_etape13.py` et les tests de jeton des étapes 04, 09–12, theme, positions : OK.
- Playwright `tests/v491-design/elite14_journeys.mjs` : **ALL_OK**. Largeurs 360, 390, 768, 1024, 1648, 3840 ; FR et EN sur l’échantillon ci-dessus ; `scrollWidth` = viewport ; sommaire split + panorama visible à 1648/4K ; pas de split à 1024 ; flyout Monde sans Outreterre ; pas de débordement. Pas de test sur téléphone ou téléviseur physiques. Les journeys ont été relancés après le correctif de visibilité du panorama ; le chargement différé (P2, attribut `loading` seulement) n’a pas été resoumis à la grille complète.

## Écarts restants (honnêtes)

- Le titre « Durotar » est en Cinzel ; il peut encore paraître tout en capitales selon la fonte, alors que le HTML et la maquette sont en casse de titre.
- Les lieux n’ont pas les miniatures de la maquette (aucune source d’image par lieu dans les données).
- Type reste « Zone », pas « Zone extérieure ».
- Le texte d’introduction n’est pas celui de la maquette (texte publié conservé).
- P3 non enrichi (voir plus haut).
- Droits d’illustration toujours non tranchés.

Captures avant / après PC + mobile : `/workspace/elite-refonte/captures-etape14/`  
(ex. `avant-durotar-fr-pc-1648.png`, `apres-durotar-fr-pc-1648.png`, `avant-durotar-fr-mobile-360.png`, `apres-durotar-fr-mobile-390.png`, `apres-pnj-fiche-fr-pc-1648.png`, `apres-durotar-fr-pc-rail-flyout-1648.png`).

## Fichiers modifiés

- `wiki/wk-nav-v13.js`, `wiki/wk-nav-v13.css` — sommaire, bandeau, rail, encarts, lazy-load
- `wiki/wk-header.js` — import `?v=491e28`
- `wiki/**/*.html` (6303 pages déjà pourvues du header) + `community/templates/base.html` — jeton 491e28 seulement
- `wiki/fr/forum/index.html`, `wiki/en/forum/index.html` — bascule vers `/community/`
- `tests/v491-design/test_refonte_etape14.py`, `elite14_journeys.mjs` ; assertions de jeton des tests 04, 09–13, theme, positions, `tests/test_community.py`
- `docs/elite-refonte/RAPPORT-etape14.md`, `tableau-ecarts-etape14.md`, `SUIVI.md`

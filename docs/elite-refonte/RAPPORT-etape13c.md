# RAPPORT — Wowkipedia étape 13c (Corrige les vestiges)

Date : 1er décembre 2026, Europe/Paris (UTC+1).
Branche : `feature/elite-13-nav`. **Aucun déploiement, merge, release ou envoi serveur.**

## Mission
Corriger les défauts visibles restants après les captures 13b : vestige doré mobile près de « Sommaire », barre arrondie vide au-dessus de la bannière PC, carte plus proche du cadre « poster », alignement du bandeau/nav PC. Mêmes vérifications sur l’accueil et une fiche PNJ/objet.

## Résultat
Corrections dans les composants partagés `wiki/wk-nav-v13.js` et `wiki/wk-nav-v13.css` (jeton `wk-header.js?v=491e24`).
- Le flyout `#wk-v13-flyout` fermé avait `display: block !important` qui l’emportait sur `[hidden]` : c’était le vestige doré (PC sous le fil d’Ariane, mobile à côté de Sommaire). Il est désormais réellement masqué.
- Carte de zone : cadre doré arrondi type poster, carte Leaflet agrandie (26 rem / 36 rem en 4K), légende/filtres dans un repli « Afficher » fermé par défaut.
- Menu de catégories PC centré sur toute la largeur (milieu mesuré à 824 px sur 1648). Logo et recherche inchangés en position.
- Accueil, Hogger et objets : plus de vestige flyout, même bandeau centré. Pas de Faction/Niveau/Capitale inventés, pas d’Outreterre.

## Tests
- Unitaires `test_refonte_etape13` + `etape12` + `positions_atlas` : 25 OK.
- Playwright `tests/v491-design/elite13c_journeys.mjs` : FR/EN, PC 1648×928, mobile 390×844 (`scrollWidth === 390`), 4K 3840×2160, accueil, Durotar, Hogger, objets, encyclopédie, recherche Gamon → Atlas. ALL_OK. Pas d’appareil physique ni de téléviseur.

## Sauvegarde
Commit et push sur `feature/elite-13-nav` uniquement. `main` non déplacée (`3efde03f`).

## Blocages
Aucun bloquant. Écarts restants honnêtes : sous-zones et champs Faction/Niveau/Capitale absents de la donnée ; la carte reste Leaflet (marqueurs existants), pas l’illustration de la maquette ; fil d’Ariane « Le jeu › Zones » ; pas de pastilles/miniatures inventées pour les lieux.

## Prochaine mission
Validation visuelle de Mathieu. Le déploiement exige un « Oui » explicite et distinct après cette validation.

## Meilleures captures
- PC Durotar : `/workspace/elite-refonte/captures-etape13c/durotar-fr-pc-1648x928.png`
- Mobile Durotar : `/workspace/elite-refonte/captures-etape13c/durotar-fr-mobile-390x844.png`
- Mobile accueil : `/workspace/elite-refonte/captures-etape13c/accueil-fr-mobile-390x844.png`

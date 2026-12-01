# RAPPORT — Wowkipedia étape 13b (Corrige)

Date : 1er décembre 2026, Europe/Paris (UTC+1).
Branche : `feature/elite-13-nav`. **Aucun déploiement, merge, release ou envoi serveur.**

## Mission
Corriger le chrome et la fiche Durotar : bandeau mobile sans débordement, carte plus grande, encart droit réel visible dès l’écran PC, densité hors du bandeau, contenu exclusivement Forever.

## Résultat
Corrections dans `wiki/wk-nav-v13.js` et `wiki/wk-nav-v13.css` uniquement (plus jeton `wk-header.js?v=491e23`).
- Mobile : barre une ligne (logo, recherche 44 px, FR/EN, hamburger), `scrollWidth = 390` à 390×844.
- Densité déplacée dans le pied (détails « Affichage »), fonction et `localStorage` inchangés.
- Fiche : carte élargie dans la colonne principale, Lieux = Orgrimmar, encart droit (Continent, Type, Localisation + image) sans Faction/Niveau/Capitale, Sommaire compacté.

## Tests
- Unitaires `test_refonte_etape13` + `etape12` + `positions_atlas` : 24 OK.
- Playwright `tests/v491-design/elite13b_journeys.mjs` : FR/EN, PC 1648×928, mobile 390×844 (mesure d’absence de scroll horizontal), 4K 3840×2160, accueil, Durotar, Hogger, objets, encyclopédie, recherche Gamon → Atlas. ALL_OK. Pas d’appareil physique ni de téléviseur.

## Sauvegarde
Commit et push sur `feature/elite-13-nav` uniquement (SHA dans le message final). main non déplacée (`3efde03f`).

## Blocages
Aucun bloquant. Écarts restants : sous-zones absentes de la donnée, pas de champs Faction/Niveau/Capitale, carte moins « poster » que la maquette, vestige doré mineur en mobile.

## Prochaine mission
Validation visuelle de Mathieu, puis un « Oui » explicite et distinct avant tout déploiement.

## Meilleures captures
- PC Durotar : `/workspace/elite-refonte/captures-etape13b/durotar-fr-pc-1648x928.png`
- Mobile Durotar : `/workspace/elite-refonte/captures-etape13b/durotar-fr-mobile-390x844.png`
- Mobile accueil : `/workspace/elite-refonte/captures-etape13b/accueil-fr-mobile-390x844.png`

# Étape 22 — feuille unique + DA des maquettes (branche, non déployée)

Branche `feature/elite-22-css-unique` (2da38f6796), jeton 491e37, hors ligne.

## Feuille unique
- `wiki/wk-site.css` remplace 23 feuilles (générateur `outils/etape22/build_site_css.py`) ; anciennes conservées.
- 6 306 pages + `base.html` ne chargent que `wk-site.css?v=491e37` ; les chargeurs JS de CSS s'effacent ; portées par `:where()`.
- Poids : 7 à 10 feuilles (297 Ko) → 1 feuille (448 Ko, en cache pour tout le site).

## Bugs corrigés
Menus du forum, loupe, contraste, colonne vide des fiches de zone, tableaux étroits, icône de rareté, rail décalé.

## DA des maquettes — « identique » (t564u/t565u)
- Visuels : découpes des maquettes uniquement (`wiki/assets/da-maquettes/`, `PROVENANCE.md`, droits non vérifiés). Anciens héros, panorama et écussons retirés de l'en-tête. Police Marcellus (OFL) servie localement.
- **Lot 1 (fait)** : barre du haut et bandeau titre de la maquette 00 sur toutes les pages. Cloche = vraies actualités datées ; compte = vrai `/account/` ; étoile favoris (localStorage).
- **Lot 2 (fait)** : accueil 00 : vraie carte d'Elwynn, fiche Lardeur (PNJ 448, butin officiel : Grande griffe de gnoll 100 %, Étoffe de lin 23,3 %), statistiques, actualités et guides réels.
- **Écarts restants** : « Navigation » et numéros d'annotation non repris ; sélecteur FR/EN conservé ; Faction et Ressources de Lardeur « Non documenté » ; page « Mes favoris » à créer (lot 5) ; personnalisation des modules de l'accueil masquée.
- **Lot 3 (fait)** : 01 encyclopédie, 02 atlas, 03 recherche, 11 fiches (6 266 pages ; contenu existant conservé dessous).
- **Lot 4 (fait)** : 05 bestiaire, 06 tables de loot, 12 guides, 13 actualités, 16 article, 14 forum. Types de créatures absents des données : remplacés par rang et rôle.
- **Lot 5 (fait)** : 10 hub Outils (8 outils réels), 07 Butin mondial (3 084 entrées worldLoot réelles, filtres zone/type), 08 Professions (12 métiers du client), 09 Routes de farm (positions réelles, sinon « Non documenté »), « Mes favoris » (localStorage, catégories), 15 habillage de `/account/` (logique d'authentification, CSRF et routes inchangées). Liés depuis le menu Outils et les outils rapides de l'accueil.
- **Mobile 360 px** : 17 pages contrôlées, aucune erreur JS, aucun défilement horizontal (planche `captures-etape22/maquette-rendu/planche-mobile-360.png`).

## Tests
- `test_refonte_etape22`, `test_da_identique` (dont lot 4) : OK.
- `test_loot_rates` : OK.
- Étapes 15–21 : seuls échouent les jetons figés. Contraste de l'étape 18 OK.
- `test_community` : mêmes échecs qu'avant le lot 4 (jetons et gabarits figés).
- Suite complète `tests/v491-design/` (lot 5) : 271 tests, 71 échecs, **identiques à la base b9f8362b2d** (aucune régression). 42 = jetons épinglés ; 29 = attentes d'anciennes étapes contredites par la DA (images dans les listes, ancien portail, panorama, comptes de pages figés, « Non documenté », contraste du champ du bandeau).

## Non testé
Safari/iOS, Firefox, nginx réel, forum connecté.

## Retour arrière
Ne pas fusionner la branche, ou `git revert` des commits. Les anciennes feuilles sont intactes.

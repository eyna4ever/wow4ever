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
- **Écarts restants** : « Navigation » et numéros d'annotation non repris ; sélecteur FR/EN conservé ; Faction et Ressources de Lardeur « Non documenté » ; personnalisation de l'accueil masquée.
- **Lot 3 (fait)** : 01 encyclopédie, 02 atlas, 03 recherche, 11 fiches (6 266 pages ; contenu existant conservé dessous).
- **Lot 4 (fait)** : 05 bestiaire, 06 tables de loot, 12 guides, 13 actualités, 16 article, 14 forum. Types de créatures absents des données : remplacés par rang et rôle.
- **Lot 5 (fait)** : 10 hub Outils (8 outils réels), 07 Butin mondial (3 084 entrées worldLoot réelles, filtres zone/type), 08 Professions (12 métiers du client), 09 Routes de farm (positions réelles, sinon « Non documenté »), « Mes favoris » (localStorage, catégories), 15 habillage de `/account/` (logique d'authentification, CSRF et routes inchangées). Liés depuis le menu Outils et les outils rapides de l'accueil.
- **Mobile 360 px** : 17 pages contrôlées, aucune erreur JS, aucun défilement horizontal (planche `captures-etape22/maquette-rendu/planche-mobile-360.png`).

## Tests (finalisation)
- Suite complète `tests/v491-design/` : 271 tests. 1re passe : 3 échecs de tests (« Afficher » dans le `<summary>` de la légende ; mm06 redirections forum ; étape 12 forum). Corrigés dans les tests.
- 2e passe : 0 échec, 1 erreur = délai `page.goto` 30 s sur `/fr/metiers/` (étape 19) ; relancé 3 fois seul : OK → instabilité passagère.
- Contraste du champ de recherche du bandeau (couleurs calculées) : texte 14,7–17,3, placeholder 8,2–9,7, bouton 6,35–14,3 → AA. Tests de contraste étapes 17/18 : OK.
- Navigation 900–1220 px et Atlas 360 px corrigés (8afadc4540, db64d46780).

## Non testé
Safari/iOS, Firefox, nginx réel, forum connecté.

## Retour arrière
Ne pas fusionner la branche, ou `git revert` des commits. Les anciennes feuilles sont intactes.

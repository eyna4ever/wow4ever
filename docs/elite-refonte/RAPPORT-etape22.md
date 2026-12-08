# Étape 22 — feuille unique + DA des maquettes (branche, non déployée)

Branche `feature/elite-22-css-unique` (2da38f6796), jeton 491e37, hors ligne.

## Feuille unique
- `wiki/wk-site.css` remplace 23 feuilles (générateur `outils/etape22/build_site_css.py`) ; anciennes conservées.
- 6 306 pages + `base.html` ne chargent que `wk-site.css?v=491e37` ; les chargeurs JS de CSS s'effacent ; portées par `:where()`.
- Styles calculés avant/après (27 pages × 2 formats) : identiques hors corrections voulues.
- Retirés : 582 sélecteurs morts, 227 déclarations écrasées.
- Poids : 7 à 10 feuilles, 297 Ko (55 Ko gzip) → 1 feuille, 388 Ko (60 Ko gzip), en cache pour tout le site.
- `!important` : 648 → 675. 401 `@media` en `max-width` sont hérités. Seules les sections 24–25 sont écrites mobile d'abord.

## Bugs corrigés
Menus du forum PC qui se chevauchaient, loupe débordante, contraste 1,6:1 du bouton forum, colonne vide des fiches de zone, tableaux trop étroits, icône de rareté pleine, rail décalé de 61 px.

Contrôle (36 chargements, CSP de prod) : 1 feuille, aucun débordement à 360 px, aucun texte vertical, aucune erreur.

## DA des maquettes — « identique » (t564u/t565u)
- Visuels : découpes des maquettes uniquement (`wiki/assets/da-maquettes/`, `PROVENANCE.md`, droits non vérifiés). Anciens héros, panorama et écussons retirés de l'en-tête. Police Marcellus (OFL) servie localement.
- **Lot 1 (fait)** : barre du haut de la maquette 00 (logo, onglets Accueil/Encyclopédie/Atlas/Outils/Guides/Forum, recherche, cloche, compte) ; bandeau titre (panorama, blasons, titre, ornement, grande recherche) sur 6 305 pages. Cloche = vraies actualités et guides datés, « Nouveau » en localStorage. Compte = vrai `/account/` + « Mes favoris ». Étoile favoris (localStorage) sur les fiches.
- **Lot 2 (fait)** : accueil identique à 00. Vraie carte d'Elwynn du client, vrais repères filtrables et zoom ; fiche Lardeur (PNJ 448 : niveau 11, butin officiel visible — Grande griffe de gnoll 100 %, Étoffe de lin 23,3 %, Eau de source 3,5 % —, coordonnées 25,0 · 92,9) ; statistiques 1 032 / 1 899 / 23 / 54 ; 3 dernières actualités ; 3 guides. Anciens modules masqués.
- **Écarts restants** : « Navigation » et numéros d'annotation non repris ; sélecteur FR/EN conservé ; Faction et Ressources de Lardeur « Non documenté » ; page « Mes favoris » à créer (lot 5) ; personnalisation des modules de l'accueil masquée.
- **Lot 3 (fait)** : 01 encyclopédie (colonne + 6 cartes, comptes réels), 02 atlas (vraie carte, légende compacte, fiche rapide à droite), 03 recherche (filtres type/zone réels, résultats, aperçu du résultat), 11 fiches (6 266 pages : retour, carte nom, tuiles, bandeau « Vue d'ensemble », panneaux à ruban ; anciennes illustrations masquées). Contenu existant conservé dessous.
- **À faire (lots 4–5)** : bestiaire, butin, guides, actualités, article, forum, hubs Outils/World Loot/Professions, routes de farm, habillage `/account/`, bandeau du forum.

## Tests
- `test_refonte_etape22` : OK. `test_da_identique` : OK (bandeau partout, accueil 00, données réelles, visuels des maquettes seulement).
- `test_loot_rates` : OK.
- Étapes 15–21 : seuls échouent les jetons figés. Contraste de l'étape 18 OK.
- `test_community` : les 3 695 échecs existaient déjà. +1 : `PROVENANCE.md`, volontairement non servi.

## Non testé
Safari/iOS, Firefox, nginx réel, forum connecté.

## Retour arrière
Ne pas fusionner la branche, ou `git revert` des commits. Les anciennes feuilles sont intactes.

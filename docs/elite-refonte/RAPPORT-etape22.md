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
1. Forum PC : les menus de l'en-tête se chevauchaient. Ils passent sur une seconde ligne.
2. Bouton loupe PC : le texte « R… » débordait du cercle.
3. Bouton « Ouvrir une discussion » : le texte bleu sur fond or avait un contraste de 1,6:1. Il passe en encre.
4. Fiches de zone PC : la colonne gauche restait vide et une bande de 14rem était vide.
5. Tableaux (butin, forum) plus étroits que leur cadre.
6. Icône de rareté affichée comme un carré plein (ressemblait à une image cassée).
7. Rail latéral décalé de 61 px au chargement.

Contrôle (36 chargements, CSP de prod) : 1 feuille, aucun débordement à 360 px, aucun texte vertical, aucune erreur.

## DA des maquettes — « identique » (t564u/t565u)
- Visuels : découpes des maquettes uniquement (`wiki/assets/da-maquettes/`, `PROVENANCE.md`, droits non vérifiés). Anciens héros, panorama et écussons retirés de l'en-tête. Police Marcellus (OFL) servie localement.
- **Lot 1 (fait)** : barre du haut de la maquette 00 (logo, onglets Accueil/Encyclopédie/Atlas/Outils/Guides/Forum, recherche, cloche, compte) ; bandeau titre (panorama, blasons, titre, ornement, grande recherche) sur 6 305 pages. Cloche = vraies actualités et guides datés, « Nouveau » en localStorage. Compte = vrai `/account/` + « Mes favoris ». Étoile favoris (localStorage) sur les fiches.
- **Lot 2 (fait)** : accueil identique à 00. Vraie carte d'Elwynn du client, vrais repères filtrables et zoom ; fiche Hogger (niveau, butin réel, coordonnées) ; statistiques 1 032 / 1 899 / 23 / 54 ; 3 dernières actualités ; 3 guides. Anciens modules masqués.
- **Écarts restants** : « Navigation » et numéros d'annotation non repris ; sélecteur FR/EN conservé ; Faction et Ressources de Hogger « Non documenté » ; page « Mes favoris » à créer (lot 3) ; personnalisation des modules de l'accueil masquée.
- **À faire (lots 3+)** : pages 01–16 (encyclopédie, atlas, recherche, fiche, bestiaire, loot, guides, actualités, article, forum), hubs Outils/World Loot/Professions, routes de farm, habillage `/account/`, bandeau du forum.

## Tests
- `test_refonte_etape22` : OK. `test_da_identique` : OK (bandeau partout, accueil 00, données réelles, visuels des maquettes seulement).
- `test_loot_rates` : OK.
- Étapes 15–21 : seuls échouent les jetons figés. Contraste de l'étape 18 OK.
- `test_community` : les 3 695 échecs existaient déjà. +1 : `PROVENANCE.md`, volontairement non servi.

## Non testé
Safari/iOS, Firefox, nginx réel, forum connecté.

## Retour arrière
Ne pas fusionner la branche, ou `git revert` des commits. Les anciennes feuilles sont intactes.

# Atlas mondial : relier les repères et les filtres

## Diagnostic

Le mode zone chargeait les paquets historiques `assets/atlas/zones/`. Les 50 paquets versionnés sont dépourvus de coordonnées utilisables. La recherche d’une entité chargeait séparément les coordonnées publiées `assets/atlas/positions-forever-491e16/` et pouvait donc afficher ses positions.

## Correctif

- La carte charge le fichier forever-db (GPL-3.0) de la zone sélectionnée, le même fichier que le mode centré sur une entité. Aucun import, calcul de nouvelles coordonnées ni changement du contenu source.
- Les badges sont calculés sur les **entrées distinctes** qui ont au moins une position valide dans la zone, pas sur les points ou groupes visibles. Les filtres sans entrée documentée sont masqués. Les préférences de filtre persistent entre zones.
- Les catégories reflètent la classification réellement disponible : PNJ et créatures, objets et points interactifs, et quêtes quand des coordonnées existent. Pas de reclassement présumé en métier, vendeur ou ressource.
- Un vrai fichier vide ne produit aucun repère (Île de Zéphras). Un échec réseau affiche un message distinct, pas un zéro documentaire.
- Le retour à la zone depuis une recherche retire le lien de centrage de l’URL. Les traductions et la fiche rapide existantes restent disponibles.

## Vérification

- Durotar : 497 entrées, dont 264 PNJ/créatures, 232 objets et un repère de quête.
- Elwynn : 583 entrées, dont 273 PNJ/créatures. Le lien vers Lardeur/Hogger conserve ses 7 coordonnées.
- 50 paquets vérifiés, 49 zones avec au moins une entrée, 122 339 positions conformes au fichier publié.
- Chromium FR mobile simulé et EN ordinateur : filtres, zone vide, retour depuis un repère, indisponibilité du fichier et changement rapide de zone vérifiés.
- Branche locale séparée sur la base de revue du lot A (`a9691fda`). Aucune publication, fusion ni mise en ligne.

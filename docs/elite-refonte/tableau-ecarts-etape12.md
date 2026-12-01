# Tableau d’écarts — étape 12 (captures finales vs maquettes 01–04)

Comparaison qualitative, à l’échelle équivalente (principalement 1648×928, plus 1440×900, 768×1024, 390×844 et un contrôle 4K). Aucune retouche des maquettes. Les compteurs, fils, personnages et événements visibles sur les maquettes ne sont pas des données du site : s’ils n’existent pas dans les sources publiées, ils ne sont pas reproduits.

Maquettes : `/workspace/kit-elite/maquettes/01-dashboard.png`, `02-site-global.png`, `03-forum-leveling.png`, `04-actualites.png`.

Captures de référence (refonte jusqu’à l’étape 11, encore valables pour le chrome visuel) et captures d’étape 12 (parcours, dont recherche → Atlas 491e16) :

- Étape 11 (après optimisation) : `/workspace/elite-refonte/captures-etape11/apres/`
- Thème global : `/workspace/elite-refonte/captures-theme-global/apres/`
- Forum : `/workspace/elite-refonte/captures-etape08/`
- Outils : `/workspace/elite-refonte/captures-etape09/`
- Armurerie : `/workspace/elite-refonte/captures-etape10/`
- Étape 12 : `/workspace/elite-refonte/captures-etape12/`

Jugements : **fidèle** (structure, palette Forever, typographie, composants réellement existants) ; **écart justifié** (choix volontaire ou limite déjà validée : pas d’invention, droits, forum sans écussons) ; **non reproduit car donnée inexistante**.

## Accueil / tableau de bord (maquettes 01 et tuile Accueil de 02)

| Élément | Jugement | Commentaire |
|---|---|---|
| Fond sombre, filets or, typographie, logo « Wowkipedia » | Fidèle | Aligné sur le système élite déjà validé (étapes 04–11). |
| Panorama Alliance/Horde + écussons + logo-w | Fidèle, *sous réserve de droits* | Art injecté par `enhanceEliteHeader` (sauf `body.community`). Droits à vérifier ; option de désactivation proposée, non tranchée. |
| Navigation principale (Accueil, Actualités, Encyclopédie, Guides, Outils) + FR/EN + recherche | Fidèle / écart justifié | Les pastilles et l’ordre ne copient pas pixel à pixel la maquette (pas d’entrée « Carte » / « Forum » séparées dans la barre d’accueil : la carte est sous Outils, le forum est `/community/`). |
| Champ de recherche du tableau de bord + 4 densités | Fidèle | Interrupteur Ultra-compact / Compact / Confort / TV mesuré à 44 px de cible. |
| Cartes Encyclopédie, Dernières actualités, Mon espace, guides récemment publiés | Fidèle | Les actualités et guides affichés sont des contenus publiés, pas les textes de la maquette. Les tuiles d’encyclopédie utilisent des totaux de catalogues / fiches publiées, pas les effectifs fictifs. |
| Compteurs d’encyclopédie (142 856 objets, 38 421 PNJ, etc.) | Non reproduit car donnée inexistante | Aucun inventaire de cette ampleur n’est sourcé. Les chiffres de maquette ne sont pas copiés. |
| « Mon espace » profil Eyna4ever / Alliance, favoris, contributions | Non reproduit car donnée inexistante | Visiteur anonyme : invitation Discord honnête, aucun profil inventé. |
| « Événements en cours », calendrier, bonus XP | Non reproduit car donnée inexistante | Pas de calendrier d’événements publié à afficher. |
| « État de WoW Forever » (serveurs, statut d’API) | Non reproduit car donnée inexistante | Aucun endpoint de statut inventé. |
| « Derniers enrichissements de l’encyclopédie » (élixir, quête, Durotar, Kargal) | Non reproduit car donnée inexistante | Pas de fil de modifications de ce type dans les données publiées. |
| Compteurs communauté (8 430 sujets, 124 discussions, 317 guides) | Non reproduit car donnée inexistante | Pas de compteurs de maquette. Le forum affiche les sujets réellement présents. |
| Outils maquette : calculateur (stats/stuff), constructeur de guide | Non reproduit car donnée inexistante | Seuls les outils déjà existants sont thématisés (leveling, talents, métiers, cartes, atlas). |
| Barre « Accès rapides » (Favoris, Historique, Personnages/Armurerie active, Optimisation, etc.) | Non reproduit / écart justifié | Favoris et historique de maquette n’existent pas. L’Armurerie est pré-intégrée, drapeau éteint, bouton d’accueil « Armurerie (non disponible) » sans lien. |

Capture typique : `captures-etape11/apres/accueil-fr-1648x928.png` et `captures-etape12/accueil-desktop-1648x928.png`.

## Actualités (maquette 04)

| Élément | Jugement | Commentaire |
|---|---|---|
| Liste d’articles, dates, titre, extrait, thème élite | Fidèle | Articles réellement publiés (ex. captures étape 11). |
| En-tête compact de la maquette 04 (recherche Ctrl+K, nav « Base de données / À propos ») | Écart justifié | L’en-tête du site est unique (chrome élite des autres pages), pas un second chrome inventé pour les actualités. |
| Filtre latéral Mises à jour / Correctifs / Nouveautés / Événements / Maintenance + pagination « 1 sur 5 » | Non reproduit car donnée inexistante / écart justifié | Pas de taxonomie ni de volume d’articles correspondant à cette maquette. Aucune rubrique fictive ajoutée. |
| Dix dépêches datées de 2025 et libellés « Notes officielles / Forum officiel » | Non reproduit car donnée inexistante | Les textes de la maquette ne sont pas recopiés. |

Captures : `captures-etape11/apres/actualites-fr-1648x928.png`, `captures-theme-global/apres/actualites-fr-1648x928.png`, `captures-etape12/actualites-fr-desktop-1648x928.png`.

## Encyclopédie / recherche (tuile Encyclopédie de 02)

| Élément | Jugement | Commentaire |
|---|---|---|
| Liste compacte, types, recherche, thème, raretés | Fidèle | CSS de rareté et tables partagées (design 491e21). |
| Effectif « Objets (142 856) » et liste d’exemples de maquette | Non reproduit car donnée inexistante | Les effectifs et lignes décoratives de la maquette ne sont pas copiés. La recherche interroge l’index et le catalogue publiés. |

Captures : `captures-etape11/apres/encyclopedie-fr-1648x928.png`, `captures-etape06/apres-encyclopedie-1648x928.png`, `captures-etape12/encyclopedie-fr-desktop-1648x928.png` et recherches Hogger.

## Fiches (tuiles Objet, Quête, Zone de 02) + fiche créature

| Élément | Jugement | Commentaire |
|---|---|---|
| Fiche en thème Forever, sections structurées, carte de zone quand elle existe | Fidèle | Étape 07 + thème global. Ex. créature Hogger, fiches zone. |
| Chrome compact « Suivre / Partager », statistiques d’objet ou de quête de la maquette | Écart justifié / non reproduit | Seules les propriétés présentes dans les sources publiées sont affichées. Pas d’onglets ou de bonus (+20 XP, etc.) inventés. |
| « Lame de la Confrérie », « Défendre la Baie » tels que dessinés | Non reproduit à l’identique | Ce sont des compositions de maquette ; une fiche n’est affichée que si l’entrée existe, avec ses vraies données. |

Captures : `captures-etape11/apres/fiche-creature-fr-1648x928.png`, `fiche-zone-fr-1648x928.png`, `captures-theme-global/apres/creatures-fiche-fr-1648x928.png`, `captures-etape12/fiche-desktop-1648x928.png`.

## Forum (moitié haute de 03)

| Élément | Jugement | Commentaire |
|---|---|---|
| Liste de sujets, catégories, auteur, dernier message, thème or/sombre, densités | Fidèle | Forum existant, thématisé à l’étape 08. Lecture testée. Interface en français uniquement (écart historique assumé). |
| Panorama / écussons d’en-tête sur le forum | Écart justifié | `enhanceEliteHeader` est déjà ignoré sur `body.community` (droits d’écussons à vérifier). |
| Compteurs de vues, avatars (Thrall, Maevna…), fils et catégories chiffrées de la maquette | Non reproduit car donnée inexistante | La maquette 03 est un collage ; aucun fil, nombre de vues ou « discussions populaires » fictifs n’est recopié. |
| Raccourcis « Créer un guide », « Carte de la communauté » | Non reproduit car donnée inexistante | Fonctions absentes du forum existant. |

Captures : `captures-etape08/forum-1648x928.png`, `forum-sujet-1648x928.png`, `captures-etape12/forum-desktop-1648x928.png`.

## Guides / outils (moitié basse de 03 et tuiles Leveling, Talents, Métiers, Donjons de 02)

| Élément | Jugement | Commentaire |
|---|---|---|
| Outils déjà existants (leveling, talents, métiers, cartes, atlas) en thème Forever, 4 densités | Fidèle | Étapes 09 et thème global. |
| Assistant « Générer le guide » (faction, race, classe, spé, métiers) + durée 40–60 h + totaux (12 zones, 48 quêtes…) | Non reproduit car donnée inexistante | Le constructeur de leveling existant n’invente pas un parcours ni des durées. La moitié basse de la maquette 03 n’est pas une spécification de nouvelles fonctions. |
| Grille donjons/raids avec taux de butin (Scholomance 55 %, etc.) | Non reproduit car donnée inexistante | Pas de taux inventés. Les tables de butin déjà publiées restent sans taux lorsqu’aucun taux n’est sourcé. |
| Page « Optimisation » / « Guides par classe » au sens de la maquette | Non reproduit car donnée inexistante | Non ajouté. |

Captures : `captures-etape09/leveling-1648x928.png`, `talents-1648x928.png`, `metiers-1648x928.png`, `captures-etape11/apres/leveling-fr-1648x928.png`, `captures-etape12/leveling-fr-desktop-1648x928.png`.

## Armurerie (bouton « Personnages » de 01 ; pas de maquette écran dédiée)

| Élément | Jugement | Commentaire |
|---|---|---|
| Pré-intégration, drapeau éteint, états vides honnêtes, `noindex` | Écart justifié | Étape 10 : aucun personnage fictif, aucun endpoint inventé, pas de mot de passe Battle.net. |
| Fiche personnage équipée, 17 emplacements remplis, statut d’API | Non reproduit car donnée inexistante | Volontairement hors ligne tant que le drapeau est off et qu’aucun fournisseur n’est injecté. |

Captures : `captures-etape10/armurerie-fr-1648x928.png`, `captures-etape11/apres/armurerie-fr-1648x928.png`, `captures-etape12/armurerie-fr-desktop-1648x928.png`.

## Atlas / carte (tuile Zone de 02) et parcours recherche → Atlas

| Élément | Jugement | Commentaire |
|---|---|---|
| Carte interactive, filtres, thème | Fidèle | Outil existant. |
| Repères forever-db (GPL-3.0), bandeau de provenance, coordonnées précises, aucun pion inventé | Fidèle (données) | Greffe 491e16 dans l’étape 12 : Gamon `npc:6466` (3 points Orgrimmar), Gruff Swiftbite `npc:100`, object:36 à 40.5, 47.8. Compatible avec la prod actuelle (token données 491e16). |
| Fiche zone « Durotar » décorative de la maquette (listes de ressources, PNJ 212) | Non reproduit car donnée inexistante | Les effectifs et listes de la tuile ne sont pas copiés. |

Captures étape 12 : `captures-etape12/atlas-Gamon-desktop-1648x928.png` (et variantes mobile / EN).

## Synthèse

Le chrome visuel Forever (palette, typographie, en-tête, densités, fiches, actualités réelles, outils existants, forum existant) est fidèle à l’esprit des maquettes 01–04. Les écarts viennent surtout de données ou de fonctions dessinées sur les maquettes mais absentes des sources publiées, et de choix déjà assumés (pas d’invention, Armurerie éteinte, forum sans écussons, droits d’art d’en-tête à trancher). Rien n’a été « complété » pour ressembler davantage à une maquette au prix d’une donnée inventée.

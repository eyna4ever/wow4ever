# Provenance des visuels `da-maquettes/`

- **Source :** maquettes desktop « Wowkipedia · Maquettes Warcraft » fournies par Mathieu le 08/12/2026 (archive t562, fichiers `00-accueil-reference.png`, `01-encyclopedie.png`, `11-fiche.png`).
- **Autorisation :** Mathieu (propriétaire du site) a autorisé explicitement, le 08/12/2026 (messages t562u/t563u), la réutilisation de ces visuels (emblèmes, blasons, logo, illustrations, cadres, panorama), après avoir été prévenu du risque lié aux marques.
- **Droits non vérifiés :** les maquettes ont été produites par un outil de génération à partir d’une image de référence ; le `LIRE-MOI.md` des maquettes précise que les emblèmes, visuels et marques reproduits exigent une vérification des droits. Cette vérification n’a **pas** été faite.
- **Méthode :** découpe simple au pixel près avec Pillow (`outils/etape22/decoupe_maquettes.py`), sans retouche ni génération d’image ; WebP (qualité 82) + PNG de secours.
- **Remplacement :** chaque fichier est référencé uniquement par `wiki/wk-site.css` (sections 25.x) et par le bloc d’accueil `<!-- e22-da -->` (`outils/etape22/accueil_tableau_de_bord.py`). Remplacer un fichier par un visuel libre du même nom et des mêmes proportions suffit ; supprimer le dossier et la section 25 rend l’ancien en-tête.

| Fichier | Maquette | Zone (x0,y0,x1,y1) |
|---|---|---|
| panorama-alliance / panorama-horde | 11-fiche | en-tête gauche / droite |
| blason-alliance / blason-horde | 11-fiche | bannières (non utilisés pour l’instant) |
| logo-w | 11-fiche | emblème « W » |
| bandeau-bas | 11-fiche | bandeau de pied |
| ico-* (8) | 00-accueil-reference | icônes des outils rapides |
| carte-* (6) | 01-encyclopedie | illustrations des rubriques (découpées, pas encore utilisées) |

## Ajouts lots « identique » (t564u/t565u, 08/12/2026)

Mêmes source, autorisation et réserve (droits non vérifiés). Découpes Pillow uniquement (`outils/etape22/decoupe_maquettes.py`).

| Fichier | Maquette | Usage |
|---|---|---|
| logo-w2 | 01 | logo W de la barre du haut |
| ornement-w | 01 | ornement sous le sous-titre du bandeau |
| bandeau-gauche, bandeau-droite | 01 | panorama du bandeau titre (barre de recherche cuite rendue transparente, fondu vers le centre) |
| ico-outils, ico-atlas-titre, ico-info, ico-actus, ico-guides-titre | 00 | icônes de titres des blocs de l'accueil |
| stat-pnj, stat-objets, stat-quetes, stat-zones | 00 | icônes du bandeau statistiques |
| actu-1 à actu-3 | 00 | vignettes décoratives des 3 dernières actualités (illustrations d'ambiance, sans lien avec le contenu) |
| guide-1 à guide-3 | 00 | icônes des guides recommandés |
| side-livre, side-zones, side-creatures, side-pnj, side-objets, side-quetes, side-metiers | 01 | icônes de la colonne Encyclopédie |
| ci-zones, ci-creatures, ci-pnj, ci-objets, ci-quetes, ci-metiers | 01 | icônes des cartes de rubriques |
| vide-carte | 02 | état vide « Fiche rapide » de l'atlas |
| vide-livre, vide-parchemin, paysage-zone, t-quetes … t-professions (8) | 03 | états vides, paysage du filtre Zone, tuiles de type |
| paysage-hyjal, vue-ensemble, ico-casque, ico-parchemin, ico-livre-ouvert | 11 | visuels de fiche (zones : paysage ; bandeau « Vue d'ensemble ») |
| silhouette, vide-bestiaire, b-betes … b-autres (8) | 05 | cases vides du catalogue, état vide « Détail », tuiles rang/rôle du bestiaire |
| vide-coffre, l-objet, l-source, l-taux | 06 | coffre « aucun butin », icônes d'en-tête des tables de loot |
| g-banniere, g-progression, g-exploration, g-professions, g-carte | 12 | bannière et paysages des filtres des guides, carte du guide à la une |
| a-une, a-articles, a-guides, a-maj, a-retour, a-cote | 13 | vignettes décoratives du fil éditorial (sans lien avec le contenu) |
| art-hero, art-vue, art-sources | 16 | héros d'article, vignettes des sections |
| f-banniere, f-bulles | 14 | bannière du cadre « Forums », état vide |
| o-banniere, o-atlas … o-farm (8), oi-* (8) | 10 | bannière et cartes du hub Outils, icônes des libellés |
| w-banniere, w-prov, w-gemme | 07 | bannière, icône Provenance, état vide du Butin mondial |
| p-atelier, p-forge … p-menuiserie (8) | 08 | héros « Choisissez une profession », icônes de la liste des professions |
| r-itineraire, r-carte, r-minerai … r-potion (8) | 09 | état vide Itinéraire, carte d'attente, tuiles Ressource |
| c-gauche, c-droite, c-discord, c-discord-mini | 15 | décor latéral, logo et icône du bouton de connexion Discord |

Police : `wiki/assets/marcellus-latin.woff2` (Marcellus, SIL Open Font License 1.1, texte de licence dans `outils/etape22/polices/OFL-Marcellus.txt`), servie localement (CSP font-src 'self').

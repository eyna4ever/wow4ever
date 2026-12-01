# Étape 13f — Tableaux lisibles, fil d’Ariane, lieux à 1024

**Branche :** `feature/elite-13-nav` (jeton `491e27`)  
**Date :** 1er décembre 2026, Europe/Paris  
**Pas de déploiement, pas de merge `main`, pas de release, pas d’envoi serveur, pas de Raveforge.**  
`main` reste à `3efde03f`. La mise en ligne exige un « Oui » explicite de Mathieu après validation visuelle.

Corrections uniquement dans les composants partagés (`wk-nav-v13.js` / `wk-nav-v13.css`). Aucune modification fiche par fiche, aucune donnée inventée.

## Gabarits parcourus et corrigés

Composant unique : le JS enveloppe les `<table>` du contenu (y compris celles sans `.wk-table-wrap`), pose les libellés d’en-tête en `data-wk-label`, puis :

- sous 700 px et ≥ 3 colonnes : empilement en cartes (titre = 1re colonne, TYPE / RÉSUMÉ / DATE lisibles, cibles ≥ 44 px) ;
- au-delà, ou tables à 2 colonnes : tableau avec en-têtes et colonnes courtes en `nowrap`, défilement interne + indice « Faites glisser… » s’il dépasse le cadre.

Onglets (`.v39-tabs`) : libellés entiers, défilement interne, cibles 44 px.

| Gabarit | Exemple | Mesure |
|---|---|---|
| Liste d’objets | `/fr/objets/`, `/en/items/` | Cartes 360–430 : Type + Date visibles ; PC : TYPE/DATE sur une ligne |
| Liste d’objets (catalogue) | `/fr/objets/montures/` | Table 2 col. lisible, pas de débordement de page, onglets entiers |
| Fiche objet | `/fr/objets/talisman-de-fleau-des-worgens/` | Pas de débordement |
| Liste PNJ / fiche PNJ | `/fr/creatures/`, Hogger | idem |
| Liste quêtes | `/fr/quetes/` | idem |
| Encyclopédie | `/fr/encyclopedie/`, `/en/encyclopedia/` | idem |
| Guides | `/fr/guides/` | idem |
| Métiers | `/fr/metiers/` | idem |
| Talents | `/fr/guides/simulateur-de-talents/` | idem |
| Atlas | `/fr/guides/atlas-mondial/` | idem |
| Zone | `/fr/zones/durotar/`, `/en/zones/durotar/` | Fil d’Ariane d’une pièce à 360 ; lieux visibles à 1024 |

`scrollWidth` égal à la largeur du viewport mesuré par Playwright FR/EN à 360, 390, 430, 768, 1024, 1648 et 4K (jeux de gabarits ci-dessus). Tests unitaires + `elite13f_journeys.mjs` : ALL_OK.

## Autres corrections

- **Fil d’Ariane à 360 px** : plus de coupure au milieu d’un mot (`overflow-wrap: anywhere` neutralisé). Chaque item reste entier ; à 360, Accueil › Monde › Kalimdor › Durotar tient sur une ligne (hauteur 44 px).
- **Lieux à 1024 px** : entre 768 et 1100 px, hero compact (140 px) et grille carte | lieux côte à côte. « Lieux principaux » est visible au-dessus du pli (mesuré : sommet à 401 px sur 768 px de haut).

## Noms de lieux restés en anglais

Aucune traduction inventée. Recherche dans forever-db (`loc.frFR.area`) et données du dépôt : pas de libellé français pour ces formes. Laissés tels quels.

Phrases anglaises (pas de correspondance exacte dans loc) :

- Fishing Village (Teldrassil)
- Plaguewood Tower (Maleterres de l’Est) — « Pestebois » existe pour *Plaguewood*, pas pour la tour
- Southshore Ferry (Contreforts de Hautebrande) — « Austrivage » existe pour *Southshore*, pas pour le bac
- Tidegear Coast (Dun Morogh) — toponyme Forever absent de loc.frFR
- Not Used Deadmines (Marche de l’Ouest) — libellé brut du client
- Temple of Ahn'Qiraj (Silithus)

Noms propres identiques FR/EN dans le client (ex. Thunder Bluff, Camp Taurajo, Camp Narache, Camp Mojache, Dolanaar, Kharanos, Orgrimmar) : pas de trad. dans loc.frFR, donc inchangés.

## Trois meilleures captures

- Avant / après tableau objets mobile : `/workspace/elite-refonte/captures-etape13f/avant-objet-liste-390.png` et `apres-objet-liste-fr-mobile-390x844.png`
- Liste d’objets (montures) mobile : `apres-objet-liste-montures-fr-mobile-390x844.png`
- Zone à 1024 : `apres-durotar-fr-1024x768.png`

## Écarts restants (honnêtes)

- Les noms anglais ci-dessus restent en anglais (pas de source de traduction dans forever-db).
- À 1024, la colonne Sommaire / fiche à droite peut rester peu remplie selon la hauteur d’écran ; les lieux sont toutefois visibles à côté de la carte.
- Le simulateur de talents et l’atlas sont des outils denses : le chrome ne déborde plus, mais leur UI interne peut encore demander un défilement vertical important.
- Pas d’illustrations générées ni de miniatures inventées pour les lieux.

Captures : `/workspace/elite-refonte/captures-etape13f/`.

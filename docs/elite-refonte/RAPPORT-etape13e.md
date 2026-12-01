# Étape 13e — Carte sans bande noire, lieux compacts, méta enrichie

**Branche :** `feature/elite-13-nav` (jeton `491e26`)  
**Date :** 1er décembre 2026, Europe/Paris  
**Pas de déploiement, pas de merge `main`, pas de release, pas d’envoi serveur, pas de Raveforge.**  
`main` reste à `3efde03f`. La mise en ligne exige un « Oui » explicite de Mathieu après validation visuelle.

## Corrections visuelles

1. **Mobile — bande noire sous la carte.** La carte de zone n’est pas Leaflet : c’est une mosaïque de tuiles (`.wk-map-frame.wk-a-std`, ratio 1002/668). Un `min-height` forcé (18 rem) rendait le cadre plus haut que les tuiles ; le fond sombre du panneau apparaissait sous la carte. Le cadre reprend le ratio natif (`height: auto`, `min-height: 0`) ; les tuiles remplissent le cadre (`inset: 0`). Mesuré (écart tuiles/cadre ≤ 1 px, aspect 1,5) à 360, 390, 430, 768, 1024, 1648 et 4K. `scrollWidth === 390` sur mobile. Mot-titre « WOWKIPEDIA » entier à 360 px.
2. **PC — vide sous la carte.** La liste « Lieux principaux » est limitée aux 6 lieux les plus pertinents (villes, villages, camps, donjons d’abord, Key Towns en tête) avec « Voir tous les lieux » dépliable, grille 2 colonnes. Bandeau `align-items: start`. Entre 900 et 1279 px, carte et lieux s’empilent (la colonne carte n’est plus réduite à un timbre).
3. **Contrôle général.** Accueil, fiche PNJ (Hogger), index Objets, Encyclopédie : pas de débordement horizontal, menu centré, pas de vestige flyout. La fiche Hogger n’a plus de bande noire sous la carte parchemin.

## Données (50 zones)

Sources : forever-db d’abord (AreaTable, quêtes, taxis), données déjà dans le dépôt, puis snapshot CC-BY-SA de [Classic zones](https://warcraft.wiki.gg/wiki/Classic_zones) (Warcraft Wiki), recoupé avec forever-db. Wowhead non utilisé. Aucune valeur devinée, aucune extension hors Forever (pas de Marshal's Stand / Firelands / Outreterre).

| Champ | Avant (13d) | Après (13e) |
|---|---|---|
| Type | 50/50 | 50/50 |
| Lieux principaux | 50/50 | 50/50 |
| Niveau (sauf 6 capitales, volontaire) | 44/50 | 44/50 |
| Faction | 17/50 | **45/50** |
| Capitale | 5/50 | **6/50** (Teldrassil → Darnassus) |
| Hub / localité principale | 0/50 | **41/50** |

« Contestée » n’est affiché que si Classic_zones dit explicitement *Contested* et qu’AreaTable n’a pas de masque Alliance/Horde (ex. Orneval). Les 5 zones encore sans faction sont des zones Forever ou absentes de cette table : Vallée d’Alterac, Mont Hyjal, Rives Claires, Shen’dralas, Île de Zéphras.

Script reproductible : `pipeline/scripts/build_zones_meta.py` → `wiki/data/zones-meta.json`. Instantané wikitext : `pipeline/data/classic-zones-warcraft-wiki-gg.wikitext`. Crédits CC-BY-SA ajoutés sur les pages noindex Sources et licences (FR/EN).

## Tests

- Unitaires `tests/v491-design/test_refonte_etape13.py` : OK (dont 13e : aucun champ sans source, min≤max, Contestée sourcée, pas de terme hors Forever).
- Playwright `elite13e_journeys.mjs` : ALL_OK — FR/EN, PC 1648×928, mobile 390×844 (`scrollWidth` 390 et aucune bande noire mesurée), largeurs 360–430 et 768–1024, 4K, recherche Gamon → Atlas.

## Trois meilleures captures

- `/workspace/elite-refonte/captures-etape13e/durotar-fr-pc-1648x928.png` — carte pleine, lieux 6 + « Voir tous », Orgrimmar / Horde / 1–14.
- `/workspace/elite-refonte/captures-etape13e/durotar-fr-mobile-390x844.png` — plus de bande noire sous la carte.
- `/workspace/elite-refonte/captures-etape13e/teldrassil-fr-pc-1648x928.png` — capitale Darnassus nouvellement sourcée, lieux compacts. (Orneval : Faction Contestée + hub Astranaar, `orneval-fr-pc-1648x928.png`.)

## Écarts restants (honnêtes)

- Faction toujours absente sur 5 zones Forever / non listées (pas inventée).
- Niveau toujours omis sur les 6 villes capitales (quêtes 1–60, non représentatif).
- Descriptions des lieux : phrases factuelles courtes seulement (« Localité principale de … », « Donjon de cette zone ») ; pas de lore développé, faute de source libre reformulable sans copie.
- À 1024×768, carte et lieux s’empilent : la carte est assez large, mais les lieux passent sous le pli ; une gouttière de la colonne latérale peut rester peu remplie.
- Fil d’Ariane un peu serré à 360 px (Durotar passe à la ligne).
- Index Objets : l’en-tête de colonne « TYPE » et la date peuvent se couper dans le tableau d’articles (contenu de page, pas le chrome partagé).
- Certaines localités restent en anglais quand forever-db n’a pas de traduction (`Fishing Village` à Teldrassil).
- Pas d’illustrations générées ni de miniatures inventées pour les lieux.

Captures : `/workspace/elite-refonte/captures-etape13e/`.

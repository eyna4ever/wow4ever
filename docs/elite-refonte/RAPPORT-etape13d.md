# RAPPORT — Wowkipedia étape 13d (données de fiche sourcées)

Date : 1er décembre 2026, Europe/Paris (UTC+1).
Branche : `feature/elite-13-nav`. **Aucun déploiement, merge, release ou envoi serveur.**

## Mission
Combler, avec des données réelles et propres à WoW Forever, les écarts des fiches de zone (faction, niveau, capitale, type, lieux principaux, fil d’Ariane Monde › continent › zone).

## Résultat
Fichier mutualisé `wiki/data/zones-meta.json` généré par `pipeline/scripts/build_zones_meta.py` (aucune saisie manuelle) à partir de forever-db (GPL-3.0, build 2026-11-30, empreinte `b26f7a00791a6224`) et de l’atlas / des fiches déjà publiées. Le composant partagé `wk-nav-v13.js` n’affiche un champ que s’il est présent et sourcé. Jeton `491e25`.

Fil d’Ariane : Accueil › Monde (Atlas mondial existant) › Kalimdor / Royaumes de l’Est / Régions Forever (ancres déjà publiées sur `/fr/zones/` et `/en/zones/`) › zone. Aucune page fictive. Pas de miniature inventée. Wowhead n’est pas utilisé.

## Valeurs affichées (extraits)

| Zone | Faction | Niveau | Capitale | Type | Source principale |
|---|---|---|---|---|---|
| Durotar | Horde | 1 – 14 | Orgrimmar | Zone | AreaTable ; quêtes qx[10] ; taxi « Orgrimmar, Durotar » |
| Forêt d'Elwynn | Alliance | 1 – 12 | Hurlevent | Zone | AreaTable ; quêtes ; taxi « Stormwind, Elwynn » |
| Mulgore | Horde | 1 – 14 | Thunder Bluff | Zone | AreaTable ; quêtes ; taxi « Thunder Bluff, Mulgore » |
| Dun Morogh | Alliance | 1 – 16 | Forgefer | Zone | AreaTable ; quêtes ; taxi « Ironforge, Dun Morogh » |
| Les Tarides | Horde | 10 – 34 | — | Zone | AreaTable ; quêtes (pas de taxi « capitale, Tarides ») |
| Shen’dralas | — | 38 – 45 | — | Zone | Quêtes only ; masque de faction 0 non affiché |

## Couverture (50 zones atlas)

- Type : 50/50
- Lieux principaux : 50/50 (sous-zones AreaTable, relais, donjons Forever ; lien seulement si fiche existante)
- Niveau conseillé : 44/50 (les 6 villes capitales sont omises : les quêtes de ville vont de 1 à 60)
- Faction : 17/50 (seulement masque 2 ou 4 ; les 33 zones au masque 0 restent sans libellé)
- Capitale/hub : 5/50 (Durotar, Elwynn, Mulgore, Dun Morogh, Tirisfal). Teldrassil n’a pas de nœud « Darnassus, Teldrassil ».

## Introuvable (honnête)
Descriptions narratives des lieux (aucune phrase sourcée sans copier un texte protégé). Capitale de Teldrassil et des zones intermédiaires. Faction des zones contestées. « Zone extérieure » (on affiche Zone / Ville). Miniatures de lieux.

## Tests
Unitaires étape 13/12/positions : 26 OK (aucun champ sans source, pas d’Outreterre, min≤max). Playwright `elite13d_journeys.mjs` FR/EN, PC 1648×928, mobile 390×844 (`scrollWidth === 390`), 4K, Durotar, Elwynn, Shen’dralas, accueil, Hogger, objets, Gamon → Atlas : ALL_OK.

## Sauvegarde
Commit et push sur `feature/elite-13-nav` uniquement. `main` inchangée (`3efde03f`).

## Blocages
Aucun bloquant.

## Prochaine mission
Validation visuelle de Mathieu. Le déploiement exige un « Oui » explicite et distinct.

## Meilleures captures
- PC Durotar : `/workspace/elite-refonte/captures-etape13d/durotar-fr-pc-1648x928.png`
- PC Elwynn : `/workspace/elite-refonte/captures-etape13d/elwynn-fr-pc-1648x928.png`
- Mobile Durotar : `/workspace/elite-refonte/captures-etape13d/durotar-fr-mobile-390x844.png`

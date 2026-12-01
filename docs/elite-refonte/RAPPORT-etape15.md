# RAPPORT — Étape 15 : Bestiaire & Loot (pilote Durotar)

Date : 1er décembre 2026 (Europe/Paris)  
Branche : `feature/elite-15-bestiaire-loot` (depuis `feature/elite-14-finalisation` @ `f898d32a5`)  
Jetons : chrome existant **491e28** inchangé ; module / données / carte Durotar **491e29**  
`main` : non touchée. Production : non déployée, pas de release, pas d’envoi serveur.

## Inventaire des sources (étape obligatoire, réalisée avant l’UI)

Sources ouvertes déjà utilisées par le projet, aucune nouvelle recherche globale, pas de Wowhead, pas d’API payante.

| Besoin | Ce que les sources contiennent pour Durotar | Écart |
|---|---|---|
| Monstres (union spz 1411 + positions Atlas + pins de carte) | **285** PNJ visibles (1 waypoint GM écarté) | — |
| Noms EN / FR | 285 EN, 271 FR (loc forever.json + positions) | 14 sans nom FR sourcé (affichés en EN, pas de traduction inventée) |
| Identifiant unique | id Forever / client | — |
| Niveau min/max | 278 / 285 (forever.json `npc`) | 7 « Non documenté » |
| Rang (Normal / Élite / Rare…) | 241 / 285 | 44 sans libellé de rang |
| Famille / type (`ctype`) | type **25**, famille **6** | Couverture partielle du référentiel (400 PNJ dans tout le jeu) → « Non documenté » |
| Coordonnées carte | 269 / 285 (pins, positions-forever-491e16, spawns forever-db convertis via ui_map 1411) | 16 dans `spz` 1411 sans point convertible (souvent ids Forever récents) |
| Fiche encyclopédique publiée | **6** (rares : Kolkanis, Zalaphil, Scornn, Death Flayer, Flat Tusk, Geolord Mottle) | Les autres ouvrent une fiche **sur la page de zone** (pas de duplication de l’encyclopédie) |
| Loot officiel (`item_source.chance`, objets liés aux quêtes) | 69 PNJ, 311 paires, **184** avec chance conçue | Les chances absentes de cette table restent « Non documenté » |
| Loot observé Forever (`seen` / Drop Tables) | 67 PNJ, **635** paires, 4 427 tués cumulés (max par PNJ) | Les 218 PNJ sans `seen` ni chance : butin « Non documenté » |
| Observations | Nombre de drops et de tués dès que `seen` est rempli | Pas d’échantillon pour le reste (schéma community-stats toujours inactif) |
| World Loot | 142 objets flaggés `world` dans le client Forever **et** attestés sur des monstres de la zone ; taux moyen pondéré par les tués pour les 142 | Pas de source Forever pour un butin « régional » : catégorie **non affichée** (pas une colonne vide) |
| Ressources de métiers | 12 herbes, 2 filons (noms d’objets Forever sur la carte 1411, dont nœuds Forever spécifiques) | `oskill` vide : identification par le nom sourcé uniquement |
| Quêtes | 145 quêtes ancrées (pins de la carte de zone, ou PNJ/objet dont `spz` = {1411} uniquement, plus les 4 noms déjà sur la carte) | La fiche existante en mentionnait 64 (« index bêta ») ; pas de transposition Classic des quêtes multi-zones (Ashenvale, E’ko, etc. exclus) |
| Icônes d’objets | 62 / 246 items ont un fichier `assets/icone-jeu-{fileId}.webp` | Pas d’icône affichée sinon (pas d’image cassée, pas de Wowhead) |
| Fiches objets publiées | 2 / 246 | Lien uniquement si la page existe déjà |

Les tables `drop` fusionnées de forever.json (cMaNGOS / VMaNGOS / pfQuest, désaccords de taux documentés dans `report.json`) **ne sont pas transposées**. Les shards Classic déjà publiés dans `wiki/assets/loot/` ne sont pas réutilisés dans ces onglets.

## Ce qui a été construit (pilote uniquement)

- Référentiel unique `wiki/data/zones/durotar-bestiaire.json` (jeton 491e29, schéma `wk-zone-bestiaire/1`) : monstre / objet une seule fois, relations zone↔monstre↔objet, identifiants stables (préparation guides de leveling / Armurerie, rien de plus).
- Script reproductible et **déjà paramétré** : `pipeline/scripts/build_zone_bestiaire.py --zone --ui-map --area-id`.
- Interface dans la **fiche de zone existante** (pas d’architecture parallèle) : onglets Aperçu, Carte, Lieux, Bestiaire, Loot, World Loot (`nav.v39-tabs` déjà stylé). Tableaux triables + recherche ; cartes empilées sous 700 px (composant 13f `wk-v13-table-wrap`).
- Fiche individuelle au clic (`#npc-3098`, ex. Sanglier tacheté 1–2, Bête · Sanglier) + lien encyclopédie quand la page existe.
- Loot par monstre : nom, icône si présente, id, qualité, catégorie, niveau requis, taux (officiel **ou** observé, jamais mélangés), observations, lien objet.
- World Loot : filtres rareté / niveau / catégorie / probabilité minimale ; taux moyen pondéré ; type « Mondial » vs butin spécifique ailleurs.
- Filtres carte dynamiques (catégories : monstres, lieux, ressources de métiers, quêtes, PNJ) en complément des filtres de rôles de quête déjà présents. Testé : filtre « ressources » → 96 repères, tous `resource`.
- Crédits sur la page noindex « Sources et licences » (FR et EN).
- Mobile first, PC et 4K clavier/souris. Aucune prise en charge manette. Design ÉLITE, footer, CSP, Raveforge/ForgeCraft inchangés.

## Tests (exécutés, rien d’autre n’est prétendu)

- Unitaires `tests/v491-design/test_refonte_etape15.py` : 8 tests OK.
- Régression `test_refonte_etape14.py` : 7 tests OK (chrome 491e28 conservé).
- Playwright `tests/v491-design/elite15_journeys.mjs` : **ALL_OK**. Durotar FR et EN, viewports 360 / 390 / 768 / 1024 / 1648 / 4K, pas de débordement horizontal, onglets, tri, recherche, filtres carte, liens croisés World Loot → monstre, tableaux en cartes à 360 px. 404 = 0 sur l’arbre wiki (le 404 préexistant `/community/static/fonts/cinzel-latin.woff2`, hors wiki, est exclu comme aux étapes antérieures).

## Captures et prévisualisation

- Captures PC + mobile : `/workspace/elite-refonte/captures-etape15/`
- Prévisualisation locale (non déployée) : `http://127.0.0.1:8015/fr/zones/durotar/` et `http://127.0.0.1:8015/en/zones/durotar/`

## Fichiers principaux

- `pipeline/scripts/build_zone_bestiaire.py` (nouveau)
- `wiki/data/zones/durotar-bestiaire.json` (nouveau, ~638 Ko)
- `wiki/wk-zone-bestiaire.js`, `wiki/wk-zone-bestiaire.css` (nouveaux, chargés seulement sur Durotar)
- `wiki/wk-map.js` : attribut `data-id` sur les pins (rétrocompatible)
- `wiki/fr/zones/durotar/index.html`, `wiki/en/zones/durotar/index.html` (script 491e29)
- `wiki/fr/sources-et-licences/index.html`, `wiki/en/sources-and-licences/index.html`
- `tests/v491-design/test_refonte_etape15.py`, `tests/v491-design/elite15_journeys.mjs`

## Sources et licences (rappel)

- foreverfraddons/forever-db (`forever.json`, build 2026-11-30, empreinte `b26f7a00791a6224`) — GPL-3.0 : noms, loc FR, ctype, `seen`, flag `world`, vendeurs/maîtres, `spz`.
- Polestar forever-db 2026.11.1, client **1.60.1.70532** — GPL-3.0 : `item_source.chance`, spawns, ui_map 1411.
- Drop Tables (enregistrements WoW Forever) — CC BY-SA 4.0, y compris Blackthornes Farmer (MIT), Efficient Games (CC BY 4.0), Everloot (CC BY-SA 4.0), déjà fusionnés dans `seen`.
- Positions Atlas `positions-forever-491e16` et `assets/carte/1411/donnees.json` (déjà intégrés, GPL-3.0).
- Vérification des extractions : 1er décembre 2026 (Europe/Paris). Forever uniquement (pas d’Outreterre / TBC / Wrath).

## Coût estimé de généralisation aux autres zones

Le script est déjà paramétré. Pour chaque zone déjà pourvue d’un `positions-forever-*.json` et d’un `assets/carte/{uiMap}/donnees.json` : une exécution du builder (≈ 2–3 s après chargement de forever.json) + branchement du module (idéalement : activer `wk-zone-bestiaire.js` dès qu’un `data/zones/{slug}-bestiaire.json` existe, sans éditer 2 × N pages à la main).

Ordre de grandeur : **une demi-journée à une journée** pour générer toutes les zones outdoor de l’Atlas, brancher le module de façon générique, et étendre un échantillon de parcours Playwright — pas un nouvel audit. Le plafond restera le même : `ctype` ne couvre qu’un sous-ensemble de PNJ, les fiches encyclopédie ne couvrent qu’un sous-ensemble d’ids, les taux observés ne concernent que les mobs présents dans Drop Tables, et le butin « régional » restera non documenté tant qu’aucune source Forever ne le distingue.

## Budget

Travail du pilote Durotar **terminé** (inventaire, données sourcées, UI, tests, rapport, captures, commits sur la branche de test). Pas d’arrêt anticipé pour cause de budget. **Pas de généralisation**, **pas de déploiement**.

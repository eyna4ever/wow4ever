# RAPPORT — Étape 16 : généralisation Bestiaire & Loot (50 zones Atlas)

Date : 1er décembre 2026 (Europe/Paris)  
Branche : `feature/elite-16-zones` (depuis `feature/elite-15-bestiaire-loot` @ `10e141ade`)  
Jeton de cache : **491e30** (chrome partagé + module + JSON)  
`main` : non touchée (`3efde03f`). Production : non déployée, pas de release, pas d’envoi serveur.

## Périmètre

Les 50 zones de `wiki/atlas-data.json` (toutes ont déjà `positions-forever-491e16` et `assets/carte/{uiMap}/donnees.json`). Script réutilisé et paramétré : `pipeline/scripts/build_zone_bestiaire.py --all`. Aucune architecture parallèle, aucun nouvel audit, pas de Wowhead ni d’API payante. Le module existant (`wk-zone-bestiaire.js`) se charge depuis `wk-header.js` sur une fiche de zone, lit `bestiaire-manifest.json`, puis le JSON **de cette zone seulement**.

Les 50 zones ont des données sourcées (`hasData=true`). Les pages hors Atlas (ex. Mont Rochenoire / Blackrock Mountain, listes de zones) n’affichent **pas** d’onglets vides.

## Couverture (somme des 50 fiches)

Un même identifiant de monstre ou d’objet peut figurer dans plusieurs zones s’il y apparaît ; la fiche encyclopédie reste unique (stubs + `href` vers `/fr/creatures/…` ou `/fr/objets/…` déjà publiées).

| Champ | Couverture | « Non documenté » principal |
|---|---|---|
| Occurrences de PNJ | 12 062 | — |
| Noms EN / FR | 12 062 EN, 11 662 FR | 400 sans nom FR sourcé (affichés en EN) |
| Niveau min/max | 11 994 | 68 sans niveau (laissés vides / « Non documenté », jamais inventés) |
| Coordonnées | 11 562 | 500 sans point convertible |
| Type (`ctype`) | 586 (4,9 %) | Le référentiel `ctype` ne couvre qu’un sous-ensemble |
| Famille | 97 (0,8 %) | Idem |
| Fiche encyclopédie déjà publiée | 906 (7,5 %) | Les autres : fiche sur la page de zone, pas de duplication |
| Loot officiel (`item_source.chance`) | 4 327 PNJ, 24 537 paires avec chance | Le reste : pas de chance conçue quest-relevante |
| Loot observé Forever (`seen`) | 2 422 PNJ, 13 104 paires | ~80 % des occurrences sans échantillon Drop Tables |
| World Loot | 3 084 objets, **tous** avec taux moyen pondéré par les tués | Pas de butin « régional » (aucune source Forever) |
| Ressources | 570 herbes, 282 filons | Identification par le nom sourcé |
| Quêtes ancrées | 7 045 | Ancrage pins / `spz` exclusif, pas de transposition Classic multi-zones |

Règles inchangées : officiel vs observé jamais mélangés, pas de transposition automatique des chances Classic, aucun pourcentage inventé.

## Poids

- Total des JSON de zone + manifeste : **17,88 Mo** (17 875 286 octets).
- Par zone : min 32 Ko (Shen’dralas), médiane 342 Ko, moyenne 358 Ko, max **1,27 Mo** (Les Tarides).
- Chargement **à la demande** uniquement (pas de JSON global). Adapté au mobile : une seule zone est téléchargée à l’ouverture de la fiche.

## Interface

Onglets Aperçu / Carte / Lieux / Bestiaire / Loot / World Loot sur la fiche existante (`nav.v39-tabs`), tableaux 13f (cartes sous 700 px), tri, recherche, filtres carte, liens croisés. Design ÉLITE, mobile first, PC/4K clavier-souris, pas de manette. Footer, CSP, Raveforge/ForgeCraft inchangés.

## Tests (exécutés)

- Unitaires `test_refonte_etape16.py` : 7 OK. Régression 14 + 15 + theme/positions/04/09–13 : OK (jeton live 491e30).
- Playwright `elite16_journeys.mjs` : **ALL_OK**.
  - Échantillon : Durotar (bas niveau Horde), Forêt d’Elwynn (bas niveau Alliance, FR + slug EN `elwynn-forest`), Orgrimmar (capitale), Berceau-de-l’Hiver (haut niveau), Les Tarides (milieu, large), Mont Rochenoire (hors Atlas, **sans onglets**).
  - FR/EN, viewports 360 / 390 / 768 / 1024 / 1648 / 4K, pas de débordement, onglets, tri, recherche, filtres carte, liens croisés.
  - Contrôle automatique des liens internes sur les **100** fiches Atlas (50 FR + 50 EN) après chargement du module : 404 wiki = 0 (les routes d’application `/account/`, `/privacy/`, `/community/` et la fonte chrome préexistante sont hors arbre wiki statique).

## Captures et prévisualisation

- `/workspace/elite-refonte/captures-etape16/` (PC + mobile, échantillon).
- Prévisualisation locale (non déployée) : `http://127.0.0.1:8016/fr/zones/orgrimmar/`, `http://127.0.0.1:8016/en/zones/elwynn-forest/`, `http://127.0.0.1:8016/fr/zones/berceau-de-l-hiver/`, etc.

## Fichiers principaux

- `pipeline/scripts/build_zone_bestiaire.py` (`--all`, manifeste, JSON allégés, jeton 491e30)
- `wiki/data/zones/*-bestiaire.json` (50) + `wiki/data/zones/bestiaire-manifest.json`
- `wiki/wk-zone-bestiaire.js` / `.css` (plus de durcodage Durotar)
- `wiki/wk-header.js` (chargement conditionnel du module sur une fiche de zone)
- `wiki/wk-nav-v13.js` et 6303 pages HTML : jeton header **491e30** (SEARCH_V / HEADER_V 491e08, design 491e21 inchangés)
- `wiki/fr/sources-et-licences/index.html`, `wiki/en/sources-and-licences/index.html` (noindex)
- `tests/v491-design/test_refonte_etape16.py`, `tests/v491-design/elite16_journeys.mjs`

## Sources et licences

Inchangées par rapport à l’étape 15, appliquées à toutes les zones : foreverfraddons/forever-db GPL-3.0 (`forever.json`, build 2026-11-30, empreinte `b26f7a00791a6224`), Polestar forever-db 2026.11.1 client **1.60.1.70532** GPL-3.0, Drop Tables CC BY-SA 4.0. Vérification des extractions : 1er décembre 2026 (Europe/Paris). Forever uniquement.

## Budget

Généralisation aux 50 zones Atlas **terminée**. Pas d’arrêt anticipé pour cause de budget. **Pas de déploiement.**

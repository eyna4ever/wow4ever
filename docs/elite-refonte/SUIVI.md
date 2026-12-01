# Wowkipedia — Refonte graphique « Master Prompt ÉLITE »

Fichier de suivi persistant. Une seule étape à la fois. Aucune publication sans accord de Mathieu.

- Site : https://wowkipedia.com
- Dépôt de travail : `/workspace/wow4ever-sync-v43d` (eyna4ever/wow4ever)
- Kit : `/workspace/kit-elite`
- Captures avant : `/workspace/elite-refonte/captures-avant/`
- Inventaire ciblé : `/workspace/elite-refonte/INVENTAIRE.md` (copie dans `docs/elite-refonte/`)

## Point de départ (gelé pour cette refonte)

| Élément | Valeur |
|---|---|
| Branche de travail | `feature/elite-refonte-v2` |
| Commit de base | `6009add0cb2ebc6ab118b5b8cb96896c6a2676e9` (elite-06, `feature/elite-06-atlas-fr`) |
| `main` | `3efde03f552aff1e52d472039e2d2ab676d1c88c` — **ne pas bouger** |
| Jeton cache live | `491e07` (`wk-header.js` / `wk-design.css`) |
| Live constaté | 1er déc. 2026, ~02:05–02:09 Europe/Paris — `/fr/` HTTP/2 200, Last-Modified lun. 30 nov. 2026 01:58:52 GMT (UTC), identique au checkout |
| Rollback existant | `deploy/v491-elite-06/rollback-v491-elite-06.sh` (SHA-256 `25f7d95f4e82ca3df9bc455aec53548622df1df1b6ce734b3fdff5051ca6c58f`) |
| Paquet elite-06 | `deploy/v491-elite-06/` tarball SHA `332f47d24d4b39853a1565c991b233ebb16d94fee2428073c44d5126e15930f7` |
| Fichiers sales non commités | restes elite-03 (`deploy/v491-elite-03/*` + Caddyfile.example) — **laissés hors de cette branche** |

Interdits toujours en vigueur : pas de déploiement, pas de merge, pas de `send.py`, pas de toucher à Raveforge/ForgeCraft, pas de Caddy/CSP, pas de génération d’image, pas d’API/dépendance payante, ne pas lire `.env`/secrets, ne rien inventer.

## Plan des 12 étapes

| # | Étape | État |
|---|---|---|
| 01 | Sauvegarde + inventaire ciblé | **FAIT** — 1er déc. 2026, Europe/Paris. En attente de validation Mathieu. |
| 02 | Design system (tokens, préfixe, sans reset global, sans collision) | à faire |
| 03 | En-tête + navigation | à faire |
| 04 | Dashboard / accueil | à faire |
| 05 | Actualités (sans images, métadonnées à gauche) | à faire |
| 06 | Encyclopédie / recherche | à faire |
| 07 | Fiches | à faire |
| 08 | Forum | à faire |
| 09 | Guides / outils | à faire |
| 10 | Armurerie — pré-intégration, drapeau **désactivé** | à faire |
| 11 | Optimisation | à faire |
| 12 | Validation / rollback — publication seulement après accord | à faire |

Priorité de style : maquette `01-dashboard.png`. Les chiffres et contenus des maquettes sont fictifs — ne pas les reproduire.

## Décisions en attente (Mathieu)

Voir la section « Écarts » du rapport et `INVENTAIRE.md` § Ressources manquantes :

1. Art d’en-tête panorama Alliance (château) / Horde (temple) — fournir des visuels officiels ou autorisés, ou conserver les portraits nain/tauren existants.
2. Écussons lion Alliance / loup Horde en grands boucliers — fournir ou dessiner en SVG sous validation, ou s’en passer.
3. Logo central médaillon « W » — fournir, adapter le `favicon.svg` existant (livre + étoile, pas un W), ou rester sur le wordmark typographique actuel.
4. Compteurs dashboard : fiches publiées (accueil actuel) **ou** totaux du catalogue de recherche `catalog-v49.json` (plus larges) — jamais les nombres des maquettes.
5. Actualités : la spec impose une liste **sans images** alors que l’index actuel a des illustrations d’ambiance (`art-*`). Confirmer le retrait des images à l’étape 05.
6. Préfixe CSS : le kit et le site partagent déjà `--wk-*` et la classe `.wk-panel` (menu déroulant). Valider un préfixe kit distinct (ex. `.wke-`) **ou** une intégration prudente dans `wk-design.css` existant.

## Journal

- 2026-12-01, Europe/Paris — Étape 01 : branche créée depuis `6009add0`, inventaire ciblé, captures avant, ce fichier. Aucune modification visuelle. `main` intact.

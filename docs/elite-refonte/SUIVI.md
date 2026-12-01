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
| 01 | Sauvegarde + inventaire ciblé | **FAIT et validé** par Mathieu (1B, 2C, 3A, 4 Oui). |
| 02 | Design system (tokens, préfixe, sans reset global, sans collision) | **FAIT** — 1er déc. 2026, Europe/Paris. |
| 03 | En-tête + navigation | **FAIT** — 1er déc. 2026, Europe/Paris. En attente de validation Mathieu. |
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

## Décisions Mathieu (après étape 01)

1B — Il fournira panorama / écussons / médaillon W (fournis pour l’étape 03). En attendant (puis désormais) ne rien générer.
2C — Compteurs = fiches publiées **et** totaux catalogue, libellés distincts (démo sur la page de test ; application accueil = étape 04).
3A — Étendre `wk-design.css`, ne pas redéfinir `.wk-panel`, nouveaux noms `.wk-ds-*`, jetons `--wk-elite-*` sans écraser les `--wk-*` historiques.
4 — Retrait des images d’actualités à l’étape 05 seulement.

## Journal

- 2026-12-01, Europe/Paris — Étape 02 : jetons `--wk-elite-*`, composants `.wk-ds-shell` / `.wk-ds-box` / tuiles / lignes d’actu / tableaux / boutons / 4 densités mémorisées (`wk-density.js`, localStorage `wk-density`), `prefers-reduced-motion`, page de test noindex `/design-system/`. Contrastes AA des nouveaux jetons OK. Accueil inchangé (3 tailles identiques pixel à pixel ; 1648 : 120 px / 0,008 %, delta max 17 — négligeable). Trait kit `#344b5c` relevé en `--wk-elite-line:#6a869c` pour 3:1.
- 2026-12-01, Europe/Paris — Étape 03 : panorama, logo W et écussons fournis par Mathieu intégrés via `wk-header.js` (classe `.is-elite-art`, hors forum `.community`). Wordmark et sous-titre restent du texte HTML. Jeton de cache `491e08`. **Les écussons sont inspirés de Warcraft et non officiels : droits à vérifier avant production.** Sans JS, le bandeau nain/tauren reste. Sous-titre masqué sous 480 px pour garder « WOWKIPEDIA » lisible. Forum non retouché (étape 08). Pas de déploiement.

## Captures

- Avant (étape 01) : `/workspace/elite-refonte/captures-avant/`
- Étape 02 (accueil inchangé + page de test) : `/workspace/elite-refonte/captures-etape02/`
- Étape 03 (nouvel en-tête) : `/workspace/elite-refonte/captures-etape03/`
- Comparaisons maquette : `comparaison-header-1648-maquette.png`, `comparaison-header-390-maquette.png`

# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/v42/compare-v42-v43e.json`.

## Version actuelle

v43e en ligne sur wowkipedia.com depuis le 28/11/2026 vers 21:33 (Europe/Paris). Release `20261128T203241`. Sauvegarde serveur : `/root/wow4ever-v43e-backup-20261128T203241`. Retour arrière : `bash /root/wow4ever-rollback-v43e.sh` (revient à la v43d).

## Dernière étape validée

Réintégration du lot v42 dans le pipeline (Oui t432u). `counts42.json` reconstruit depuis les sources déjà présentes (`gen_v41.py`, `frag42.py`, `data42.py`). Instantané `pipeline/data/entries-runtime-v42.json` : 222 fiches (10 nouvelles fiches matériaux, 94 révisions). Les 3 fiches Collections mascottes/jouets/héritage n’ont pas été réémises (libellé v42 déjà dans l’instantané v41). Aucune régénération du wiki, aucun déploiement, `main` et le serveur inchangés.

## Décisions techniques importantes

- Périmètre Forever uniquement.
- Sources officielles Blizzard en premier.
- Données issues des fichiers client : pas de mention « à confirmer ».
- Données tierces : marquées « à confirmer » ; aucun nom de site tiers dans le texte des pages.
- Données GPL-3.0 (forever-db / Polestar) acceptées, créditées sur la page noindex « Sources et licences ».
- Objets Classic uniquement s’ils sont présents dans le client Forever.
- Pages en noindex, pas de sitemap.
- Caddyfile et CSP inchangés ; Raveforge non touché.
- Style journal de quête (parchemin, bordures dorées) ; pas de bannière sur l’accueil.
- Production uniquement après un Oui explicite de Mathieu.
- Déploiement : `nc` sur le port 8738, `w.sh`, puis `update-vXX.sh` depuis la release GitHub `deploy-v5-20261030`.
- La routine de veille n’écrit que des brouillons ; publication sur Oui.
- Aucune fusion ni publication sans accord explicite. PR #1 (Polestar) non fusionnée. ForgeCraft et RaveForge hors périmètre.
- Les instantanés `entries-runtime-*.json` reflètent l’état déjà en ligne ; on ne repasse pas par `import.mjs` (qui forcerait le statut brouillon).

## Fichiers concernés

- `pipeline/data/entries-runtime-v42.json` : instantané compilé v42 (222 fiches).
- `pipeline/data/entries-runtime-v41.json` (212 fiches) et `entries-runtime-v39.json` (211 fiches) conservés.
- `pipeline/data/lots/v42/` : `v42-new.entries.json`, `v42-rev.entries.json`, `counts42.json`, `compare-v42-v43e.json`.
- `pipeline/scripts/compile-runtime-v42.py`, `pipeline/scripts/compare-runtime-v42-to-v43e.py`.
- `pipeline/data/lots/collections/`, `pipeline/scripts/compile-runtime-v41.py`.
- `wiki/` : site encyclopédique FR/EN (sync v43d dans le dépôt ; v43e = delta déployé).
- `outils/`, `deploy/production/`, `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `docs/v21-elite/`, `docs/sources/`.
- `tests/`, `tools/`, `community/` (pages communauté non publiées).
- Assets de release `deploy-v5-20261030` ; paquet v43e hors branche : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

Compilation v42 : 222 fiches ; les 10 identifiants matériaux et les 5 fiches Collections sont présents. Comparaison à blanc contre le paquet local v43e (5 Collections + 10 matériaux) : 0 écart de contenu ; les 10 écarts v42 précédemment signalés ont disparu. L’ancien extracteur signale encore 4 différences de présentation : pastille « Données du jeu » au chapô des jouets, chemins d’hub héritage présents en href HTML plutôt qu’en texte brut.

## Blocages

- Le JSON compilé s’arrête à la v42 ; les lots v43c–v43e (correctifs, Blackmaw, abonnement, podcast) restent hors de cette source unique, de même que `v40-cross-links.json` et d’éventuels ajustements v42b/v43b (recherche, carte).
- 28 fiches du runtime n’ont toujours pas de corps `article` (contenu seulement dans le HTML) — écart antérieur à v40.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- La console VNC Hetzner brouille, perd et réordonne les touches ; les commandes longues n’y sont pas fiables.
- 3404 avertissements d’ancres `#mat-` hérités (aucun ajout en v43e).

## Prochaine mission prioritaire

Réintégrer les mises à jour d’articles v43c–v43e (correctifs, Blackmaw, abonnement, podcast) dans le JSON compilé du pipeline, sans régénérer ni déployer le wiki.

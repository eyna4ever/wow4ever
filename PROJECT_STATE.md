# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/collections/compare-v41-v43e.json`.

## Version actuelle

v43e en ligne sur wowkipedia.com depuis le 28/11/2026 vers 21:33 (Europe/Paris). Release `20261128T203241`. Sauvegarde serveur : `/root/wow4ever-v43e-backup-20261128T203241`. Retour arrière : `bash /root/wow4ever-rollback-v43e.sh` (revient à la v43d).

## Dernière étape validée

Réintégration partielle des lots v40–v41 dans le pipeline (Oui t431u). v40 n’ajoute aucune fiche (correctif CSS seulement). v41 : hub Collections ajouté, 4 fiches collections révisées, instantané `pipeline/data/entries-runtime-v41.json` (212 fiches). Instantané v39 conservé. Aucune régénération du wiki, aucun déploiement, `main` et le serveur inchangés.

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

- `pipeline/data/entries-runtime-v41.json` : instantané compilé v41 (212 fiches).
- `pipeline/data/entries-runtime-v39.json` : instantané v39 conservé (211 fiches).
- `pipeline/data/lots/collections/` : lot v41 (hub + 4 révisions) et `compare-v41-v43e.json`.
- `pipeline/scripts/compile-runtime-v41.py`, `pipeline/scripts/compare-runtime-v41-to-v43e.py`.
- `wiki/` : site encyclopédique FR/EN (sync v43d dans le dépôt ; v43e = delta déployé).
- `pipeline/data/lots/`, `pipeline/data/batches/` : lots structurés.
- `outils/` : scripts de génération et d’importation (v40b à v43d sur la branche de sync).
- `deploy/production/`, `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `docs/v21-elite/`, `docs/sources/`.
- `tests/`, `tools/`, `community/` (pages communauté non publiées).
- Assets de release `deploy-v5-20261030` ; paquet v43e hors branche : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

Compilation v41 : 212 fiches, les 5 identifiants v41 sont présents. Comparaison à blanc contre le paquet local v43e (5 fiches Collections, titres OK). 10 écarts, tous imputables à des ajouts v42 encore absents du runtime : obtention des montures 28→32 (vendeurs à confirmer), mention du client au chapô des jouets, chemins d’hub héritage rendus autrement dans le HTML. v43e live : 50/50 tests OK, 477 pages (contrôles curl déjà faits, non relancés ici).

## Blocages

- Le JSON compilé s’arrête à la v41 ; les lots v42–v43e (matériaux, 97 révisions, correctifs, Blackmaw, abonnement, etc.) restent hors de cette source unique.
- `gen_entries42.py` exige `out/counts42.json`, artefact absent et non régénéré ici.
- `v40-cross-links.json` n’est pas un lot d’entrées et n’a pas été réintégré.
- 28 fiches du runtime n’ont toujours pas de corps `article` (contenu seulement dans le HTML) — écart antérieur à v40.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- La console VNC Hetzner brouille, perd et réordonne les touches ; les commandes longues n’y sont pas fiables.
- 3404 avertissements d’ancres `#mat-` hérités (aucun ajout en v43e).

## Prochaine mission prioritaire

Réintégrer le lot v42 (10 fiches matériaux et 97 révisions) dans le JSON compilé du pipeline, sans régénérer ni déployer le wiki.

# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/v43e/compare-v43e-*.json`.

## Version actuelle

v43e en ligne sur wowkipedia.com depuis le 28/11/2026 vers 21:33 (Europe/Paris). Release `20261128T203241`. Sauvegarde serveur : `/root/wow4ever-v43e-backup-20261128T203241`. Retour arrière : `bash /root/wow4ever-rollback-v43e.sh` (revient à la v43d).

## Dernière étape validée

Réintégration de `v40-cross-links.json` comme relations d’entrées dans le JSON compilé (Oui t435u). 43 paires dirigées uniques, toutes présentes dans le paquet local v43e et pointant vers une fiche existante : 27 déjà dans le runtime, 16 ajoutées sur 10 fiches. Aucun lien inventé. Aucune régénération du wiki, aucun déploiement, `main` et le serveur inchangés.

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

- `pipeline/data/entries-runtime-v43e.json` : instantané compilé v43e (223 fiches).
- `pipeline/data/entries-runtime-v42.json` (222), `entries-runtime-v41.json` (212) et `entries-runtime-v39.json` (211) conservés.
- `pipeline/data/lots/v43e/` : lots articles, corps, relations v40 et comparaisons.
- `pipeline/data/lots/completion/v40-cross-links.json` (lot d’insertions, non modifié).
- `pipeline/scripts/compile-runtime-v43e-cross-links.py`, `compare-runtime-v43e-cross-links.py`, et les scripts v43e déjà présents.
- `wiki/` : site encyclopédique FR/EN (sync v43d dans le dépôt ; v43e = delta déployé).
- `outils/`, `deploy/production/`, `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `docs/v21-elite/`, `docs/sources/`.
- `tests/`, `tools/`, `community/` (pages communauté non publiées).
- Assets de release `deploy-v5-20261030` ; paquet v43e hors branche : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

Comparaison à blanc des 43 paires v40 contre le runtime et le paquet local v43e : 0 écart (cible existante, chemins FR/EN présents dans le HTML live, relations désormais dans le JSON).

## Blocages

- Les relations hors lot v40 n’ont pas encore été auditées sur l’ensemble des 223 fiches.
- 2 brouillons sans corps `article` : `forever-news-beta` (pas de page dédiée) et `forever-news-podcast-tech` (renvoi après fusion).
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- La console VNC Hetzner brouille, perd et réordonne les touches ; les commandes longues n’y sont pas fiables.
- 3404 avertissements d’ancres `#mat-` hérités (aucun ajout en v43e).

## Prochaine mission prioritaire

Auditer toutes les relations du JSON compilé (223 fiches, pas seulement v40) contre le paquet local v43e : chaque cible existe, les chemins FR/EN correspondent, signaler orphelins et réciproques manquantes, sans inventer ni fusionner de liens, sans régénérer ni déployer le wiki.

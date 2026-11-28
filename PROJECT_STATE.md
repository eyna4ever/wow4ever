# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/` et `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt`.

## Version actuelle

v43e en ligne sur wowkipedia.com depuis le 28/11/2026 vers 21:33 (Europe/Paris). Release `20261128T203241`. Sauvegarde serveur : `/root/wow4ever-v43e-backup-20261128T203241`. Retour arrière : `bash /root/wow4ever-rollback-v43e.sh` (revient à la v43d).

## Dernière étape validée

Déploiement v43e (Oui t428u) : lot de correctifs du 25 novembre et passe de célébration, fiches Correctifs Forever et Abonnement (FR/EN), vérifié en ligne. Synchronisation dépôt antérieure : branche `sync/live-v43d-20261125` (commit `90cb39dcb198f3f8f9e16eaabe00eac1c5b875d3`), sans fusion ni modification de `main`. Ce fichier est le journal V44 demandé (t430u).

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

## Fichiers concernés

- `wiki/` : site encyclopédique FR/EN (sync v43d dans le dépôt ; v43e = delta déployé).
- `pipeline/data/entries-runtime-v39.json` : état compilé à la v39 (211 fiches).
- `pipeline/data/lots/`, `pipeline/data/batches/` : lots structurés postérieurs au runtime v39.
- `outils/` : scripts de génération et d’importation (v40b à v43d sur la branche de sync).
- `deploy/production/` : scripts de mise à jour et de retour arrière.
- `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `docs/v21-elite/`, `docs/sources/`.
- `tests/`, `tools/`, `community/` (pages communauté non publiées).
- Assets de release `deploy-v5-20261030` : `wow4ever-wiki-v43e.tar.gz`, `update-v43e.sh`.
- Paquet et outils v43e (hors branche de sync) : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

v43e : 50/50 tests OK ; 477 pages HTML ; 79 pages HTML modifiées, 0 nouvelle page ; 0 lien cassé ajouté. Contrôles curl du site en ligne : OK. Avertissements d’ancres `#mat-` inchangés (voir Blocages).

## Blocages

- Le JSON compilé du pipeline s’arrête à la v39 ; les lots v40–v43e ont été appliqués par scripts Python successifs, hors de cette source unique.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- La console VNC Hetzner brouille, perd et réordonne les touches ; les commandes longues n’y sont pas fiables.
- 3404 avertissements d’ancres `#mat-` hérités (aucun ajout en v43e).

## Prochaine mission prioritaire

Réintégrer les lots v40–v43e dans les données du pipeline afin d’en faire la source de vérité unique, sans régénérer ni déployer le wiki.

# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/v43e/compare-v43e-*.json`.

## Version actuelle

Production : v43e (inchangée), en ligne depuis le 28/11/2026 vers 21:33 (Europe/Paris). Release `20261128T203241`. Sauvegarde serveur : `/root/wow4ever-v43e-backup-20261128T203241`. Retour arrière : `bash /root/wow4ever-rollback-v43e.sh` (revient à la v43d).

« V44 » = consolidation du pipeline sur la branche `pipeline/lots-v40-v43e` (`3c89933`), non déployée. Version stable sauvegardée : tag `stable-v44-pipeline` (sur `3c89933`).

« V45 — Smart Search » en cours sur la branche `search/v45-mm1` (non déployée, aucune PR).

## Dernière étape validée

V45, micro-mission 1 (Oui t436u) : moteur de recherche des pages (`wiki/ui-core.mjs`) — repliement de recherche (œ/æ/ß, apostrophes, tirets), tolérance aux fautes de frappe (distance de Damerau-Levenshtein, 1 faute jusqu’à 7 lettres, 2 dès 8, jamais sous 4 lettres, mot du début de saisie compris), classement par pertinence (titre entier > début de titre > mot du titre > description > texte). La ligne d’état de l’en-tête (`wiki/wk-header.js`) indique « Résultats pour … » après une correction. Index inchangé : `search-index.json` (221 fiches publiées) correspond exactement aux 221 fiches publiées du JSON compilé. Vérification de production limitée à quelques `curl` (accueil FR/EN, `search-index.json`, `search-detail-fr/en.json`, un article) : tout répond 200 et les JSON sont valides. Aucun déploiement, `main` et serveur inchangés.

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

- `wiki/ui-core.mjs` (recherche des pages : `foldSearch`, `prepareSearch`, `editDistance`, `fuzzyWords`, `searchPrepared`) et `wiki/wk-header.js` (ligne d’état « Résultats pour »). Identiques à la production v43e avant modification.
- `tests/v45-search/search-mm1.test.mjs` : test déterministe (`node tests/v45-search/search-mm1.test.mjs [index] [ancien ui-core.mjs]`).
- Copie locale de travail : `/workspace/wowkipedia-v21-elite/v45-test/mm1/` (les 2 fichiers modifiés, à superposer au paquet v43e).
- `pipeline/data/entries-runtime-v43e.json` (223 fiches) et lots `pipeline/data/lots/v43e/`.
- `wiki/` : site FR/EN (sync v43d dans le dépôt ; v43e = delta déployé) ; `outils/`, `deploy/production/`, `docs/`, `tests/`, `tools/`, `community/`.
- Paquet v43e hors branche : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

Recherche des pages, index v43e réel (221 fiches), 52 requêtes FR/EN dont fautes de frappe : 52/52 trouvées dans le top attendu (ancien moteur : 30/52), 0 régression ; 924 mots de titres FR+EN : aucun résultat perdu ; garde-fous (charabia sans résultat, rien sous 4 lettres, requête exacte non « corrigée ») OK. Temps de réponse (Node, ordinateur) : médiane 0,5 ms, p95 ≈ 9 ms, première requête fautive avec construction du vocabulaire ≈ 7 ms, préparation de l’index ≈ 70 ms. Non mesuré sur Android réel. L’affichage du message « Résultats pour » (`wk-header.js`) n’a pas été testé dans un navigateur (seulement `node --check`).

## Blocages

- Termes de 3 lettres ou moins non corrigés (choix volontaire contre le bruit).
- La recherche détaillée dans les pages (`search-detail-*.json`, `searchDetails`) n’a pas encore la tolérance aux fautes ni les synonymes.
- Test navigateur / Android réel non fait ; déploiement non autorisé.
- 2 brouillons sans corps `article` (`forever-news-beta`, `forever-news-podcast-tech`) ; relations hors lot v40 non auditées.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- 3404 avertissements d’ancres `#mat-` hérités.

## Prochaine mission prioritaire

V45 micro-mission 2 : synonymes FR/EN (classes, métiers, zones, termes courants) et tolérance aux fautes dans `searchDetails` (`search-detail-fr/en.json`), avec jeu de tests déterministe ; puis filtres (catégorie, classe, métier, niveau) et fiches associées via `relations`. Test navigateur Android avant tout déploiement.

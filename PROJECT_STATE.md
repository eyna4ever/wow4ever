# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/v43e/compare-v43e-*.json`.

## Version actuelle

Production : v43e (inchangée), en ligne depuis le 28/11/2026 vers 21:33 (Europe/Paris). Release `20261128T203241`. Sauvegarde serveur : `/root/wow4ever-v43e-backup-20261128T203241`. Retour arrière : `bash /root/wow4ever-rollback-v43e.sh` (revient à la v43d).

« V44 » = consolidation du pipeline sur `pipeline/lots-v40-v43e` (`3c89933`), tag `stable-v44-pipeline`, non déployée.

« V45 — Smart Search » : MM1 sur `search/v45-mm1` (`c7da3ca`) ; MM2 sur `search/v45-mm2` (cette branche). Non déployée, aucune PR.

## Dernière étape validée

V45, micro-mission 2 (Oui t437u) : recherche détaillée (`searchDetails` dans `wiki/ui-core.mjs`) — mêmes repliement et tolérance aux fautes que la MM1, plus synonymes FR/EN. Liste unique `wiki/search-synonyms.json` (227 groupes) : titres FR↔EN déjà présents dans `search-index.json`, libellés de types/catégories, et abréviations courantes (HV, SW, BFD, AV, WC, SM, ZF, SFK, RFC, IF, Org, UC, TB, PNJ, NPC, JCJ, PvP) qui ne pointent que vers ces noms. Aucun nom inventé. L’en-tête charge ce JSON avec `search-detail-*.json` et affiche « Résultats pour … » après une correction. Les synonymes t411u des créatures (FR) sont conservés. Index détaillé inchangé. Aucun déploiement, `main` et serveur inchangés.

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

- `wiki/ui-core.mjs` (`foldSearch`, `fuzzyTerms`, `prepareSynonyms`, `prepareDetails`, `searchDetails`) et `wiki/wk-header.js` (chargement des synonymes, ligne d’état).
- `wiki/search-synonyms.json` : liste unique curatée.
- `tests/v45-search/search-mm2.test.mjs` (et `search-mm1.test.mjs` inchangé, toujours vert).
- Copie locale : `/workspace/wowkipedia-v21-elite/v45-test/mm2/` (à superposer au paquet v43e).
- `pipeline/data/entries-runtime-v43e.json`, lots `pipeline/data/lots/v43e/`.
- Paquet v43e : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

MM1 (pages, 221 fiches) : 52/52, 0 régression sur 924 mots, médiane 0,5 ms, p95 ≈ 6 ms.

MM2 (détail v43e, 20 017 fiches FR / 19 862 EN) : 46/46 requêtes FR/EN (synonymes, abréviations, fautes, y compris typo+synonyme ; l’ancien moteur : 13/46), 0 régression. 160 mots exacts de noms : 0 résultat perdu. Garde-fous OK (charabia, rien sous 4 lettres, requête exacte non « corrigée »). Temps Node : préparation ≈ 160 ms ; médiane 35 ms, p95 ≈ 96 ms, max ≈ 155 ms par requête. Non mesuré sur Android réel. Le chargement de `search-synonyms.json` et le message d’état n’ont pas été testés dans un navigateur (`node --check` seulement).

## Blocages

- Termes de 3 lettres ou moins non corrigés (sauf abréviations exactes de la liste).
- Test navigateur / Android réel non fait ; déploiement non autorisé.
- Filtres (catégorie, classe, métier, niveau) et suggestions de fiches associées pas encore dans cette micro-mission.
- 2 brouillons sans corps `article` (`forever-news-beta`, `forever-news-podcast-tech`) ; relations hors lot v40 non auditées.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- 3404 avertissements d’ancres `#mat-` hérités.

## Prochaine mission prioritaire

V45 micro-mission 3 : filtres de recherche (catégorie, classe, métier, niveau lorsque les données de l’index le permettent) et suggestions de fiches associées via `relations`, sans changer le design, avec tests ciblés. Test navigateur Android avant tout déploiement.

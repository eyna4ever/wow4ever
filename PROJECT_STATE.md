# PROJECT_STATE

Journal unique de progression Wowkipedia (protocole V44). Point d’entrée des sessions suivantes. Ne pas dupliquer les rapports détaillés : voir `docs/SYNC-LIVE-v43d.md`, `docs/v43d/`, `/workspace/wowkipedia-v21-elite/v43e-test/RAPPORT-v43e.txt` et `pipeline/data/lots/v43e/compare-v43e-*.json`.

## Version actuelle

Production : v43e au moment de la préparation (28/11/2026, release `20261128T203241`, sauvegarde `/root/wow4ever-v43e-backup-20261128T203241`, retour arrière `bash /root/wow4ever-rollback-v43e.sh` -> v43d). **V45 : paquet de déploiement prêt (Mathieu : « Déploie directement », t439u), NON lancé sur le serveur au moment de cette note** ; voir « Paquet de déploiement V45 ». Après lancement : retour arrière `bash /root/wow4ever-rollback-v45.sh` (-> v43e).

« V44 » = consolidation du pipeline sur `pipeline/lots-v40-v43e` (`3c89933`), tag `stable-v44-pipeline`, non déployée.

« V45 — Smart Search » : MM1 sur `search/v45-mm1` (`c7da3ca`) ; MM2 sur `search/v45-mm2` (`83a7917`) ; MM3 sur `search/v45-mm3` (cette branche). Non déployée, aucune PR.

## Dernière étape validée

V45, micro-mission 3 (Oui t438u) : filtres de recherche et suggestions de fiches liées, sans inventer de données. Filtre possible : `category` (12 valeurs déjà dans `index.categories`, présente sur les 221 fiches de l’index). Puces compactes `.wk-dfilter` (style journal de quête, utilisables sur Android) au-dessus des résultats de pages ; le même filtre restreint aussi les résultats détaillés via la catégorie de la page parente. Filtres impossibles (aucun champ structuré dans l’index, le runtime ou les lignes détaillées) : classe, spécialisation, métier, niveau. Les catégories `classes` et `professions` ne sont pas un filtre par classe ou métier nommé. Des mentions libres du type « niveau 50–52 » dans certaines lignes de détail n’ont pas été transformées en filtre. Suggestions : `wiki/search-relations.json` copié du runtime v43e (208 fiches, 974 liens publiés, ordre du pipeline conservé) ; 1 cible brouillon omise (`forever-news-launch` → `forever-news-beta`). Les fiches classe individuelles n’ont pas de `relations` sortantes : aucune n’a été inventée. L’en-tête affiche jusqu’à 3 puces « Fiches liées » sous un résultat, en excluant les fiches déjà listées. Index `search-index.json` / `search-detail-*.json` inchangés. Aucun déploiement, `main` et serveur inchangés.

## Paquet de déploiement V45 (t439u, préparé le 28/11/2026, serveur non touché)

Base : v43e (wiki `835af0fd…`). Contenu : branche `search/v45-mm3` `bba2d54` seulement — `wiki/ui-core.mjs`, `wiki/wk-header.js`, `wiki/v2.css` modifiés ; `wiki/search-synonyms.json`, `wiki/search-relations.json` ajoutés ; `community/app.py` : seule modification, +2 noms dans la liste blanche des fichiers du wiki (le test « tout fichier du wiki est servi » l’exige ; en production Caddy sert déjà le wiki en statique). Aucune page HTML, aucun index de recherche, ni CSP, ni Caddyfile, ni chemin changé. Nouvelle empreinte wiki `03a167c0…` (1942 fichiers, 477 pages).

Assets sur la release GitHub `deploy-v5-20261030` : `update-v45.sh` sha256 `91bd435ce3c23c4376017c1d4c8d805a0d8e65b94337797c646459417cfbc19c`, `wow4ever-wiki-v45.tar.gz` sha256 `41af750bdb830fa7edd361ffea835a90c62260ff0a12b1eedc30344155004473` (8 fichiers) ; re-téléchargés et vérifiés. Script dérivé de `update-v43e.sh` (sauvegarde, empreinte v43e vérifiée fichier par fichier, retour arrière automatique, `/root/wow4ever-rollback-v45.sh`, contrôles après bascule dont raveforge 401/301, CSP/sitemap/Caddyfile inchangés). Fin attendue : `WOW4EVER_UPDATE_V45_DONE`.

Essais : suite unittest de la release 51/51 (v43e : 50/50 + 1 test V45) ; MM1 52/52, MM2 46/46, MM3 22/22 sur l’arbre v45 ; essais à blanc en fausse racine (succès, relance refusée, retour arrière manuel, échec simulé, simulateur absent, SHA faux, base v43d, release inattendue, wiki altéré, v45 déjà en ligne, non-root) ; fumée Chrome mobile 412x915 avec la CSP de production : chargement de `search-relations.json` / `search-synonyms.json` sans violation CSP, puces de catégorie (36 px de haut), fiches liées. Pas d’essai sur Android réel (Mathieu l’a écarté). Détail : `/workspace/wowkipedia-v21-elite/v45-test/` ; outils : `outils/v45/`.

Note : les pages HTML contiennent `modulepreload ui-core.mjs?v=42c` (non modifiées) ; le navigateur charge donc aussi cette URL (~24 Ko, contenu v45) en plus de `?v=45mm3`. Sans effet fonctionnel.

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

- `wiki/ui-core.mjs` (`searchPrepared` filtre `category` + `counts`, `searchDetails` filtre `category`, `attachRelations`, `relatedSuggestions`) et `wiki/wk-header.js` (puces catégorie, fiches liées, `search-relations.json`).
- `wiki/search-relations.json` : relations publiées uniquement.
- `wiki/v2.css` : puces `.wk-related` / `.wk-related-chip` (même style que `.wk-dfilter`).
- `tests/v45-search/search-mm3.test.mjs` (relance aussi MM1 et MM2).
- Copie locale : `/workspace/wowkipedia-v21-elite/v45-test/mm3/` (à superposer au paquet v43e).
- Inchangés : `wiki/search-index.json`, `wiki/search-detail-*.json`, `wiki/search-synonyms.json`.
- `pipeline/data/entries-runtime-v43e.json`, lots `pipeline/data/lots/v43e/`.
- Paquet v43e : `/workspace/wowkipedia-v21-elite/v43e-test/`.

## Tests et résultats

MM3 : 22/22 contrôles (filtre catégorie pages et détail, comptes, suggestions dans l’ordre du pipeline, cible brouillon exclue, id inventé ignoré, absence de champs classe/spé/métier/niveau). Relance MM1 : 52/52, 0 mot perdu sur 924, médiane 0,5 ms, p95 6,1 ms. Relance MM2 : 46/46, 0 perdu sur 160, préparation 189 ms, médiane 33 ms, p95 107 ms, max 152 ms. Filtre catégorie : médiane 0,42 ms, p95 6,7 ms. Suggestions liées : médiane 0,03 ms. Non mesuré sur Android réel. Les puces et le chargement de `search-relations.json` n’ont pas été testés dans un navigateur (`node --check` seulement).

## Blocages

- Pas de filtre classe, spécialisation, métier ou niveau : ces champs n’existent pas dans les données.
- Termes de 3 lettres ou moins non corrigés (sauf abréviations exactes de la liste).
- Test navigateur / Android réel non fait ; déploiement non autorisé.
- 2 brouillons sans corps `article` (`forever-news-beta`, `forever-news-podcast-tech`) ; relations hors lot v40 non auditées.
- Un ancien `DISCORD_CLIENT_SECRET` reste dans l’historique de `main` (non réécrit).
- 3404 avertissements d’ancres `#mat-` hérités.

## Prochaine mission prioritaire

Test navigateur / Android réel de la recherche V45 (MM1–MM3) avant tout déploiement. Ensuite, selon accord : peaufinage de l’autocomplétion, ou autre lot V45 restant.

# Étape 12 — VALIDER

Date : 2026-12-01, Europe/Paris. Autorisation : Mathieu « Oui » (t510u / [pt510u]). Aucune mise en ligne.

## Mission

Valider la refonte (comparer les captures aux maquettes 01–04, tester les parcours, préparer un paquet de mise en ligne complet avec sauvegarde et rollback) sans déployer, sans merger `main`, sans toucher à Raveforge/ForgeCraft ni à la CSP/SEO/sitemap, sans inventer de donnée, sans prétendre à un test non réalisé.

## Résultat

Branche `feature/elite-12-validation` empilée sur `feature/elite-11-optimisation` (`6dc3201f6`). Greffe des hooks et de la compatibilité positions forever-db (token données 491e16) sur la refonte (jetons visuels 491e21). Tableau d’écarts honnête rédigé. Parcours Playwright FR/EN desktop+mobile exécutés. Paquet complet préparé à partir de la base actuellement en prod (`feature/elite-positions-prod` `8074762a1`) : archive, script d’update avec sauvegarde vérifiée avant bascule, rollback testé en dry-run (`W491_TEST=1`), SHA-256, LIRE-MOI. **L’archive n’a pas été uploadée sur GitHub et n’a pas été envoyée au serveur.**

Les droits des écussons/panorama restent à vérifier. Deux options sont documentées (art actif par défaut, ou `W491_SANS_ECUSSONS=1`) : **aucune n’est tranchée**.

## Tests

Playwright local (Chromium `/usr/bin/google-chrome`, pas d’appareil physique) : `/workspace/wow4ever-elite-09/tests/v491-design/elite12_journeys.mjs`, captures dans `/workspace/elite-refonte/captures-etape12/`.

- Accueil → recherche « Hogger » → fiche publiée liée (FR/EN, 1648×928 et 390×844) : OK. La première fiche retenue est souvent la page de zone Forêt d’Elwynn `#r-wanted-hogger` (ancre publiée), pas nécessairement `hogger-448`.
- Recherche → Atlas 491e16 : Gamon `npc:6466`, 3 positions Orgrimmar, bandeau « Source : forever-db (GPL-3.0). », aucun pion inventé (FR desktop+mobile). Gruff Swiftbite `npc:100`, 5 positions (EN desktop+mobile). OK.
- Actualités FR/EN, encyclopédie, leveling, talents, métiers (recettes forge), atlas, armurerie `noindex`, sources et crédits forever-db : OK, pas de débordement horizontal.
- 4 densités (ultra/compact/confort/tv) : OK. Navigation clavier : focus visible 3 px, recherche atteignable en 11 Tab. Contrôle 4K 3840×2160 : pas de débordement.
- Forum lecture : après réglage local `PUBLIC_URL` + SQLite de schéma vide (pas la base de prod), liste `/community/` 200, table, 4 densités, pas de débordement, desktop+mobile. Aucun sujet dans cette instance locale : pas de test de fiche sujet (la lecture de sujet reste couverte par les captures étape 08).

Unitaires étape 12 + positions + 09 + 10 + 11 + thème global + étape 08 : OK (42 + 5 tests forum).

Suites élite-04 / élite-06 et historiques v46/v47/v48 : échecs **déjà connus ou attendus** (non traités comme régressions nouvelles de l’étape 12) :

- v46 : textes d’origine (« Recette : … ») ; `test_rebuild_is_identical` (KeyError).
- v47 : hashes de rebuild ; hreflang / sélecteur de langue ; « à confirmer » ; `wk-header.js?v=42c`.
- v48 : mêmes hooks `42c` / hreflang / wording ; ImportError `test_talents_mm1` (copie runtime `talents-data.json`).
- élite-04 : encore calé sur le jeton `491e07` (`SEARCH_V` réel 491e08 depuis la refonte) ; le test Playwright Gamon signale à tort les 3 pins forever-db comme « invented pins » (ce sont les coordonnées sourcées, comportement voulu depuis l’import 491e16).
- élite-06 : encore calé sur `wk-header.js?v=491e07` / `wk-map.js?v=491e07` (la refonte utilise 491e21).

Aucun test sur téléphone ou tablette physiques (non possédés). Aucun gain de performance non mesuré n’est annoncé ici.

## Sauvegarde

- Branche : `feature/elite-12-validation` (à confirmer au commit).
- Paquet : `/workspace/v491-elite-refonte-nc/`
  - archive `wow4ever-wiki-v491-elite-refonte.tar.gz`
  - SHA-256 `e062f56af7b48c50b748d63d85c15be0bfb9d0a07497200b7dcf1cdd16eb8682`
  - script `update-v491-elite-refonte.sh`
  - LIRE-MOI (commandes curl + contrôles Raveforge 401/301)
- Empreinte wiki complète (11860 fichiers, 6304 HTML) :
  - avec écussons (défaut) `b516f1f3fafab8340b33a0e7655e1b246480c530411fdd798ea6fe3961685015`
  - sans écussons `a04cc318d74a7a31cac6d9cb26ab2e75ad2ed23be4b644ee6a928e76fd0c11d8`
- Dry-run `W491_TEST=1` : sauvegarde vérifiée (gzip -t, liste, témoins accueil 491e16) avant toute bascule ; `current` non basculé. Rollback `W491_TEST=1` testé après bascule simulée sur l’arbre sec : retour à `491e16` / `491e07`. Variante `W491_SANS_ECUSSONS=1` également dry-run OK.
- Scripts aussi copiés dans le dépôt : `deploy/v491-elite-refonte/` (sans l’archive, volontairement absente de git).

Captures d’étape 12 : `/workspace/elite-refonte/captures-etape12/`
Tableau d’écarts : `/workspace/elite-refonte/ecarts-maquettes/tableau-ecarts-etape12.md`
Inventaire écussons : `/workspace/elite-refonte/ecarts-maquettes/ecussons-et-panorama.md`
(copies sous `docs/elite-refonte/` dans le dépôt)

## Blocages

- Mise en ligne **interdite** tant que Mathieu n’a pas donné un nouvel « Oui » explicite (et choisi l’option d’art).
- Droits des écussons/panorama non tranchés.
- `wowkipedia.com` n’a pas répondu depuis cette machine au moment des contrôles (timeout) ; les contrôles Raveforge 401/301 ont bien été observés (2026-12-01, Europe/Paris). Les curl wowkipedia du LIRE-MOI restent à lancer depuis un réseau qui joint le site, après une éventuelle mise en ligne autorisée.
- Forum : pas de test de sujet en étape 12 (instance locale sans sujets). Pas de test sur appareils physiques.

## Prochaine mission

Attendre un nouvel « Oui » explicite de Mathieu pour toute mise en ligne (et pour le choix écussons ou sans écussons). Ne pas uploader l’archive, ne pas lancer `send.py`, ne pas merger `main`.

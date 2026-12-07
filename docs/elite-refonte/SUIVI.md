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
| 03 | En-tête + navigation | **FAIT et validé** par Mathieu (Oui, 1er déc. 2026). |
| 04 | Dashboard / accueil | **FAIT et validé** par Mathieu (Oui, 1er déc. 2026), y compris la retouche d’ergonomie téléphone. |
| 05 | Actualités (sans images, métadonnées à gauche) | **FAIT**, retouche couleurs/affichage 05b — 1er déc. 2026, Europe/Paris. En attente de validation Mathieu. |
| 06 | Encyclopédie / recherche | à faire |
| 07 | Fiches | à faire |
| 08 | Forum | à faire |
| 09 | Guides / outils | à faire |
| 10 | Armurerie — pré-intégration, drapeau **désactivé** | faite (2026-12-01, Europe/Paris) |
| 11 | Optimisation | faite (2026-12-01, Europe/Paris) |
| 12 | Validation / rollback — publication seulement après accord | à faire |

Priorité de style : maquette `01-dashboard.png`. Les chiffres et contenus des maquettes sont fictifs — ne pas les reproduire.

## Décisions en attente (Mathieu)

Voir la section « Écarts » du rapport et `INVENTAIRE.md` § Ressources manquantes :

1. Art d’en-tête panorama Alliance (château) / Horde (temple) — fournir des visuels officiels ou autorisés, ou conserver les portraits nain/tauren existants.
2. Écussons lion Alliance / loup Horde en grands boucliers — fournir ou dessiner en SVG sous validation, ou s’en passer.
3. Logo central médaillon « W » — fournir, adapter le `favicon.svg` existant (livre + étoile, pas un W), ou rester sur le wordmark typographique actuel.
4. Compteurs dashboard : fiches publiées (accueil actuel) **ou** totaux du catalogue de recherche `catalog-v49.json` (plus larges) — jamais les nombres des maquettes.
5. Actualités : **tranché (Oui, décision 4)** — images d’ambiance retirées à l’étape 05 (listes et figures décoratives des pages article).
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

- 2026-12-01, Europe/Paris — Étape 04 : accueil transformé en tableau de bord (trois colonnes 27/46/27, panneaux `.wk-ds-box`). Compteurs réels décision 2C (fiches publiées + totaux catalogue, libellés distincts ; Métiers = 28 fiches, pas les 4 011 recettes). Actualités en lignes compactes sans image, métadonnées à gauche, sources cliquables (libellé = nom d’hôte, titre complet en `title`). Outils existants seulement (Atlas, talents, leveling). Événements et état des services masqués (pas de source vérifiable). Espace personnel anonyme = connexion Discord `/account/`, pas de faux profil. Données générées au build par `pipeline/scripts/build-elite04-dashboard.py` (JSON `wiki/assets/dashboard/dashboard-491e09.json`). CSS/JS dashboard chargés seulement sur les trois accueil, jeton `491e09` (en-tête/DS restent `491e08`, pas de bump des 6 300 HTML). SEO title/description/canonical/hreflang inchangés. CSP inchangée. Pas de déploiement, `main` intact.

## Captures étape 04

`/workspace/elite-refonte/captures-etape04/` : `accueil-{1648x928,1440x900,768x1024,390x844,3840x2160}.png`, `accueil-en-1648x928.png`, `accueil-1648x928-zoom200.png`, `header-1648x928.png`, `accueil-recherche-gamon-1648x928.png`, `actualites-recherche-gamon-1648x928.png`, `comparaison-1648-maquette.png`, `comparaison-390-maquette.png`, `perf-avant.json`, `perf-apres.json`, `rapport-etape04.json`.

## Performance accueil FR (mesurée localement, 1648×928)

| | Avant (portail étape 03) | Après (dashboard étape 04) |
|---|---|---|
| HTML | 59 800 octets | 30 674 octets (transfert 30 974) |
| Poids total des réponses | 696 019 octets (22 requêtes) | 553 392 octets (20 requêtes) |
| dont images | 356 284 | 229 644 (plus de vignettes d’accueil ; reste l’art d’en-tête) |
| FCP approx. | 196 ms | 88 ms |
| LCP approx. | non observé (hook absent) | 124 ms |

Pas d’annonce de gain LCP avant/après : le LCP n’avait pas été hooké sur la mesure « avant ». Les poids HTML et total sont des mesures effectives.

## Écarts graphiques (étape 04, hors données)

- Le h1 conserve le texte SEO existant, plus long que le titre de la maquette.
- Le sélecteur de densité et la note sur fiches/catalogue occupent un espace absent de la maquette.
- Les tuiles affichent deux dénombrements (2C), donc plus de texte que les gros chiffres uniques de la maquette.
- Libellés des sources = noms d’hôte (lisibilité) ; le titre officiel de la source est dans l’attribut `title`.
- Événements et « état des services » absents (aucune source vérifiable), contrairement à la maquette.
- Espace personnel : CTA de connexion réelle, pas le faux profil de la maquette.
- Tableau plafonné à 88rem : à 4K il reste centré, le mode TV agrandit typo et espacements sans étirer en pleine largeur.
- Tuiles en 1 colonne sous 480 px (lisibilité des compteurs), 2 colonnes vers 768, 3 colonnes en desktop.
- Déplacement des widgets : masquage et réordonnancement dans la même colonne (registre `localStorage`) ; pas de glisser-déposer inter-colonnes.
- Favoris encyclopédie : pas d’API publique ; mention honnête que suivis/favoris de discussions sont sur le forum après connexion.
- Armurerie : bouton désactivé « non disponible », pas de lien mort.
- Les écussons d’en-tête restent inspirés de Warcraft, non officiels (droits à vérifier avant production).
- Index actualités : les images restent (retrait prévu à l’étape 05).

- 2026-12-01, Europe/Paris — Retouche mobile de l’accueil (étape 04, pas l’étape 05). Demandée par Mathieu (usage Android, téléphone). Recherche pleine largeur (≥ 44 px, texte 16 px) tout en haut ; ordre pouce : recherche, catégories, actus, outils, accès rapides, puis espace perso ; tuiles 2 colonnes et compteurs courts (`data-short`) ; actus en catégorie+date puis titre ; sections secondaires repliables (details accessibles via bouton, JS uniquement sous 800 px) ; en-tête compact (56–58 px) avec « WOWKIPEDIA » entier (logo W masqué seulement sous 370 px pour éviter le chevauchement avec FR/EN) ; bouton « Haut de page » ; safe-area ; pas de survol requis. Toutes les règles sont dans `@media (max-width: 800px)` / `370px`. Contrôle pixel à pixel : accueil desktop 1648×928 et 1440×900 **identiques** aux captures de l’étape 04. Jeton dashboard `491e10`. SEO/CSP inchangés. Pas de déploiement.

## Captures mobile

`/workspace/elite-refonte/captures-mobile/` : `avant-360x800.png`, `avant-390x844.png` (état étape 04), `apres-360x800.png`, `apres-390x844.png`, `apres-412x915.png`, `apres-768x1024.png`, `apres-390x844-zoom200.png`, `apres-360-header.png`, `apres-390-header.png`, `apres-390-actus.png`, `apres-390-haut-de-page.png`, `apres-390-recherche-gamon.png`, `controle-desktop-1648x928.png`, `controle-desktop-1440x900.png` (identiques aux captures étape 04), `rapport-mobile.json`.

- 2026-12-01, Europe/Paris — Étape 05 : index FR `/fr/actualites/` et EN `/en/news/` (et uniquement ces listes d’actus — l’accueil était déjà en lignes compactes à l’étape 04, non retouché). Cartes illustrées remplacées par des bandeaux `.wk-ds-news` : catégorie colorée, date de publication, sources cliquables (lien source et lien article distincts, `rel="noopener noreferrer"`, accessibles au clavier), dates originales des sources quand elles figurent dans la page (« publié le » / « published »), métadonnées inconnues masquées. Aucune illustration ni miniature dans la liste. 40 figures décoratives `v39-figure` (alt « illustration d’ambiance — ne constitue pas une source ») retirées des pages article ; en-tête, logo, icônes, rail encyclopédie conservés ; aucun schéma ou carte informatif n’était présent dans ces mains. Jeton `wk-news.css?v=491e11` uniquement sur les deux index (pas de bump des 6 300 HTML). Onglets existants Aperçu / Articles / Fiches conservés. SEO title/description/canonical/hreflang inchangés ; pas de JSON-LD inventé (il n’y en avait pas sur l’index). CSP inchangée. Pas de déploiement, `main` intact.

Écart déjà signalé 21 dossiers / 18 slugs dans l’HTML / tuile 16 : 21 dossiers par langue, dont 1 page fusionnée (redirection) volontairement omise (`podcast-wow-forever-la-technique` / `wow-forever-podcast-all-about-tech`). Liste désormais de **20 articles réels**, ordre chrono décroissant. Les 2 guides (démarrage / retour) manquaient de la liste visible ; Discord et podcast officiels n’apparaissaient que dans le pied de page — tous les quatre sont maintenant dans la liste, avec leurs dates de publication d’article. Les dates déjà affichées sur les anciennes cartes `v2-card` (15 par langue) sont figées dans `wiki/assets/dashboard/news-index-card-dates.json` pour ne pas retomber sur une date de « Mis à jour » lors d’un rebuild. L’onglet Fiches (3 pages, groupement déjà présent sur l’index, pas un Type inventé) est conservé.

## Captures étape 05

`/workspace/elite-refonte/captures-etape05/` : `avant-actualites-{1648x928,1440x900,768x1024,390x844,360x800,3840x2160}.png`, `avant-news-en-1648x928.png`, `avant-article-sanctions-1648x928.png`, `apres-actualites-{1648x928,1440x900,768x1024,390x844,360x800,3840x2160}.png`, `apres-news-en-1648x928.png`, `apres-article-sanctions-1648x928.png`, `apres-actualites-recherche-gamon-1648x928.png`, `comparaison-1648-maquette04.png`, `perf-avant.json`, `perf-apres.json`, `rapport-etape05.json`.

## Performance index actualités FR (mesurée localement, 1648×928)

| | Avant (cartes illustrées) | Après (bandeaux compactes, 20 articles) |
|---|---|---|
| HTML | 38 619 octets (transfert 38 919) | 45 590 octets (transfert 45 890) — liste plus complète |
| Poids total des réponses | 624 178 octets (25 requêtes) | 559 690 octets (18 requêtes) |
| dont images | 305 624 | 229 644 (plus de vignettes de liste ; reste l’art d’en-tête) |
| FCP approx. | 160 ms | 96 ms |
| LCP approx. | 184 ms | 96 ms |

Mesures locales ; le HTML grossit parce que 20 articles sont désormais listés avec résumé et sources. Le poids total baisse grâce au retrait des miniatures.

## Écarts graphiques (étape 05, hors données)

- La maquette `04-actualites.png` a une barre latérale de catégories, un menu « Toutes les catégories » et une pagination fictive : non reproduits (données et IA de navigation inventées). Le rail encyclopédie existant (`.v39-side.wk-ency`) est conservé.
- Libellés des sources = noms d’hôte ; le titre officiel de la source est dans l’attribut `title`. La date originale de la source, quand elle est connue, est affichée sous le nom d’hôte (libellé long « Date originale de la source » uniquement en `title`, pour éviter un retour à la ligne cassé dans la colonne de 12 rem).
- Catégories : on réutilise le kicker déjà présent sur l’article (souvent « Actualités »), coloré via `.wk-ds-cat` ; pas de taxonomie inventée (Correctif/Guide seulement quand le kicker ou le type l’indique déjà).
- Mobile (≤ 800 px, contrôle à 390 et 360) : catégorie + date sur une ligne, titre et résumé dessous, sources en dessous, cibles ≥ 44 px, texte ≥ 15 px. Le rail Encyclopédie reste au-dessus du contenu (structure historique, hors étape 06).
- Pages article : le retrait des figures décoratives laisse le bandeau de titre sans illustration d’ambiance ; le reste de la fiche (sommaire, sources, texte) est intact.

- 2026-12-01, Europe/Paris — Retouche étape 05 (pas l’étape 06), demandée par Mathieu après les captures 05 : « adapter les couleurs comme sur la maquette et corriger l’affichage ». Pages actualités (et accueil, mêmes jetons `--wk-elite-*` seulement) : fond `#07131f`, panneaux `#0b1c2a`, bordure dorée fine `#b99742`, texte ivoire `#eeeae2`, liens `#69b9ef`. Pastilles de catégorie remplies, couleurs distinctes attribuées uniquement aux libellés réels (Actualités = or, Bien débuter = vert, Communauté = violet ; palette déterministe pour tout autre libellé réel, aucune catégorie inventée). Les jetons historiques `--wk-bg` `#0D1117` / `--wk-gold` `#D4AF67` / `--wk-blue` du reste du site ne sont pas modifiés. Affichage : rail Encyclopédie remis en colonne gauche (il était tombé dans `.v39-main` après le rewrite 05, ce qui laissait un trou de 250 px et le rail en bas de page) ; bouton mobile ramené à 44 px (il mesurait 140 px à cause d’un `flex-basis` horizontal appliqué en colonne) ; libellé FR du bouton corrigé « Encyclopédie » ; lignes desktop en 3 colonnes Catégorie | Date et source | Titre et résumé, plus compactes (≈ 114 px au lieu de ≈ 171). SEO, CSP, données et listes sans image inchangés. Jeton `wk-news.css?v=491e12` (index actu), `wk-dashboard.css?v=491e11` (trois accueil, JS inchangé `491e10`).

## Captures étape 05b

`/workspace/elite-refonte/captures-etape05b/` : `avant-` / `apres-` pour accueil 1648 et 390, actualités FR 1648 / 390 / 360 / 768 / 1440 / 4K, news EN 1648 et 390, recherche Gamon, `comparaison-1648-maquette04.png`, `comparaison-1648-maquette01-accueil.png`, `comparaison-avant-apres-actualites-1648.png`, `comparaison-avant-apres-actualites-390.png`, `comparaison-avant-apres-accueil-1648.png`, `rapport-etape05b.json`.

## Écarts restants (hors données fictives des maquettes)

- La maquette 04 a une barre de catégories (Mises à jour, Correctifs, Événements…), un menu « Toutes les catégories » et une pagination : non reproduits, ces taxonomies et pages n’existent pas sur le site. Le rail encyclopédie existant est conservé, désormais correctement placé à gauche.
- La plupart des articles ont le kicker réel « Actualités », donc la pastille est or ; seules « Bien débuter » (vert) et « Communauté » (violet) se distinguent — c’est honnête, pas un défaut de palette.
- L’en-tête réel (panorama, écussons et logo fournis par Mathieu) n’est pas le bandeau minimal de la maquette 04.
- L’accueil n’affiche pas les modules fictifs de la maquette 01 (événements en cours, état des services, faux profil, compteurs maquette). Les lignes d’actus de l’accueil restent des séparateurs dans le panneau, pas des cartes individuelles dorées comme l’index.
- Les écussons d’en-tête restent inspirés de Warcraft, non officiels (droits à vérifier avant production).

- 2026-12-01, Europe/Paris — Étape 06 : Encyclopédie / recherche (listes et accueil de catégories seulement ; les fiches détaillées restent pour l’étape 07). Fond `#07131f`, panneaux `#0b1c2a`, bordure dorée fine, texte ivoire, jetons `--wk-elite-*` et classes `.wk-ds-*`. Index FR/EN concernés : encyclopédie, le jeu, wiki A–Z, zones (y compris liste-des-zones / zone-list), donjons-raids, créatures, objets, quêtes, métiers, classes, races, guides, glossaire, JcJ. Cartes et lignes converties en tableaux `.wk-ds-table` dans un wrapper `.wk-table-wrap` (défilement horizontal du tableau seulement, pas de débordement de page). Images d’ambiance retirées des mains de liste. Filtre existant `[data-wk-ency-filter]` réutilisé (champs ≥ 44 px, texte 16 px), y compris sur le wiki A–Z et Le jeu ; le formulaire est toujours dans `<main>` (un premier passage l’avait placé après l’en-tête du site sur 4 pages, corrigé). Rail Encyclopédie : bouton mobile compact 44 px, libellé FR « Encyclopédie », il ne pousse plus le contenu. Overlay de recherche existant conservé : icônes fonctionnelles seulement (plus de vignettes décoratives), localisation affichée si `zone`/`location` est connue, utilité seulement si le catalogue la fournit (ce n’est pas le cas aujourd’hui — rien n’est inventé). Couleurs de rareté Warcraft historiques préparées en CSS (`Poor`…`Heirloom`, Rare/Epic légèrement relevés pour l’AA) : les index de catégorie n’ont pas de qualité par objet, donc pas appliquées ici (étape 07). CSS partagé `wk-ency.css?v=491e13` (lien sur les index + injection depuis `wk-header.js` pour l’overlay). Chrome élite limité à `body.wk-elite-ency` pour ne pas retoucher les fiches. SEO/CSP/routes/données inchangés. Pas de déploiement, `main` intact.

## Captures étape 06

`/workspace/elite-refonte/captures-etape06/` : `avant-` / `apres-` pour encyclopédie 360/390/412/768/1440/1648/4K, zones et objets 1648 et 390, le-jeu 1648 et 390, encyclopedia EN 1648, liste-des-zones 1648 et 390, wiki 1648 et 390, recherche Gamon et Durotar, zoom 200 %, tables zones/objets, `comparaison-encyclopedie-1648.png`, `comparaison-encyclopedie-390.png`, `comparaison-zones-1648.png`, `comparaison-zones-390.png`, `comparaison-objets-1648.png`, `comparaison-le-jeu-1648.png`, `comparaison-maquette02-encyclopedie-1648.png`, `perf-avant.json`, `perf-apres.json`, `rapport-etape06.json`.

## Performance (mesurée localement, 1648×928)

| Page | | Avant | Après |
|---|---|---|---|
| Encyclopédie | HTML | 48 611 o | 48 683 o |
|  | Poids total | 558 190 o (17 req.) | 571 017 o (18 req.) — + `wk-ency.css` |
|  | LCP approx. | 124 ms | 84 ms |
| Zones | HTML | 39 159 o | 45 565 o (tableaux plus verbeux) |
|  | Poids total | 575 544 o (18 req.) | 567 899 o (18 req.) |
|  | dont images | 256 450 o | 229 644 o (plus d’illustration d’ambiance) |
|  | LCP approx. | 136 ms | 116 ms |
| Objets | HTML | 27 100 o | 22 693 o |
|  | Poids total | 598 998 o (20 req.) | 545 027 o (18 req.) |
|  | dont images | 291 963 o | 229 644 o |
|  | LCP approx. | 92 ms | 116 ms |

Mesures locales. Le poids baisse sur Zones et Objets grâce au retrait des images décoratives ; l’accueil Encyclopédie grossit légèrement du fait de la feuille `wk-ency.css`. Les LCP restent du même ordre ; pas d’annonce de gain.

## Écarts graphiques (étape 06, hors données)

- La maquette `02-site-global.png` est un collage (fiches objet/zone/quête, talents, recettes, etc.) : ces fiches détaillées sont l’étape 07, non retouchées. Le panneau « Encyclopédie (liste compacte) » de la maquette montre un tableau d’objets avec rareté, iLvl et niveau — données absentes des index de catégorie, donc non affichées.
- L’en-tête réel (panorama et écussons fournis par Mathieu) n’est pas le bandeau minimal de la maquette.
- Les pastilles de compteur des groupes (Races, Classes…) restent des badges discrets ; les couleurs fonctionnelles remplies de l’accueil s’appliquent aux kickers d’actus, pas à une taxonomie inventée sur ces listes.
- Couleurs de rareté prêtes en CSS mais sans markup de qualité sur les index.
- Utilité dans les suggestions de recherche : non affichée, le catalogue actuel ne fournit pas ce champ.
- Les écussons d’en-tête restent inspirés de Warcraft, non officiels (droits à vérifier avant production).

- 2026-12-01, Europe/Paris — Étape 07 : fiches encyclopédiques détaillées. Chrome élite (`#07131f` / `#0b1c2a` / bordure dorée / texte ivoire) appliqué à tous les gabarits de fiches existants (objets, créatures, quêtes, zones, donjons/raids, métiers, classes, races, guides, glossaire, JcJ, articles) via une feuille partagée `wk-fiche.css?v=491e14` injectée par `wk-header.js` et le sélecteur déjà présent `.v39-layout.is-entry`. Aucune des ~6 264 fiches HTML n’a été réécrite (pas de bump de jeton sur `wk-design.css`, SEO/CSP/routes/données inchangés). Métadonnées (`.wk-panel-glance`) à gauche en desktop, en tête repliable au clavier/tactile sur mobile (ouvertes par défaut). Tableaux enveloppés à l’exécution (`.wk-table-wrap`). Relations, cartes, tables de butin et icônes fonctionnelles (`icone-jeu`, `.wk-sheet-ico`, tuiles `assets/carte`) conservées. Images d’ambiance et `art-ar*` masquées en CSS (le HTML et donc les données restent). Doublon « En résumé » du rail masqué quand les données clés sont déjà dans la colonne (mêmes champs, pas une suppression de donnée). Couleurs de rareté Warcraft historiques, Rare/Épique/Légendaire/Inhabituel légèrement relevés pour l’AA sur `#0b1c2a`. Infobulles de taux (ex. « Classic · observé ») accessibles au clic, au focus et au tactile (`data-wk-tip`), plus seulement au survol. Le moteur de butin existant (`wk-loot.mjs`) n’invente aucun taux ni zéro. Pas d’arbre de talents sur les fiches de classe (hors périmètre / étape 09). Pas de déploiement, `main` intact.

## Captures étape 07

`/workspace/elite-refonte/captures-etape07/` : `avant-` / `apres-` pour objet (médaille) 360/390/412/768/1440/1648/4K, zone Durotar 390/768/1440/1648, quête démoniste, métier forge, créature Anacondra, classe paladin, item EN, tooltip, zoom 200 %, données clés repliées, obtention mobile, carte Durotar, `comparaison-objet-1648.png`, `comparaison-objet-390.png`, `comparaison-zone-1648.png`, `comparaison-quete-1648.png`, `comparaison-maquette02-objet-1648.png`, `comparaison-maquette02-zone-1648.png`, `perf-avant.json`, `perf-apres.json`, `rapport-etape07.json`.

## Performance (mesurée localement, 1648×928)

| Page | | Avant | Après |
|---|---|---|---|
| Objet (Médaillon) | HTML | 20 783 o | 20 783 o (inchangé) |
|  | Poids total | 589 521 o (21 req.) | 607 942 o (23 req.) — + `wk-fiche.css` |
|  | LCP approx. | 108 ms | 160 ms |
| Zone (Durotar) | HTML | 121 714 o | 121 714 o |
|  | Poids total | 928 313 o (33 req.) | 1 036 538 o (35 req.) |
|  | LCP approx. | 172 ms | 160 ms |
| Quête (Démoniste) | HTML | 40 854 o | 40 854 o |
|  | Poids total | 602 887 o (19 req.) | 620 873 o (20 req.) |
|  | LCP approx. | 120 ms | 184 ms |

Mesures locales. Le HTML des fiches est identique. Le poids total monte légèrement à cause de la feuille partagée. Les LCP restent du même ordre ; pas d’annonce de gain. Les clés visibles, relations, coordonnées et le fichier de butin (1 ligne, taux observé « ≈ 16,7 % », libellé Classic) sont identiques avant/après.

## Écarts graphiques (étape 07, hors données)

- La maquette `02-site-global.png` montre des fiches objet/zone/quête/talents/recettes très denses (châsses, set, arbre de talents interactif, UI de recette). On n’invente rien de tout cela : l’iLvl et les stats sont affichés quand ils existent déjà (ex. Médaillon : niveau d’objet 68, +13 Endurance · +9 Force) ; pas d’arbre de talents sur la fiche Paladin (cette fonction, si elle existe, relève des outils / étape 09) ; les recettes restent la liste sourcée avec icônes de jeu, pas l’écran de craft de la maquette.
- L’icône d’objet de la maquette est une illustration d’item ; sur cette fiche le gabarit expose un carré de rareté (`.wk-sheet-ico`) et, quand elle est présente, l’icône de jeu. Pas d’image générée.
- L’en-tête réel (panorama et écussons fournis par Mathieu) n’est pas le bandeau minimal de la maquette. Écussons toujours non officiels.
- Images d’ambiance masquées par CSS, toujours présentes dans le HTML (aucun contenu vérifié effacé).

## Captures étape 08

Dossier : `/workspace/elite-refonte/captures-etape08/`
(2026-12-01, Europe/Paris)

- `forum-1648x928.png`, `forum-1440x900.png`, `forum-768x1024.png`, `forum-390x844.png`, `forum-3840x2160.png` (contrôle 4K)
- Densités : `forum-1648x928-density-{ultra,compact,confort,tv}.png`
- Sujet : `forum-sujet-1648x928.png`, `forum-sujet-390x844.png`
- Sujet de capture : « Question sur Forever » (même intitulé que les tests existants, base locale temporaire — pas les personnages / compteurs de la maquette)

## Étape 08 — Forum (2026-12-01, Europe/Paris)

Branche `feature/elite-08-forum` depuis `feature/elite-refonte-v2` @ 86c0262cf. **Pas de déploiement**, `main` intact.

Style élite appliqué aux fonctions déjà présentes : navigation latérale des salons (catégories réelles initiées par `init-db`), onglets Toutes / suivies / favoris / cockpit, recherche et filtre de salon, tableau Sujet / Messages / Dernier message, charte RP, ouverture de discussion, pages sujet existantes. 4 densités (`wk-density.js`, `data-wk-density`), mobile first (tableau empilé sous 48rem, grille 2 colonnes à 64rem), cibles 44 px, jetons `--wk-elite-*`, feuille `community/static/wk-forum.css?v=491e17`. Compteurs de salons = nombre réel de sujets non masqués (0 si vide). Dernier message = dernier post visible (auteur + date), déjà en base.

### Périmètre manquant (rien inventé)

- Pas de colonne **Vues** : le schéma n’a pas de compteur de vues.
- Libellé **Messages** (compte des posts existant) plutôt que « Réponses » (posts − 1), pour ne pas changer le sens des données.
- Pas de colonne droite « Raccourcis / Discussions populaires » de la maquette 03, ni « Vu récemment », ni « Créer un guide » (guide = étape 09).
- Pas d’interface EN du forum (les gabarits communauté sont uniquement en FR).
- Écussons / panorama élite toujours **non appliqués** sur `body.community` (droits à vérifier, même réserve qu’à l’étape 03).
- Le bas de la maquette 03 (générateur de leveling) est l’étape 09, non traité ici.

### Écarts graphiques (hors données)

- La maquette montre un bandeau WOWKIPEDIA officiel et des écussons ; le forum garde l’en-tête wiki actuel sans art élite.
- Les catégories de la maquette (Général, Jeu & Gameplay, etc.) et leurs volumes (842, 18 430 vues…) sont fictifs : on affiche les salons réels (L’auberge, Classes et progression, Donjons et raids, Le wiki).
- Pas de badges de type Guide/Patch colorés inventés ; le salon déjà stocké est indiqué en texte.

### Tests

- `tests/v491-design/test_refonte_etape08.py` (5 cas) + `test_forum_uses_wiki_v2_design` mis à jour pour les URLs versionnées.
- Parcours communauté existants ciblés (discussion, permissions, pagination, XSS) toujours OK.
- Playwright : 5 largeurs sans débordement horizontal, 4 densités, page sujet desktop + mobile. Rapport : `captures-etape08/report.json`.

Pas de dépendance nouvelle, CSP inchangé (`script-src 'self'`), `wk-density.js` ajouté à la liste blanche des fichiers wiki servis par l’app communauté (sinon 404).

## Étape 09 — Guides / outils (2026-12-01, Europe/Paris)

Branche `feature/elite-09-guides` depuis `feature/elite-08-forum` @ 7f29b4689. **Pas de déploiement**, `main` intact.

Thème Forever (`--wk-elite-*`) appliqué aux outils **existants** : générateur de leveling, simulateur de talents, calculateur de composants des pages recettes, Atlas mondial et cartes de zone. Feuille partagée `wiki/wk-tools.css?v=491e18` (pas de CSS dupliqué par outil). 4 densités et `.wk-ds-shell` sur les pages dédiées (FR/EN) ; le calculateur de métiers injecte aussi `wk-elite-shell.js` sur les pages recettes. Les cartes de zone reçoivent le chrome élite via `wk-map.js` (jeton `491e18`). Aucune fonction ajoutée (faction/race/classe/spé/métiers/niveaux déjà présents). Voile et « aucun pion inventé » de l’Atlas conservés. Règles `is-focus` / `--wk-atlas-zoom` préparées pour rester compatibles avec les positions 491e16, sans importer les données positions sur cette branche.

### Périmètre / écarts

- La maquette 03 bas (générateur leveling « Créer un guide », compteurs fictifs) n’est pas reproduite : l’outil réel conserve ses libellés et ses données sourcées.
- Densité pas encore sur toutes les fiches de zone (seulement le chrome de la carte) : couverture complète au passage thème global.
- Écussons : toujours non étendus au-delà de l’en-tête wiki déjà en place (droits à vérifier).

### Tests et captures

- `tests/v491-design/test_refonte_etape09.py` (6 cas) OK.
- Playwright OK (leveling, talents, atlas, recettes-forge, Durotar ; 1648 et 390 ; 4 densités leveling). Fond mesuré `rgb(7, 19, 31)`. Dossier : `/workspace/elite-refonte/captures-etape09/`.
- Les échecs historiques des suites v46/v47/v48 (`wk-header.js?v=42c`, hashes de rebuild, textes d’origine) sont déjà présents sur `feature/elite-08-forum` : non introduits ici.


## Thème global (2026-12-01, Europe/Paris)

Branche `feature/elite-theme-global` depuis `feature/elite-09-guides` @ 68d9932fe. **Pas de déploiement**, `main` intact.

Couverture via composants partagés : `wk-header.js?v=491e19` charge `wk-elite-shell.js`, qui pose `.wk-ds-shell` + 4 densités sur `#main-content` / `#main` et injecte `wk-theme-global.css?v=491e19` (fond `--wk-elite-bg`, césure des URL longues). Pas de CSS dupliqué par type de page. Catalogue de recherche (`SEARCH_V=491e08`), Atlas (`VER=491e07`, tuiles inchangées) et logique de positions non modifiés. Écussons toujours absents de `body.community` (droits à vérifier).

### Tableau de couverture (réel)

| Type | FR | EN | Thème élite | Note |
|---|---|---|---|---|
| Accueil | oui | oui | oui | déjà coquille depuis l’étape 04 |
| Actualités (index + fiches) | oui | oui | oui | densité ajoutée sur le `main` |
| Encyclopédie | oui | oui | oui | |
| Wiki A–Z | oui | oui | oui | |
| Le jeu | oui | oui | oui | |
| Zones (index + fiches) | oui | oui | oui | chrome carte = étape 09 ; densité désormais sur les fiches |
| Donjons / raids | oui | oui | oui | |
| Créatures | oui | oui | oui | |
| Métiers (index, recettes) | oui | oui | oui | calculateur : étape 09 |
| Objets | oui | oui | oui | |
| Quêtes | oui | oui | oui | |
| JcJ | oui | oui | oui | |
| Classes | oui | oui | oui | |
| Races | oui | oui | oui | |
| Guides | oui | oui | oui | |
| Atlas mondial | oui | oui | oui | étape 09 |
| Outils leveling / talents | oui | oui | oui | étape 09 |
| Glossaire | oui | oui | oui | |
| Recherche (overlay header) | oui | oui | oui | fonctions inchangées |
| Sources et licences | oui | oui | oui | débordement mobile 390 px corrigé (césure) |
| Design system (page de test, noindex) | oui | n/a | oui | hors navigation ; CSS global ajouté |
| Forum | oui | non | oui / partiel | UI communauté FR seulement (écart déjà documenté à l’étape 08) |
| Compte, confidentialité, notifications, modération, composition, sujets, erreurs | oui | non | oui | héritage `base.html` + shell ; pas de captures visuelles de chaque écran |
| 404 | non | non | non | aucune page 404 dans le dépôt ; non inventée ; la 404 serveur reste non stylée |
| Mentions légales hors /privacy/ et sources | n/a | n/a | — | pas d’autre page légale autonome |
| Écussons header | partiel | partiel | partiel | inchangés, pas étendus au forum ; droits à vérifier |

### Poids

`wk-theme-global.css` ≈ 0,8 ko ; `wk-elite-shell.js` ≈ 2,4 ko (déjà à l’étape 09). Jeton header 491e19 uniquement (design 491e08, SEARCH 491e08, Atlas VER 491e07).

### Écarts honnêtes qui restent

- Pas de 404 thématisée.
- Espace communauté sans interface EN.
- Données positions forever-db 491e16 non présentes sur cette branche (la prod actuelle les porte ; CSS `is-focus` déjà préparé à l’étape 09).
- Instantanés `pipeline/data/internal/head-html` non mis à jour (archives internes, pas des pages publiées).
- Suites historiques v46/v47/v48 (jeton `42c`, hashes) toujours en échec, déjà sur elite-08.
- Droits des écussons toujours à vérifier ; pas de déploiement de la refonte.

Captures avant/après : `/workspace/elite-refonte/captures-theme-global/{avant,apres}/`.



## Étape 10 — Armurerie, pré-intégration (2026-12-01, Europe/Paris)

Branche `feature/elite-10-armurerie` depuis `feature/elite-theme-global` @ b52a1e01c. **Pas de déploiement**, `main` intact. Positions forever-db déjà en production (paquet séparé) : rien à redéployer.

Drapeau `wiki/wk-armory-flag.json` (`enabled: false` par défaut). Cœur `wk-armory-core.mjs` : adaptateur indépendant du fournisseur, modèles personnage/équipement vides, cache mémoire, consentement / dissociation / suppression locale. Aucune adresse d’API, aucun mot de passe Blizzard, aucune donnée de personnage d’exemple, aucune migration SQL. Un `provider` devra être injecté plus tard ; même si `enabled` passe à `true` sans provider, l’adaptateur répond `no-provider` et n’effectue aucun appel réseau.

Pages FR `/fr/guides/armurerie/` et EN `/en/guides/armory/` : thème élite, 4 densités, états vides et boutons désactivés, `noindex,nofollow`. Absentes du sitemap, de `robots.txt` (inchangé), de l’index des guides et de la navigation. L’accueil conserve le bouton désactivé « Armurerie (non disponible) » / « Armory (not available) », sans lien. Le tableau de bord fonctionne sans API Armurerie. CSP/SEO des pages existantes inchangés.

### Tests et captures

- `tests/v491-design/test_refonte_etape10.py` (7 cas) OK.
- Suites étapes 04, 09 et thème global : OK (30 tests au total avec l’étape 10).
- Playwright OK (accueil + armurerie FR/EN ; 1648, 1440, 768, 390 ; densités ; contrôle 360 et 4K, sans débordement ; fond `rgb(7, 19, 31)` ; aucun requête vers un hôte Blizzard). Dossier : `/workspace/elite-refonte/captures-etape10/`.



## Étape 11 — Optimisation (2026-12-01, Europe/Paris)

Branche `feature/elite-11-optimisation` depuis `feature/elite-10-armurerie` @ 7c64b6ba3. **Pas de déploiement**, `main` intact. Compatibilité Atlas / positions : `VER=491e07`, `SEARCH_V=491e08`, pas de données 491e16 sur cette branche (la prod les porte déjà). CSP, sitemap et robots inchangés.

### Changements

- `wk-ency.css` et `wk-fiche.css` ne sont plus injectés sur toutes les pages : encyclopédie seulement si `body.wk-elite-ency`, fiches si `.v39-layout.is-entry` / `wk-elite-fiche` / `wk-loot`. La recherche, les raretés, `.wk-table-wrap` et le bouton du rail (44 px) sont dans `wk-design.css` (plus de doublon obligatoire).
- Panorama décoratif : plus de `preload`, `fetchpriority=low` (l’art n’est pas retiré).
- Réservation de 65,6 px pour le sélecteur de densité (anti-CLS quand le CSS est déjà là).
- `prefers-reduced-motion` généralisé (design + outils, atlas, cartes, armurerie, forum).
- Jetons de cache : header et design `491e21` ; Atlas data `VER` inchangé.

### Mesures locales (Playwright, 1648×928, `cache-control: no-store`)

Bytes = `encodedBodySize`. LCP/CLS = PerformanceObserver, machine locale : comparables uniquement dans ces conditions, **pas des chiffres de production**.

| Page | Requêtes avant → après | CSS (o) | Total (o) | LCP ms avant → après | CLS avant → après |
|---|---|---|---|---|---|
| Accueil FR | 24 → 22 | 222 780 → 200 593 | 577 863 → 555 881 | 236 → 180 | 0 → 0,074 |
| Actualités FR | 23 → 21 | 213 295 → 191 108 | 556 970 → 534 988 | 96 → 116 | 0,028 → 0,054 |
| Encyclopédie FR | 22 → 21 | 203 455 → 191 116 | 547 130 → 534 996 | 112 → 96 | 0,054 → 0,054 |
| Fiche créature | 42 → 41 | 219 691 → 211 738 | 951 615 → 943 867 | 92 → 96 | 0,028 → 0,001* |
| Fiche zone | 39 → 38 | 215 036 → 207 083 | 927 399 → 919 651 | 224 → 284 | 0,512 → 0,414* |
| Atlas FR | 42 → 41 | 220 977 → 213 155 | 840 130 → 832 513 | 120 → 176 | 0,055 → 0,054 |
| Leveling FR | 28 → 27 | 218 083 → 210 200 | 735 020 → 727 342 | 132 → 112 | 0,055 → 0,054 |
| Armurerie FR | 26 → 24 | 206 109 → 184 055 | 558 779 → 536 930 | 92 → 64 | 0,058 → 0 |
| Sources FR | 22 → 20 | 203 455 → 181 268 | 547 130 → 525 148 | 128 → 124 | 0,188 → 0,143 |

\* Le CLS des fiches avec carte varie d’une mesure à l’autre en local (premier chargement sans cache) : une passe zone est descendue à 0,032, une autre à 0,414. Aucun gain CLS n’est annoncé comme acquis. Économie stable : **−2 requêtes** et **≈ −22 Ko de CSS** sur accueil / actualités / armurerie / sources ; **−1 requête** et **≈ −8 à −12 Ko de CSS** sur fiches, atlas, leveling, encyclopédie. Images inchangées (230 Ko sur les pages simples, dont le panorama). L’index de recherche (2,8 Mo) reste chargé seulement à l’intention, pas au premier écran.

### Écarts restants

- Images d’en-tête `.wk-heroes` (HTML, ensuite masquées par JS) peuvent encore être demandées avant le script.
- CLS résiduel possible sur les fiches carte / sources au premier chargement.
- Droits des écussons toujours à vérifier ; refonte non déployée.

Captures : `/workspace/elite-refonte/captures-etape11/avant/` et `/workspace/elite-refonte/captures-etape11/apres/` (`perf.json`, pages 1648×928, recherche Hogger).

## Étape 12 — VALIDER (2026-12-01, Europe/Paris)

Autorisation : Mathieu « Oui » (t510u). Branche `feature/elite-12-validation` (`1d255cc35`) sur elite-11. **Pas de mise en ligne**, pas de merge `main`.

- Greffe positions forever-db 491e16 (hooks header/catalogue/atlas, sources FR/EN, données déjà identiques à la prod). Drapeau `ELITE_HEADER_ART` (défaut true).
- Tableau d’écarts : `docs/elite-refonte/tableau-ecarts-etape12.md` (et `/workspace/elite-refonte/ecarts-maquettes/`).
- Parcours Playwright FR/EN desktop+mobile dans `/workspace/elite-refonte/captures-etape12/` (recherche→Atlas Gamon 3 points / Swiftbite 5 points, forever-db). Forum lecture OK sur instance locale vide.
- Paquet : `/workspace/v491-elite-refonte-nc/wow4ever-wiki-v491-elite-refonte.tar.gz` SHA-256 `e062f56af7b48c50b748d63d85c15be0bfb9d0a07497200b7dcf1cdd16eb8682`. Dry-run `W491_TEST=1` + rollback dry-run + option `W491_SANS_ECUSSONS=1`. **Non uploadé, non envoyé.**
- La mise en ligne exige un nouvel « Oui » explicite, y compris le choix d’art.

## Étape 13 — KOA-23 (2026-12-01, Europe/Paris)
Branche `feature/elite-13-nav` depuis elite-12 @ bdc619be8. Chrome compact partagé (`wk-nav-v13.js/css`, jeton header 491e22). Pas de déploiement, main inchangée (`3efde03f`). Captures : `/workspace/elite-refonte/captures-etape13/`. Voir `RAPPORT-etape13.md` et `tableau-ecarts-etape13.md`.

## Étape 13b — Corrige (2026-12-01, Europe/Paris)
Corrections mobile / fiche / densité sur `feature/elite-13-nav`, jeton header 491e23. Captures : `/workspace/elite-refonte/captures-etape13b/`. Voir RAPPORT-etape13b.md. Pas de déploiement.

## Étape 13c — Corrige vestiges / poster / nav (2026-12-01, Europe/Paris)
Corrections ciblées sur `feature/elite-13-nav`, jeton header 491e24. Vestige flyout masqué, carte poster + filtres en repli, menu PC centré. Captures : `/workspace/elite-refonte/captures-etape13c/`. Voir RAPPORT-etape13c.md. Pas de déploiement.

## Étape 13d — Données de fiche sourcées (2026-12-01, Europe/Paris)
Métadonnées de zones (`wiki/data/zones-meta.json`, script `build_zones_meta.py`) depuis forever-db GPL-3.0, affichage sourcé dans le chrome partagé, jeton 491e25. Captures : `/workspace/elite-refonte/captures-etape13d/`. Voir RAPPORT-etape13d.md. Pas de déploiement.

## Étape 13e — Carte, lieux, méta (2026-12-01, Europe/Paris)
Corrections visuelles (bande noire mobile, vide PC sous la carte) et enrichissement sourcé des fiches de zone (faction 17→45, capitale 5→6, hub 41/50) sur `feature/elite-13-nav`, jeton header 491e26. Captures : `/workspace/elite-refonte/captures-etape13e/`. Voir RAPPORT-etape13e.md. Pas de déploiement.

## Étape 13f — Tableaux, fil d’Ariane, lieux 1024 (2026-12-01, Europe/Paris)
Tableaux en cartes / défilement interne (composant partagé), fil d’Ariane lisible à 360 px, lieux visibles à 1024 px, jeton 491e27, branche `feature/elite-13-nav`. Captures : `/workspace/elite-refonte/captures-etape13f/`. Voir RAPPORT-etape13f.md. Pas de déploiement.

## Étape 14 — Finalisation (2026-12-01, Europe/Paris)

Branche `feature/elite-14-finalisation` depuis elite-13-nav @ bd2907120, jeton 491e28. P1 sommaire fidèle à la maquette + bandeau/rail + fiches harmonisées ; P2 forum `/fr/forum/` → `/community/`, cache 491e28, lazy-load, revue des droits (non tranchés) ; P3 non traité (pas de nouvelle source). Captures : `/workspace/elite-refonte/captures-etape14/`. Prévisualisation locale http://127.0.0.1:8014/ . Voir RAPPORT-etape14.md. **Pas de fusion main, pas de déploiement.**

## Étape 15 — Bestiaire & Loot, pilote Durotar (2026-12-01, Europe/Paris)

Branche `feature/elite-15-bestiaire-loot` depuis elite-14-finalisation @ f898d32a5. Référentiel unique `wiki/data/zones/durotar-bestiaire.json`, onglets sur la fiche existante, jeton module 491e29 (chrome 491e28 inchangé). Playwright ALL_OK. Captures : `/workspace/elite-refonte/captures-etape15/`. Prévisualisation locale http://127.0.0.1:8015/ . Voir RAPPORT-etape15.md. **Pas de fusion main, pas de déploiement, pas de généralisation.**

## Étape 16 — Généralisation Bestiaire & Loot, 50 zones Atlas (2026-12-01, Europe/Paris)

Branche `feature/elite-16-zones` depuis elite-15-bestiaire-loot @ 10e141ade, jeton 491e30. 50/50 zones avec données sourcées, JSON à la demande (17,88 Mo au total, médiane 342 Ko). Playwright ALL_OK (échantillon 6 zones + crawl 100 fiches, 404 = 0). Captures : `/workspace/elite-refonte/captures-etape16/`. Prévisualisation http://127.0.0.1:8016/ . Voir RAPPORT-etape16.md. **Pas de fusion main, pas de déploiement.**

## Étape 17 — Contraste des fiches / cartes objets (2026-12-01, Europe/Paris)

Branche `feature/elite-17-contraste` depuis elite-16-zones @ 0d832f781, jeton 491e31. Cause : cartes `.v41-card` encore en parchemin alors que `--q-ink` était déjà l’encre claire ÉLITE (texte `#E2E8F0` sur `#F6ECD2`, 1,05:1). Correction par jetons `--wk-elite-q-*` et composants partagés dans `wk-design.css`. Playwright contraste AA OK sur l’échantillon. Captures : `/workspace/elite-refonte/captures-etape17/`. Prévisualisation http://127.0.0.1:8780/ . Voir RAPPORT-etape17.md. **Pas de fusion main, pas de déploiement.**

## Étape 18 — Contraste AA global + article Ion Hazzikostas (2026-12-01, Europe/Paris)

Branche `feature/elite-18-contraste-global` depuis elite-17-contraste @ 459ac29846, jeton **491e32**. Autorisations [pt532u] (balayage) et [pt534u] (article Ion). Audit avant : 6 306 pages, 12 612 combinaisons, 369 paires / 148 pages (dont artefacts Armory 80 ms et 404 `/community/` du serveur statique). Correctifs partagés : CTA or Discord, feuilles d’outils injectées, pastilles `.v16-tag`, coordonnées Atlas, bouton « Comparer », couleur Armory désactivée. Recrawl ciblé 282 combinaisons : 0 échec chrome, reste seulement la 404 statique forum. Article Ion FR/EN + index, sitemap, recherche, dashboard préparés pour le futur paquet (pas de données inventées). Captures : `/workspace/elite-refonte/captures-etape18/`. Prévisualisation http://127.0.0.1:8780/ . Voir RAPPORT-etape18.md. **Pas de fusion main, pas de paquet, pas d’envoi : en attente du « Oui déploiement ».**

## Étape 19 — Recherche, noms horizontaux, langue choisie (2026-12-01, ~22:56 Europe/Paris)

Branche `feature/elite-19-recherche-noms` depuis elite-18-contraste-global @ 30551fb9ad, jeton **491e33**. Autorisation [pt536u]. Audit avant : 40 pages × 2 viewports = 80 combinaisons ; recherche OK seulement sur accueil et A–Z (24 requêtes OK / 94 échecs) à cause d’un `TypeError` dans `setPanel` (boutons de menu détachés après reconstruction v13). Noms verticaux : en-têtes de butin à 360 px (`overflow-wrap: anywhere` + colonnes `width: 1%`), pas de `writing-mode` ; citations `[4]`/`[6]` = faux positifs. Langues tierces : 0 dans les JSON/pages ; scoring catalogue de l’autre langue retiré, sans reconstruction d’index ni invention de noms. Correctifs partagés : `wk-header.js`, `wk-search-catalog.mjs`, `wk-design.css`, `wk-nav-v13.css`, `wk-fiche.css`. Tests étape 19 + non-régression étape 18 OK. Captures : `/workspace/elite-refonte/captures-etape19/`. Prévisualisation http://127.0.0.1:8780/ . Voir RAPPORT-etape19.md. **Pas de fusion main, pas de paquet, pas d’envoi : en attente de la validation / du « Oui déploiement ».**

## Étape 19 complément — En-tête ÉLITE restauré (2026-12-01, ~23:30 Europe/Paris)

Même branche `feature/elite-19-recherche-noms`, jeton **491e34**. Autorisation [pt537u]. En prod 491e32 et en local avant correctif : le chrome compact (logo, recherche, FR/EN, menu) est visible partout ; le **panorama Alliance/Horde et les écussons** sont en `display:none !important` depuis l’étape 13 (`wk-nav-v13.css`, commit 44894c8644, en production au plus tard depuis `deploy-v491-nav-elite-20261201` / 491e27). Correctif partagé : ne plus masquer l’art, rétablir les mesures étape 03, laisser la recherche dans le groupe gauche, ne plus aplatir `.wk-art-side`. Captures : `/workspace/elite-refonte/captures-etape19/header-prod|header-local|header-apres/`. Voir la section complément de RAPPORT-etape19.md. **Pas de fusion main, pas de paquet, pas d’envoi.**

## Étape 20 — Navigation et carte après recherche (2026-12-01, ~23:50 Europe/Paris)

Branche `feature/elite-20-navigation-carte` depuis elite-19-recherche-noms @ 3cb2b6a396, jeton **491e35**. Autorisation [pt539u]. Prod de départ : 491e34 (`releases/20261201T223049`). Deux défauts corrigés au point partagé : (1) cadre Atlas forcé plus haut que le ratio des tuiles (1002/668) par le `min-height` v13, d’où une carte noire à 360 px après zoom sur un résultat de recherche ; (2) `overflow-x: hidden` sur `html`/`body` mobile qui cassait `position:sticky`, en-tête emporté hors écran. Overlay resté ouvert et taille nulle : non reproduits. Tests `test_refonte_etape20.py` OK + non-régression étape 19 OK. Captures : `/workspace/elite-refonte/captures-etape20/avant/` et `apres/` (y compris cadres carte). Voir RAPPORT-etape20.md. **Pas de fusion main, pas de paquet, pas d’envoi : en attente de la validation / du « Oui déploiement ».**

## Étape 21 — Rafraîchissement « on voit dessous » (2026-12-07, ~23:05 Europe/Paris)

Branche `feature/elite-21-rafraichissement` depuis elite-20 @ 6ab7ba600d, jeton **491e36**. Autorisation [pt543u]. Prod de départ : 491e35. Cause : en-tête ÉLITE seulement après JS, plus un scroll résiduel au rafraîchissement / retour, prolongé par `scroll-behavior: smooth`. Correctif partagé : réserve CSS de la hauteur et du fond opaques avant JS ; snap instantané du micro-scroll (le scroll profond est conservé). Tests `test_refonte_etape21.py` OK. Captures : `/workspace/elite-refonte/captures-etape21/avant/` et `apres/`. Voir RAPPORT-etape21.md. **Pas de fusion main, pas de paquet, pas d’envoi : en attente du « Oui déploiement ».**

# Inventaire des manques — Wowkipedia (étape 22, 491e37)

- Date : 8 décembre 2026 (Europe/Paris)
- Base : branche `feature/elite-22-css-unique` @ `9756425f24`, en production (release 20261208T103457)
- Méthode : lecture seule du dépôt. Rien n'est inventé : chaque chiffre vient d'un comptage sur les fichiers de `wiki/`, avec les scripts `/workspace/elite-refonte/inventaire/*.py` (links, links2, catalog, zones, loot, i18n, frnames).
- Règle d'interprétation : « manque » = absent des fichiers du dépôt. Un manque n'est jamais comblé par une valeur supposée ; il reste « Non documenté ».
- Les chiffres « FR = EN » sont des **bornes hautes** : un nom propre peut légitimement être identique dans les deux langues (Tanaris, Ilifar…).

## 0. Résumé

| Domaine | Constat | Chiffre |
|---|---|---|
| Liens cassés | aucun lien interne, src, srcset, sitemap, ancre de zone ou référence JS/JSON ne pointe vers une page inexistante | 0 sur 692 761 liens, 6 316 pages |
| Entités sans fiche | PNJ, objets, quêtes, objets du décor présents dans les données mais sans page dédiée | voir §2 |
| Noms FR manquants | fiche FR affichant le nom anglais | 1 019 créatures sur 1 033, 1 646 objets sur 1 900 |
| … dont FR déjà présent dans les données | correctif sans nouvelle donnée | 539 créatures, 47 objets (à vérifier un par un) |
| Taux de butin | lignes officielles Forever sans taux → « Non documenté » | 11 759 sur 36 296 (zones) |
| Taux affichés sur les fiches | tous étiquetés « Classic » (observé ou moyenne), aucun taux officiel Forever | 5 343 paires objet/source sur 5 579 ; 236 sans taux |
| Recettes | source « non indiqué » (où obtenir le patron) | 1 313 sur 2 153 |
| Maquettes | sections vides ou « Non documenté » | §6 |
| Sitemap | pages hors sitemap | 18 (dont 9 nouvelles pages étape 22 FR/EN) |

## 1. Liens et pages inexistantes

- 6 316 pages HTML analysées dans `wiki/`. 692 761 liens internes (href, src, srcset) testés contre le système de fichiers. Routes applicatives exclues : `/community /account /auth /notifications /moderation /privacy /healthz`.
- Résultat : **0 cible inexistante**.
- `wiki/sitemap.xml` : 6 298 URL, 0 fichier absent.
- 7 686 références de pages dans les `.js` et `.json` : 0 cassée. 8 906 ancres `zones/<zone>/#ancre` : toutes présentes.
- 5 818 attributs `data-loot-file` dans les pages : tous les fichiers cibles existent.
- hreflang : 0 alternate vers une page inexistante, 0 `lang` incohérent. Sans hreflang : `/fr/forum/`, `/en/forum/`, `/fr/actualites/podcast-wow-forever-la-technique/`, `/en/news/wow-forever-podcast-all-about-tech/`.
- Conclusion : le manque réel n'est pas un lien cassé, c'est l'**absence de fiches** pour des entités déjà référencées (voir §2).

### Pages hors sitemap (18)
`/` · `/design-system/` · `/fr/forum/` · `/en/forum/` · `/fr/guides/armurerie/` · `/en/guides/armory/` · `/fr/actualites/podcast-wow-forever-la-technique/` · `/en/news/wow-forever-podcast-all-about-tech/` (doublon) · étape 22 : `/fr/outils/` `/en/tools/` `/fr/butin-mondial/` `/en/world-loot/` `/fr/routes-de-farm/` `/en/farm-routes/` `/fr/favoris/` `/en/favourites/` `/fr/sources-et-licences/` `/en/sources-and-licences/`.
Décision à prendre par Mathieu : les ajouter au sitemap (pages publiques utiles : outils, butin mondial, routes de farm, sources) ou non (favoris, forum, design-system).

## 2. Entités sans fiche dédiée

Source : `wiki/assets/search/catalog-v49.json` + 374 morceaux `assets/search/v49/*.json` (62 911 lignes, 59 720 identifiants distincts). Champ `sheet` vide = pas de page.

| Type | Entrées catalogue | Sans fiche | Remarque |
|---|---|---|---|
| objet | 25 124 | 23 234 | fiches existantes : 1 890 (`fr/objets/`) |
| PNJ | 12 603 | 7 611 | 294 PNJ ont une fiche sous `fr/creatures/` |
| quête | 6 316 | 5 284 | pas de fiche individuelle ; 24 pages « quêtes » éditoriales |
| objet du décor | 9 794 | 3 672 | |
| créature | 2 668 | — | 591 fiches ; total pages `fr/creatures/` = 1 033 |
| recette | 2 153 | 0 | toutes renvoient vers `fr/metiers/recettes-*/` |
| familier | 113 | 89 | |
| monture | 138 | 138 | |
| jouet | 16 | 16 | |
| autres | poi 464, vendeur 106, trésor 58, instance 22, zone 44, herbe 17, minerai 21, installation 6, transport 2, service 25, formateur 30 | | instances 22, zones 44 et installations 6 ont leur page |

Total sans fiche : 40 044 entrées. 17 061 entrées n'ont **aucune zone** (PNJ 7 905, quêtes 5 284, objets du décor 3 672…).
Données de zone (50 fichiers `data/zones/*-bestiaire.json`) : PNJ 12 062 dont **11 156 sans fiche FR/EN** ; objets 9 029 dont **8 888 sans fiche FR**.

Écart fiches/données : le manifeste de butin publie 1 018 PNJ et 1 890 objets ; les pages en comptent 1 033 (créatures, index inclus) et 1 900 (objets, index inclus). 14 slugs de créatures et 9 d'objets n'ont pas d'identifiant numérique dans le slug.

## 3. Champs « Non documenté » et assimilés, par type

### 3.1 Dans les JSON de zone (`wiki/data/zones/*-bestiaire.json`, 50 zones)

| Champ | Vide ou null | Sur |
|---|---|---|
| PNJ : `type` | 11 476 | 12 062 |
| PNJ : `family` | 11 965 | 12 062 |
| PNJ : `roles` | 7 373 | 12 062 |
| PNJ : `rank`/`rankLabel` | 1 859 | 12 062 |
| PNJ : `levelMin`/`levelMax` | 68 | 12 062 |
| PNJ : `locations` (coordonnées) | 500 | 12 062 |
| PNJ : `killsObserved` / `lootObserved` | 9 640 | 12 062 |
| PNJ : sans aucun butin (officiel + observé) | 7 500 | 12 062 |
| PNJ : champ **faction** | **le champ n'existe pas dans le schéma** | 12 062 |
| Objets du décor : `profession` | 10 881 | 11 733 |
| Objets du décor : `locations` | 678 | 11 733 |
| Quêtes : `level` | 11 | 7 045 |
| Quêtes : `reqLevel` | 5 | 7 045 |
| Quêtes : donneur, receveur, coordonnées, récompenses | **champs absents du schéma** | 7 045 |
| Objets : `itemLevel` | 6 183 | 9 029 |
| Objets : `classId` | 895 | 9 029 |
| Objets : `quality` | 418 | 9 029 |
| Objets : `reqLevel` | 47 | 9 029 |

Butin :
- 36 296 lignes officielles Forever ; **11 759 sans taux** (« Non documenté »). 13 104 lignes observées.
- Butin mondial : 3 084 objets ; les 4 872 monstres listés ont `chance: null` (seul un taux observé pondéré existe).
- Zones où il manque le plus de taux : maleterres-de-l-ouest 1 095/1 841, berceau-de-l-hiver 814/1 524, maleterres-de-l-est 764/1 264, gangrebois 627/1 228, vallee-d-alterac 533/2 782, les-tarides 520/2 065, vallee-de-strangleronce 460/2 839, steppes-ardentes 429/738.
- Zones où il manque le plus de coordonnées de PNJ : feralas 34/280, orneval 27/364, steppes-ardentes 22/144, azshara 20/200, les-tarides 18/662, marche-de-l-ouest 18/219.
- Couverture par zone dans le champ `coverage` (exemple durotar : types renseignés 25 sur 285 PNJ, taux officiels 184 sur 311 paires).

### 3.2 Sur les fiches de butin (`wiki/assets/loot/items/*.json`, 1 890 fichiers)
- 5 579 paires (objet, créature) distinctes, 843 créatures sources, toutes avec lien fiche.
- Taux : `observed` 5 333, `average` 10, **aucun** taux de type « officiel Forever ». Tous portent l'étiquette « Classic ». 236 paires sans taux (rate = null).
- 2 383 paires sans zone.
- Le champ `sourceName.fr` est absent sur les 5 579 paires (seul `sourceName.en` est fourni) : le nom FR de la créature source n'est pas dans ces fichiers.
- Statistiques du manifeste : `officialForeverRates` 0, `emptyRates` 1 821.

### 3.3 Dans les pages HTML
- « Non documenté » : 18 occurrences FR, « Not documented » : 14 EN. Accueil (`/`, `fr/`, `en/`) : carte Lardeur, **Faction** et **Ressources**.
- « non précisée » : 6 occurrences : `fr/actualites/drops-twitch-bourse-de-poussiere-pourpre`, `entre-tradition-et-modernite`, `forging-forever-taldramir-premiere-legendaire`, `fr/quetes/defis-heritage`.
- « À confirmer » / « To be confirmed » : pages actualités Ion Hazzikostas FR/EN.

### 3.4 Dans `wiki/data/da-metier-*.json` (2 153 recettes)
Format d'une recette : `[nom FR, nom EN, niveau, type de source, source FR, source EN, [[idComposant, qté]…], slug FR, slug EN]`.

| Type de source | Recettes |
|---|---|
| `recipe-item` (« où l'obtenir : non indiqué ») | **1 313** |
| `trainer` | 514, dont 483 « maître de métier (non nommé) » et 28 « appris automatiquement » |
| `reputation` | 174 |
| `quest` | 80 |
| `drop` | 55 |
| `unknown` (source vide) | 15 |
| `vendor` | 2 |

Par métier (recettes) : travail du cuir 508, forge 420, couture 401, ingénierie 241, enchantement 223, alchimie 179, cuisine 123, premiers soins 31, minage 18, herboristerie 3, pêche 3, dépeçage 3.
Autres : 5 recettes sans composants ; 9 recettes dont FR = EN ; 9 sans niveau ; 936 matériaux dont 22 avec FR = EN.
Les 1 313 « non indiqué » concernent un patron/plan acheté (prix connu) dont **l'endroit où l'obtenir** n'est pas connu.

## 4. Entités sans nom FR ou EN

- Catalogue : 0 entrée sans aucun nom. FR toujours rempli, mais FR = EN pour 55 761 des 59 720 identifiants (borne haute) : objet 23 502 sur 25 124, PNJ 12 603 sur 12 603, objet du décor 9 794, quête 6 316, créature 2 668, POI 464. Recettes : 9 seulement.
- Zones (JSON bestiaire) : nom FR manquant : PNJ 400, quêtes 185 (dont la quête 7741, nom FR vide), objets du décor 299, objets 1. Nom EN manquant : PNJ 1, quêtes 10, objets du décor 50.
- DATA20 (base hors dépôt) : 41 PNJ, 279 quêtes et 7 879 objets sans nom.

## 5. Traductions FR/EN

- Parité des pages : OK pour toutes les rubriques (créatures 1 033/1 033, objets/items 1 900/1 900, zones 55/55, métiers 29/29, donjons-raids 27/27, quêtes 24/24, actualités 22/22 hors doublon podcast, guides 21/21, classes 12/12, races 12/12, jcj 7/7, glossaire 4/4).
- Titre FR identique au titre EN (borne haute de « nom FR manquant ») : créatures 1 019 sur 1 033, objets 1 646 sur 1 900, zones 14 sur 55, donjons-raids 4 sur 27, classes 3, races 2.
- Parmi eux, un nom FR distinct existe déjà dans les données du dépôt (zones JSON, positions Atlas) : **539 créatures** (ex. `fr/creatures/stonearm-5837` → « Bras-de-pierre ») et **47 objets**. Attention pour les objets : certains noms trouvés sont des variantes à suffixe aléatoire (« Brassards de barde de la baleine » pour « Bard's Bracers »). Ne pas appliquer sans vérifier l'objet exact.
- Slugs FR des créatures et objets : ils restent en anglais (`/fr/objets/abomination-skin-leggings-23173/`). Ne pas les renommer (liens, sitemap, recherche).
- Noms mixtes dans les routes de farm : « Fool's Gold Vein » et « Starsilver Vein » sans traduction FR ; doublons orthographiques « Eglantine/Églantine », « Etouffante/Étouffante ».
- Aucune page avec `lang` incohérent.

## 6. Maquettes (étape 22) : sections vides ou incomplètes

- **Outils** (`fr/outils/`, `en/tools/`) : hub de 8 outils (Atlas, Recherche avancée, Constructeur de leveling, Bestiaire, Tables de loot, World Loot, Professions, Routes de farm). Aucun contenu vide.
- **World Loot** (`fr/butin-mondial/`, `data/da-world-loot.json`) : 3 084 objets, 50 zones. Zones à 0 entrée : Forgefer, Hurlevent, Reflet-de-Lune, Vallée d'Alterac. Zones à 1 ou 2 : Darnassus, Maleterres de l'est, Terres foudroyées. Taux : aucun (`chance` null partout) ; seulement un taux observé pondéré.
- **Routes de farm** (`fr/routes-de-farm/`, `data/da-farm.json`) : 42 zones, 682 nœuds (403 herbes, 279 minerais). Six catégories **Bois, Cristaux, Gemmes, Cuir, Lingots, Potions** = « Non documenté » (aucune donnée de nœud). Sources des positions : `forever-db-spawn` 487, `positions-forever-db` 277, `zone-map-forever-db` 52. 42 zones sur 54 ont une route (12 zones sans route).
- **Métiers** (`fr/metiers/`) : 12 métiers listés ; données §3.4.
- **Favoris** : page vide par conception (stockage local du navigateur, « Aucun favori pour le moment »).
- **Accueil** : carte Lardeur, Faction et Ressources « Non documenté » (champ absent du schéma PNJ).
- Actualités : `da-actualites-*.json` 24 entrées FR et EN ; guides 18 FR et EN (21 pages guides).

## 7. Données DATA20 (hors dépôt)

- Base `WOWKIPEDIA_DATA20_CORE.sqlite` (890 Mo) **hors dépôt**, non accessible depuis GitHub. 36 572 entités ; noms FR 38 997 / EN 39 821.
- Coordonnées : wiki 122 339 contre 131 382 tuples uniques dans la base, 81 796 en commun.
- 24 726 probabilités de butin sont des `estimate` à preuve non vérifiée. Quarantaine : 53 725 lignes, toutes en attente. Droits : `decision = pending`.
- Aperçu DATA20 : 0 taux ajouté (les 18 600 paires avec estimation ont déjà un taux officiel, aucune ne correspond à une ligne sans taux).
- Verdict de l'audit : **NO-GO** pour intégrer les estimations ; GO seulement pour le rapprochement (DATA-20-RAPPROCHEMENT).
- Contenu Classic : 3 833 objets, aucun contenu Outreterre (fragments de noms seulement).
- `docs/data20/RAPPORT-apercu.md` existe sur la branche `feature/data20-apercu`, pas sur cette branche.

## 8. Ce qui est faisable depuis GitHub et ce qui ne l'est pas

| Faisable avec le dépôt seul | Non faisable sans données externes |
|---|---|
| Appliquer les 539 + 47 noms FR déjà présents dans les données | Taux de butin officiels Forever (absents de tous les fichiers) |
| Réécrire les textes « non indiqué » en phrase propre | Donneur/receveur de quêtes (absents du schéma) |
| Ajouter au sitemap les pages publiques de l'étape 22 | Faction des PNJ (absente du schéma) |
| Corriger doublons de noms (Églantine, Étouffante) | Nœuds Bois/Cristaux/Gemmes/Cuir/Lingots/Potions |
| Fiches à partir de données déjà présentes (zones JSON, positions Atlas) | Tout ce qui vient de DATA20 (base hors dépôt) |
| Rapports de rapprochement (sans écrire de valeur) | Noms FR des 23 502 objets tiers sans traduction |

Les générateurs de pages s'appuient en partie sur des chemins externes (`/workspace/polestar/forever-db/data`, `/workspace/wowkipedia-v21-elite/collections-v41/cache/...`) absents d'un clone GitHub : ne pas relancer ces générateurs, éditer les JSON de `wiki/data/` et `wiki/assets/` et les pages concernées par script reproductible dans `outils/`.

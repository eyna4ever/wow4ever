# RAPPORT — Étape 17 : contraste des fiches / cartes objets

Date : 1er décembre 2026, ~21:20 (Europe/Paris)  
Branche : `feature/elite-17-contraste` (depuis `feature/elite-16-zones` @ `0d832f781`)  
Jeton de cache : **491e31** (`wk-design.css`, `wk-header.js`)  
`main` : non touchée (`3efde03f`). Production : non déployée, pas de release, pas d’envoi serveur.

## Cause

Les cartes « fiche objet » `.v41-card` (montures, mascottes, jouets, matériaux de métier, récompenses d’héritage) gardaient un **fond parchemin dur** (`#F6ECD2` / `#EAD9B2`), alors que les jetons `--q-ink` / `--q-title` avaient déjà été remappés, à l’étape 02, vers l’encre claire ÉLITE (`--wk-text` `#E2E8F0`).

Résultat typique, vérifié au computed style et sur capture : le texte des définitions (obtention, effet, référence) était **clair sur clair**. Les titres de rareté (encre parchemin `#6a5230`, `#0b54b0`…) restaient lisibles sur le parchemin, ce qui masquait le défaut dans un audit qui prenait le panneau parent `#0B1C2A` comme fond (le dégradé de carte était traité comme décor).

Les fiches individuelles (`/fr/objets/cursed-felblade-14145/`, etc.) et la liste `/fr/objets/` étaient déjà en panneau sombre ÉLITE et lisibles. L’encart « Données clés » du chrome v13 aussi. Le signalement « clair sur clair dans les fiches objets » correspond aux **cartes v41** des pages collections, pas au chrome des fiches unitaires.

Un second défaut partagé a été corrigé en même temps : le bouton or `a.v2-btn.is-gold-outline` (guides) héritait la couleur des liens `#69B9EF` sur le dégradé or `#D4AF67`.

## Sélecteurs corrigés (jetons / composants partagés)

Correction dans `wiki/wk-design.css` uniquement (pas page par page) :

- nouveaux jetons `--wk-elite-q-0` … `--wk-elite-q-7` (raretés AA sur panneau sombre, même sens : médiocre, commun, inhabituel, rare, épique, légendaire, artefact, héritage) ;
- `.v41-card`, `.v41-hub-card`, `.v42-chip`, `.v42-vendor` : fond `--wk-elite-panel`, texte `--wk-elite-text`, bordure `--wk-elite-border` ;
- `h3.v41-name` / `--v41-q` selon `is-q0`…`is-q7` (défaut : encre ÉLITE si rareté non posée) ;
- `.v41-alt`, `.v41-facts dt/dd`, `.v41-tag`, badges Alliance/Horde/Officiel (sens conservé, fonds assez contrastés) ;
- `a.v2-btn.is-gold-outline` : encre `--wk-ink-on-gold` (spécificité supérieure à `body.wk-elite-fiche a`) ;
- `input::placeholder` / `textarea::placeholder` : `--wk-elite-muted` sur panneau sombre.

Direction artistique ÉLITE conservée (navy / or, pas de retour au parchemin). CSP, Raveforge/ForgeCraft, footer, `main` : inchangés. Forever uniquement (aucun contenu ajouté).

## Ratios avant / après (WCAG 2.2 AA : 4,5:1 texte normal, 3:1 grand texte)

| Couple | Avant | Après | Seuil |
|---|---|---|---|
| Texte de fiche (`.v41-facts dd`) `#E2E8F0` sur parchemin `#F6ECD2` | **1,05:1** | `#EEEAE2` sur `#0B1C2A` **14,42:1** | 4,5 |
| Même texte sur `#EAD9B2` | **1,13:1** | idem 14,42:1 | 4,5 |
| Nom sans rareté `#6A5230` sur panneau `#0B1C2A` (après passage au fond sombre, avant défaut `--v41-q`) | **2,36:1** | `--wk-elite-text` **14,42:1** | 4,5 |
| Rareté épique `#C09AF4` sur `#0B1C2A` | — | **7,55:1** | 4,5 |
| Inhabituel `#65D27C` / rare `#69B9EF` / légendaire `#FF9A2F` sur `#0B1C2A` | — | 9,11 / 8,06 / 8,17 | 4,5 |
| Bouton or : lien `#69B9EF` sur `#D4AF67` | **1,03:1** | encre `#07131F` sur `#D4AF67` **9,03:1** | 4,5 |
| Badges Alliance / Horde | (fonds clairs d’origine) | `#DBE7FB`/`#163C7A` 8,58:1 ; `#FDE4DF`/`#7A1A12` 8,74:1 | 4,5 |
| Placeholder `#757575` sur `#0B1C2A` | **3,76:1** | `--wk-elite-muted` `#B8C5D0` **9,83:1** | 4,5 |

L’audit Playwright `contrast_audit.py` composite désormais les fonds en dégradé **opaques** des cartes, tout en ignorant les filets décoratifs des titres (diamant 9 px, ligne 1 px). Sans ce correctif, le défaut clair-sur-parchemin était un faux négatif.

## Tests

- Unitaires : `tests/v491-design/test_refonte_etape17.py` (jeton 491e31, jetons de rareté, ratios de jetons, **Playwright contraste AA** sur un échantillon : listes objets, montures FR/EN, mascottes, jouets, fiches individuelles, matériaux, récompenses d’héritage, Durotar, Hogger, guide débutant, métiers — 360 et 1648). **4/4 OK.**
- Tests existants touchés seulement pour le jeton HTML `wk-design.css?v=491e31` / `wk-header.js?v=491e31` (les jetons bestiaire 491e30 internes restent).

## Captures et prévisualisation

- Avant : `/workspace/elite-refonte/captures-etape17/avant/`
- Après : `/workspace/elite-refonte/captures-etape17/apres/` (carte monture, collections, fiche unitaire, guide, zone, PNJ, quête, mobile 360/390, `prefers-color-scheme: light`)
- Prévisualisation locale : http://127.0.0.1:8780/fr/objets/montures/ et http://127.0.0.1:8780/fr/objets/cursed-felblade-14145/

## Ce qui n’a pas été testé

- Pas les ~1 900 fiches objet une à une (échantillon de raretés + pages collections). Les fiches unitaires n’avaient pas le défaut v41.
- Pas Safari / Firefox / iOS (Chromium Playwright seulement).
- `prefers-color-scheme` clair ou sombre : le site force `data-theme="wow"` (`theme.js`) ; les deux contextes ont été ouverts, l’apparence ne change pas. Il n’y a pas de mode clair distinct.
- Densités ultra/confort/TV : vérifiées avant sur une fiche unitaire (pas d’échec de couleur) ; pas de nouvelle matrice complète après, les couleurs v41 ne dépendent pas de la densité.
- L’onglet Loot / World Loot des fiches de zone : les noms d’objets y étaient déjà en couleurs de rareté sur panneau sombre ; pas de capture rapprochée après coup (le défaut corrigé est celui des cartes v41).
- Pas la production, pas de manette (toujours hors périmètre).

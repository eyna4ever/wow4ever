# Inventaire ciblé — Étape 01 (refonte ÉLITE)

Périmètre : en-tête, navigation, dashboard/accueil, actualités, fiches, forum, guides. Pas un audit général.

Date : 1er décembre 2026, Europe/Paris. Base : commit `6009add0` / jeton `491e07` (live identique).

## 1. Templates, composants, CSS, routes

### En-tête et navigation (wiki)

- Injection commune : `wiki/wk-header.js` (jeton `491e07`), markup déjà présent dans les pages `data-wk-header`.
- Gabarit d’en-tête dans chaque page HTML (ex. `wiki/fr/index.html`) : `.wk-header.v2-header.v39-header`.
- Héros : `.wk-heroes` > `.wk-hero-dwarf` (gauche) + `.wk-hero-tauren` (droite). Masqués sur petit écran (`wk-design.css`).
- Marque : `.wk-brand` / `.wk-wordmark` « Wowkipedia » typographique (pas d’image de logo W). Sous-titre CSS.
- Nav : `#wk-nav` / `.wk-menu` — Accueil, Actualités, Encyclopédie (panneau), Guides (panneau), Outils (panneau).
  - Outils : Atlas mondial, Simulateur de talents, Générateur de leveling.
  - Communauté (souvent dans le tiroir / `wk-header.js`) : Forums `/community/`, Discord (article), Podcast (article), Mon compte `/account/`.
- Recherche : bouton `.wk-search-open`, dialogue `#wk-search`, catalogue `wiki/assets/search/catalog-v49.json`.
- Langue : FR / EN. Compte : bouton Discord « Se connecter » vers `/account/` (`data-community-link`).
- Forum : en-tête **distinct** (`community/templates/_v2_header.html`) — wordmark, nav simplifiée, **sans** portraits nain/tauren. CSS `community/static/forum-v2.css`, `community.css`, `style.css`. Commentaire de `wk-design.css` : le forum n’est pas restylé.

### Dashboard / accueil

- Routes : `/`, `/fr/`, `/en/` (`wiki/index.html`, `wiki/fr/index.html`, `wiki/en/index.html`).
- Accueil actuel = portail wiki (recherche, CTA, grilles « Explorer le wiki », derniers articles, actualités, patchs, encyclopédie, fiches mises à jour, guides) — **pas** le dashboard 3 colonnes 27/46/27 de la maquette 01.
- Compteurs `.wk-count` sur les tuiles et dans les panneaux de nav : **nombre de fiches HTML publiées**, pas le catalogue complet.

### Actualités

- Index : `/fr/actualites/`, `/en/actualites/` (miroir EN).
- 21 dossiers d’articles sous `wiki/fr/actualites/*/index.html`.
- 18 slugs listés dans l’index ; 3 dossiers non listés : `guide-de-demarrage-pour-les-nouveaux-joueurs`, `guide-du-retour-sur-azeroth`, `podcast-wow-forever-la-technique`.
- Tuile accueil : **16**. Onglets de l’index live : « Articles (13) » et « Fiches (3) ».
- L’index actuel utilise des **images d’ambiance** (`art-news-1024.webp`, `art-ar01-calendar-1280.jpg`, etc.). La spec ÉLITE (maquette 04) impose une liste **sans images**, métadonnées à gauche — à traiter à l’étape 05, pas maintenant.
- Calendrier : article `/fr/actualites/calendrier-forever/` (page éditoriale, **pas** un module d’événements temps réel).

### Fiches (encyclopédie)

- Routes : `/fr/{zones,donjons-raids,creatures,metiers,objets,quetes,jcj,classes,races,glossaire}/<slug>/` et listes correspondantes ; encyclopédie `/fr/encyclopedie/`.
- Gabarit : `body.v2.v39` (souvent `wk-pilot-zone`), fil d’Ariane, colonne latérale catégories, résumé, illustrations d’ambiance parfois légendées « ne constitue pas une source ».
- CSS spécifique fiches/outils : `wk-loot.css`, `wk-crafting.css`, `wk-talents.css`, `wk-map.css`, `wk-atlas.css`.
- Exemple capturé : `/fr/creatures/aku-mai-4829/`. Gamon n’a **pas** de fiche créature publiée (404 attendu).

### Guides et outils

- Index : `/fr/guides/` (19 dossiers ; tuile accueil **18** ; panneau nav « Bien débuter » **8** — écart à documenter, ne pas inventer).
- Outils interactifs déjà en place :
  - `/fr/guides/atlas-mondial/` (`wk-atlas.mjs`, `wk-map.js`, tuiles `wiki/assets/carte/`)
  - `/fr/guides/simulateur-de-talents/`
  - `/fr/guides/generateur-de-leveling/` (`wk-leveling.mjs`, `wk-leveling.css`, `leveling-data.json`) — outil réel, pas seulement un article.
- La maquette 03 bas (« Guide de leveling » configurateur faction/race/classe) correspond en intention au générateur existant, pas à une page à inventer.

### Forum, favoris, profil, événements, état des services

| Fonction | Présence réelle |
|---|---|
| Forum | Oui. App `community/` (Flask). Routes `/community/`, `/community/new`, `/community/topics/<id>`, salons (Classes et progression, Donjons et raids, Le wiki, Présentation de personnages, Récits & histoires, …). Live 200 (gunicorn). Topic réel observé (Akira, 1er nov. 2026 18:06 UTC). |
| Auth | Discord OAuth `/auth/discord`, logout, sessions. Pas d’inscription email/mot de passe inventée. |
| Profil | `/community/profiles/<user_id>` (+ avatar), `/account/` (préférences, sessions, export, suppression). Cockpit `/community/cockpit/` (rôle membre/modo/admin — tableau de bord **forum**, pas le dashboard wiki). |
| Favoris | Oui, **sujets de forum uniquement** (table `favorites` + `follows`). Pas de favoris d’encyclopédie. |
| Notifications / modération | `/notifications/`, `/moderation/`. |
| Événements live | **Non.** Seulement l’article « calendrier-forever ». La maquette 01 affiche un widget « prochains événements » fictif — ne pas le remplir sans source réelle. |
| État des services / « État de WoW Forever » | **Aucune** page, route ou source de données trouvée. Ne pas afficher un statut inventé. |
| Armurerie | Absente. Étape 10 = pré-intégration, drapeau désactivé. Pas de points de terminaison Blizzard à inventer. |

## 2. Organisation CSS et point d’accroche du design system

Fichiers wiki (tous déjà préfixés `wk-` pour une partie) :

- `wiki/v2.css?v=42c` — layout historique
- `wiki/theme-wow.css` — thème
- `wiki/wk-design.css?v=491e07` — **système de design actuel** (jetons `:root --wk-*`, composants `.wk-ds-panel`, `.wk-ds-btn`, `.wk-ds-chip`, styles d’en-tête / héros). Commentaire en tête : jetons repris d’un extrait, pas d’import externe, forum non restylé, aucun fond issu d’une capture.
- Modules : `wk-map.css`, `wk-atlas.css`, `wk-loot.css`, `wk-crafting.css`, `wk-talents.css`, `wk-leveling.css`

Forum : `community/static/{style,community,forum-v2}.css` — séparé.

**Accroche recommandée (étape 02, pas maintenant)** : étendre `wk-design.css` sous le thème `html[data-theme=wow] body.v2` (wiki) et un équivalent contrôlé pour le forum, **sans reset global**, **sans lier le fichier kit tel quel**.

### Collisions kit vs existant (critique)

Le kit `/workspace/kit-elite/design-system.css` réutilise le préfixe `wk-` déjà en production.

Jetons `--wk-*` en collision (9) avec des **valeurs différentes** :

| Jeton | Site actuel (`wk-design.css`) | Kit ÉLITE |
|---|---|---|
| `--wk-bg` | `#0D1117` | `#07131f` |
| `--wk-gold` | `#D4AF67` | `#e9bd42` |
| `--wk-text` | `#E2E8F0` | `#eeeae2` |
| `--wk-panel` | couleur `#161B22` | (kit : aussi un rôle de panneau) |
| `--wk-border`, `--wk-blue`, `--wk-muted`, `--wk-gap`, `--wk-radius` | définis | redéfinis |

Classe en collision (1) : **`.wk-panel`** — aujourd’hui le **panneau déroulant de navigation**. Le kit l’utilise comme carte/panneau de contenu. Brancher le kit tel quel casserait les menus.

Classes kit encore libres : `.wk-shell`, `.wk-dashboard`, `.wk-tile`, `.wk-news-row`, `.wk-news-content`, `.wk-category-grid`, `.wk-quicklinks`, `.wk-table`, etc.

**Décision à valider** : ne pas injecter `design-system.css` du kit tel quel. Soit intégrer les valeurs dans `wk-design.css` en renommant la classe panneau du kit (ex. `.wk-ds-panel` déjà existant, ou `.wke-panel`), soit adopter un préfixe kit distinct. Aucun fichier de tokens n’a été branché à l’étape 01 (effet visuel nul). Copie de travail non liée : `/workspace/elite-refonte/design-system.css`.

## 3. Ressources graphiques existantes

- En-tête Alliance/Horde **actuel** : portraits **nain** (gauche) et **tauren** (droite) — `wiki/assets/header-dwarf-{80,480,800}.{webp,avif}` et `header-tauren-*`. Ce ne sont pas les paysages château/temple de la maquette 01.
- Wordmark typographique CSS « WOWKIPEDIA ».
- Favicon / icône de marque : `wiki/assets/favicon.svg` (médaillon sombre, filet or, étoile + livre ouvert — **pas** le « W » de la maquette). Aussi `wiki/favicon.svg` à la racine wiki.
- Icônes de navigation / tuiles : SVG monochromes inline (stroke), or.
- Icônes de jeu officielles : 565 fichiers `wiki/assets/icone-jeu-*.webp` (icônes client, utiles aux fiches objets/sorts, pas aux tuiles décoratives de la maquette).
- Illustrations d’ambiance déjà en stock : `wiki/assets/art-*.{webp,avif,jpg}` (catégories + articles `art-ar01` … `art-ar15`, `art-news`, etc.). Utilisées notamment sur actualités et fiches, légendées comme ambiance.
- Cartes Atlas : tuiles officielles EN + FR sous `wiki/assets/carte/`.

## 4. Ressources MANQUANTES (rien généré, rien substitué)

Par rapport aux maquettes 01 / 03 principalement. À faire valider par Mathieu avant toute production ou substitution :

1. **Panorama d’en-tête** : château Alliance à gauche, temple/architecture Horde à droite, ciel dramatique — absent. Les portraits nain/tauren sont un autre motif.
2. **Écussons** : lion Alliance (bouclier gauche) et loup/fauve Horde (bouclier droit) en grand format — absents (un lion apparaît en tout petit dans le portrait nain, ce n’est pas un écusson réutilisable).
3. **Logo médaillon « W »** central or — absent. Le favicon est un livre, le wordmark est du texte.
4. **Fond large type « carte du monde »** du bandeau central de la maquette 01 — absent (l’Atlas a des cartes de zones, pas cette illustration décorative de dashboard).
5. **Portraits / avatars** des maquettes (Thrall, etc.) — visuels fictifs de maquette, **ne pas copier**.
6. **Widget « État de WoW Forever » / API** — pas de ressource ni de donnée.
7. **Pictogrammes décoratifs** exacts des tuiles maquette (si on ne réutilise pas les SVG inline actuels).

Ne rien générer, ne rien extraire d’une capture de maquette comme fond cliquable (interdit par le kit/README).

## 5. Données réelles pour les compteurs du dashboard

**Jamais les chiffres des maquettes** (ex. objets 142 856, etc. — fiction).

Deux sources honnêtes, à choisir (ou à afficher distinctement) :

### A. Fiches wiki publiées (déjà affichées sur l’accueil)

Comptage des dossiers `wiki/fr/<rubrique>/*/index.html`, aligné avec les tuiles « Explorer le wiki » sauf écarts notés :

| Rubrique | Compteur accueil | Dossiers HTML |
|---|---:|---:|
| Zones | 54 | 54 |
| Donjons et raids | 26 | 26 |
| Créatures | 1032 | 1032 |
| Métiers | 28 | 28 |
| Objets | 1899 | 1899 |
| Quêtes et progression | 23 | 23 |
| JcJ | 6 | 6 |
| Actualités | 16 | 21 dossiers (18 listés dans l’index ; 3 non listés) |
| Classes | 11 | 11 |
| Races | 11 | 11 |
| Bien débuter / Guides | 18 | 19 (panneau nav : 8) |
| Glossaire | 3 | 3 |

Les écarts actualités/guides existent déjà dans le site ; les corriger plus tard si Mathieu le demande, sans inventer de pages.

### B. Catalogue de recherche `catalog-v49.json` (index, pas des fiches)

Total **62 911** entrées (origine official 21 683, third-party 38 037) :

npc 12 603, quest 6 316, item 26 274, object 9 794, poi 464, vendor 106, creature 2 668, zone 75, recipe 4 011, instance 37, pet 113, trainer 30, treasure 58, toy 17, ore 21, herb 17, mount 271, service 25, settlement 9, transport 2.

Ces totaux sont plus élevés que les fiches publiées (beaucoup d’entrées catalogue n’ont pas de page). Un dashboard « Objets 1 899 » (fiches) n’est pas « Objets 26 274 » (catalogue). À trancher.

Pas de source réelle pour : population serveur, files d’attente, « joueurs en ligne », prochain événement horodaté, état API.

## 6. Captures initiales

Réalisées le 1er déc. 2026 vers 02:09 Europe/Paris, Playwright + Chromium (`google-chrome` 156, `playwright-core` dans `/tmp/pw-elite04`), site **live** https://wowkipedia.com (jeton 491e07). Viewport exact, `deviceScaleFactor=1`, `fullPage=false`.

Requises (accueil) :

- `/workspace/elite-refonte/captures-avant/accueil-1648x928.png`
- `/workspace/elite-refonte/captures-avant/accueil-1440x900.png`
- `/workspace/elite-refonte/captures-avant/accueil-768x1024.png`
- `/workspace/elite-refonte/captures-avant/accueil-390x844.png`

Compléments (même dossier) : `actualites-1648x928.png`, `actualites-390x844.png`, `fiche-creature-1648x928.png` (Aku'mai), `fiche-creature-390x844.png`, `fiche-objet-1648x928.png`, `guides-1648x928.png`, `guides-390x844.png`, `leveling-1648x928.png`, `leveling-390x844.png`, `forum-1648x928.png`, `forum-390x844.png`.

À 390 px : portraits d’en-tête masqués, menu burger, tuiles en 2 colonnes. À 768 px : portraits encore visibles, menu burger. Forum : habillage différent, discussions réelles.

# Écussons et panorama — inventaire et options (étape 12)

Les droits de ces visuels restent **à vérifier**. Ce document liste précisément les dépendances et les options. **Aucune option n’est tranchée** : un nouvel « Oui » explicite de Mathieu est requis pour la mise en ligne, y compris le choix d’art.

## Fichiers concernés

Tous sous `wiki/assets/header/` :

| Fichier | Rôle | Poids constaté (arbre actuel) |
|---|---|---|
| `panorama-alliance-horde.webp` | Bandeau d’ambiance Alliance / Horde derrière le titre | 126 160 octets |
| `panorama-alliance-horde.png` | Variante PNG du même panorama | 656 020 octets |
| `ecusson-alliance.webp` / `.png` | Écusson Alliance à gauche de l’en-tête | 13 316 / 61 828 octets |
| `ecusson-horde.webp` / `.png` | Écusson Horde à droite de l’en-tête | 11 356 / 54 813 octets |
| `logo-w.webp` / `.png` | Monogramme « W » du titre | 9 848 / 44 736 octets |

Ils sont injectés par `enhanceEliteHeader()` dans `wiki/wk-header.js` (URLs versionnées avec `HEADER_V = '491e08'`, jeton de cache d’images, distinct du jeton de script 491e21). Le forum (`body.community`) **ignore déjà** cet art.

## Autre illustration d’ambiance (hors injection élite)

Des blocs `.wk-heroes` (illustrations nain / tauren déjà présentes dans le HTML de certaines pages) existent indépendamment de `enhanceEliteHeader`. Après chargement du header, le script peut les masquer au profit de l’art élite. Ils ne sont pas les écussons Alliance/Horde, mais restent des visuels d’ambiance à traiter dans la même revue de droits si besoin.

## Ce qui dépend de cet art

- Apparence de l’en-tête sur les pages wiki (accueil, actualités, encyclopédie, fiches, guides, outils, sources, armurerie).
- Comparaison visuelle avec les maquettes 01–03, qui montrent panorama + écussons : si l’art est désactivé, l’en-tête reste fonctionnel (titre, navigation, recherche, FR/EN, connexion) mais s’écarte davantage des maquettes.
- Le forum n’en dépend pas.
- CSP / SEO / sitemap : aucun changement lié à cet art (images already `img-src 'self'`).

## Options proposées (non tranchées)

1. **Conserver l’art actuel** (défaut du paquet principal). Dans `wk-header.js` : `const ELITE_HEADER_ART = true;`. C’est le chrome déjà validé visuellement aux étapes 04–11.
2. **Désactiver par drapeau**, sans autre changement de données : passer `const ELITE_HEADER_ART = false;` — plus d’injection de panorama, d’écussons ni de logo-w. Le paquet d’update accepte `W491_SANS_ECUSSONS=1` (empreinte wiki distincte, calculée d’avance). Les fichiers d’art peuvent rester sur le disque sans être demandés par le header.
3. **Paquet sans écussons** fourni à côté : `wow4ever-wiki-v491-elite-refonte-sans-ecussons.tar.gz` (même contenu que le paquet principal, header avec le drapeau à `false`). Mathieu choisit quel archive faire vérifier par le script d’update.

Ne pas déployer, ne pas uploader, ne pas envoyer au serveur tant qu’un nouvel « Oui » explicite n’a pas choisi l’option et autorisé la mise en ligne.

# RAPPORT — Étape 21 : rafraîchissement (« on voit dessous »)

Date : 7 décembre 2026, 23:05 (Europe/Paris).  
Branche : `feature/elite-21-rafraichissement` depuis `6ab7ba600d` (prod 491e35).  
Jeton : **491e36**. Autorisation [pt543u] (REPRISE-02).  
Forever uniquement. **Pas de fusion `main`, pas de paquet, pas de tag, pas d’envoi.**

## Cause exacte

Deux mécanismes se combinent, mesurés dans l’audit déjà existant (`/tmp/v491-etape21/audit-avant.json`, 135 mesures) et les 147 captures « avant ».

1. **L’en-tête ÉLITE n’existe qu’après JavaScript.** Les styles complets portent sur `.wk-header.is-elite-art` (ajouté par `wk-header.js`). Au premier rendu, avec la CSS seulement, on voit le chrome compact (logo, FR/EN, menu) et le contenu de la page à la place du panorama. Visible surtout sur les cadres 0 ms d’un premier chargement / réseau ralenti (`android_fr_load_0ms.png`, `android_fr_throttled_0ms.png`).

2. **Au rafraîchissement ou au retour arrière**, le navigateur laisse un **scroll résiduel** (4 à 18 px dans l’audit ; jusqu’à ~65–81 px reproduit ici). Comme l’en-tête est `position: sticky`, le contenu (la recherche de l’accueil) glisse **sous** l’en-tête. On « voit dessous ». Ensuite `html { scroll-behavior: smooth }` (`wiki/v2.css`) fait **remonter ce scroll en douceur pendant ~150 ms**, ce qui prolonge le flash. Cadres typiques : `android_fr_reload_0ms` et `android_fr_back_0ms` (underHeader=true), puis gap=0 dès 50 ms dans l’audit.

Le cas « scrollreload » (page relue plus bas, underHeader=true avec un grand scrollY) est le comportement normal d’un en-tête collant. Ce n’est pas le bogue.

Un cadre PC 0 ms (`pc_fr_zones_durotar_load`) n’a pas pu être mesuré dans l’audit (échec de capture). Ce n’est pas retenu comme preuve du bogue.

## Correctif (point partagé)

- `wiki/wk-design.css` : dès la CSS, hors `.community`, l’en-tête réserve `--wk-art-min` (72 px mobile, même formule qu’à l’étape 03 au-delà de 700 px) et un fond opaque `#081521`. Pas de préchargement du panorama (étape 11 respectée). Le rendu une fois `.is-elite-art` appliqué ne change pas.
- `wiki/wk-header.js` : `settleResidualScroll()` remet le scroll à 0 **instantanément** (`scroll-behavior: auto` le temps du geste) si, et seulement si, le scroll est plus petit que la hauteur de l’en-tête et qu’il n’y a pas de `#` dans l’URL. Un vrai rétablissement de lecture plus bas est conservé. Planifié au chargement et au `pageshow` (0 / 16 / 50 / 100 ms).
- Jeton **491e36** sur `wk-design.css` et `wk-header.js` (pages wiki + `community/templates/base.html`). Atlas, nav v13 et dashboard inchangés (491e35 / 491e34).

## Preuves

Tests ciblés : `tests/v491-design/test_refonte_etape21.py` (jeton, barre réservée sans JS, pas de micro-scroll au rechargement / retour, scroll profond conservé, PC 1648). **2/2 OK.** Jeton des tests 19 et 20 mis à jour, asserts concernés OK.

Captures « après » (mobile 360×800) : `/workspace/elite-refonte/captures-etape21/apres/`.  
Les plus parlantes :

- Avant : `/workspace/elite-refonte/captures-etape21/avant/android_fr_reload_0ms.png` — la recherche est coincée sous l’en-tête (il n’en reste qu’un liseré).  
  Après : `/workspace/elite-refonte/captures-etape21/apres/android_fr_reload_0ms.png` et `..._50ms.png` — la recherche est entière, sous l’en-tête, comme attendu.
- Avant : `/workspace/elite-refonte/captures-etape21/avant/android_fr_load_0ms.png` — chrome compact, page « nue ».  
  Après : `/workspace/elite-refonte/captures-etape21/apres/android_fr_load_0ms.png` — en-tête ÉLITE déjà en place.

Mesures « après » (`/tmp/v491-etape21/audit-apres.json`) : à 50 ms et au-delà, reload et back ont gap=0, scrollY=0, headerY=0. Le scroll profond sur `/fr/objets/` reste ~800 px.

## Limites (honnêtes)

- Un tout premier cadre *avant* l’exécution de JS (navigation `commit`) peut encore porter un scroll résiduel (mesuré une fois à 81 px, `elite=false`). La CSP (`style-src 'self'`) interdit le CSS inline qui permettrait de le corriger avant tout script. Dès que JS tourne (cadre 50 ms / ~150 ms réels ici), c’est remis d’aplomb **sans** l’animation de 150 ms.
- Non testé : **vrai téléphone**, **Safari / iOS**.
- Forum / community : non modifié dans le fond (seul le jeton du gabarit).

## Verdict pour un futur déploiement

**GO** pour préparer un paquet 491e36 *lorsque tu diras* « Oui déploiement ».  
**NO-GO** aujourd’hui : pas de paquet, pas de tag, pas d’envoi, pas de fusion `main`. Retour arrière possible : revenir au jeton 491e35 / tag `deploy-v491-etape20-20261202`.

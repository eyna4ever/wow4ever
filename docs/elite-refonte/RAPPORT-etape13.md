# RAPPORT — Wowkipedia étape 13 (KOA-23)

Date : 1er décembre 2026, Europe/Paris (UTC+1).
Branche : `feature/elite-13-nav` (depuis `feature/elite-12-validation` @ bdc619be8).
**Aucun déploiement, aucun merge sur main, aucune release, aucun envoi serveur.**

## Mission
Reproduire la référence `/workspace/elite-refonte/ref-nav/reference-apres-durotar.png` sur tout le site, via les composants partagés, sans recréer de fiches ni inventer de données.

## Résultat
Chrome compact injecté par `wiki/wk-nav-v13.js` + `wiki/wk-nav-v13.css` (chargés depuis `wk-header.js?v=491e23`). Menus Monde / Personnages / Objets / Métiers / Guides / Outils, rail rétractable (`localStorage['wk-rail']`), clavier, présentation de fiche (bannière, carte, lieux réels). URLs, SEO, CSP, drapeau Armurerie, footer d’indépendance inchangés.

## Résumé (≤ 150 mots)
Le bandeau compact (logo, recherche, FR/EN, Armurerie désactivée) et la barre de catégories s’appliquent à toutes les pages via le header existant. Le rail mémorise son état. Les zones du flyout Monde viennent de `atlas-data.json` : pas d’Outreterre, « Autres zones » pour les entrées sans continent. Sur Durotar, le panorama déjà publié sert de bannière ; les lieux se limitent aux liens existants (Orgrimmar) ; Faction, niveau 1–15 et capitale ne sont pas affichés faute de données structurées. L’Accueil, une fiche objet/PNJ, l’encyclopédie, la recherche Gamon → Atlas et les vues PC 1648×928, mobile 390×844 et 4K 3840×2160 ont été parcourus en Playwright local (pas d’appareil physique ni de téléviseur). main reste `3efde03f`.

## Tests
- Unitaires : `test_refonte_etape13` + `test_refonte_etape12` + `test_positions_atlas` : OK (23).
- Playwright local `tests/v491-design/elite13_journeys.mjs` : accueil FR/EN, Durotar FR/EN, encyclopédie, objets, Hogger, clavier, rail, recherche Gamon → `/fr/guides/atlas-mondial/?z=orgrimmar&m=npc%3A6466&q=Gamon`. ALL_OK. Aucun test sur téléphone ou TV réels.

## Prévisualisation locale
```
python3 -m http.server 8080 --bind 127.0.0.1 --directory /workspace/wow4ever-elite-09/wiki
```
Puis http://127.0.0.1:8080/fr/ et http://127.0.0.1:8080/fr/zones/durotar/

## Sauvegarde
Branche poussée `feature/elite-13-nav` (commit dans ce rapport après push). main non déplacée.

## Blocages
Aucun blocage bloquant. Écarts documentés dans `ecarts-maquettes/tableau-ecarts-etape13.md` (Outreterre, Faction/Niveau/Capitale, sous-zones absentes, recherche mobile encore imparfaite).

## Prochaine mission
**Validation visuelle de Mathieu**, puis un « Oui » explicite et distinct avant tout déploiement. Ne pas lancer `send.py` ni merger main sans cet accord. La mise en ligne de la refonte 02–12 (tag `deploy-v491-elite-refonte-20261201`) reste un sujet séparé, également conditionné à la console d’écoute déjà prévue.

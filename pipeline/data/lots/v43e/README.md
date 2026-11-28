# Lots v43c–v43e — mises à jour d’articles

Produit le 28/11/2026 (Europe/Paris) pour la réintégration pipeline (t433u), sans régénérer ni déployer le wiki.

Les fiches sont extraites de façon déterministe depuis le paquet local v43e (`/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki`), puis appliquées à `entries-runtime-v42.json` par `pipeline/scripts/compile-runtime-v43e.py`. On ne passe pas par `import.mjs`.

- 1 nouvelle fiche déjà en ligne : `article-blackmaw-hold-abuse-actions` (`v43e-new.entries.json`)
- 4 révisions (`v43e-rev.entries.json`) : Correctifs Forever (titre 5–25 novembre, lots jusqu’au 25, encadré « Problèmes en cours », 37 sources), Abonnement / passe de célébration, podcast (épisode 8), et une relation ajoutée sur `forever-dungeon-blackmaw-hold` (corps inchangé)
- Instantané compilé : `pipeline/data/entries-runtime-v43e.json` (223 fiches)
- Comparaison à blanc : `compare-v43e-articles.json`

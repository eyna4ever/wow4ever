# Lots v43c–v43e — mises à jour d’articles

Produit le 28/11/2026 (Europe/Paris) pour la réintégration pipeline (t433u), sans régénérer ni déployer le wiki.

Les fiches sont extraites de façon déterministe depuis le paquet local v43e (`/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki`), puis appliquées à `entries-runtime-v42.json` par `pipeline/scripts/compile-runtime-v43e.py`. On ne passe pas par `import.mjs`.

- 1 nouvelle fiche déjà en ligne : `article-blackmaw-hold-abuse-actions` (`v43e-new.entries.json`)
- 4 révisions (`v43e-rev.entries.json`) : Correctifs Forever (titre 5–25 novembre, lots jusqu’au 25, encadré « Problèmes en cours », 37 sources), Abonnement / passe de célébration, podcast (épisode 8), et une relation ajoutée sur `forever-dungeon-blackmaw-hold` (corps inchangé)
- Instantané compilé : `pipeline/data/entries-runtime-v43e.json` (223 fiches)
- Comparaison à blanc : `compare-v43e-articles.json`

## Corps des fiches courtes (t434u)

Le 28/11/2026 (Europe/Paris) : extraction déterministe des corps d’article pour les 24 fiches publiées qui n’en avaient pas encore, depuis le même paquet local v43e (`compile-runtime-v43e-bodies.py`, extracteur de `compile-runtime-v43e.py`).

- 24 révisions : `v43e-bodies.entries.json` (fiches courtes : chapô « En bref », slug, sources avec clés ; pas de sections détaillées — c’est le contenu live)
- 2 brouillons laissés sans corps, volontairement : `forever-news-beta` (pas de page dédiée ; le bilan de bêta est déjà `article-forever-beta-recap`) et `forever-news-podcast-tech` (fusionnée dans `forever-news-podcast-series`, pages de renvoi seulement)
- Comparaison à blanc : `compare-v43e-bodies.json`

## Relations v40 (t435u)

Le 28/11/2026 (Europe/Paris) : réintégration de `pipeline/data/lots/completion/v40-cross-links.json` comme `relations` d’entrées (`compile-runtime-v43e-cross-links.py`). Aucun lien inventé : uniquement les paires (source, cible) du lot, présentes dans le runtime et dans le HTML du paquet local v43e.

- 43 paires dirigées uniques ; 27 déjà dans le runtime ; 16 ajoutées sur 10 fiches
- Comparaison à blanc : `compare-v43e-cross-links.json` (43/43, 0 écart)
- Détail des ajouts : `v43e-cross-links-relations.json`

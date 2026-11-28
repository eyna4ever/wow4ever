# Lot v42 — matériaux et révisions

Produit le 28/11/2026 (Europe/Paris) pour la réintégration pipeline (t432u), sans régénérer ni déployer le wiki.

`counts42.json` a été reconstruit de façon déterministe à partir des sources déjà présentes : `outils/v41-collections/gen_v41.py` (fragments depuis `pipeline/data/lots/collections/collections.json`), puis `outils/v42/frag42.py` et `data42.py` (caches client, `pipeline/data/lots/v42-research`, données collections-v41). Les fiches viennent de `outils/v42/gen_entries42.py` appliqué à `entries-runtime-v41.json`.

- 10 nouvelles fiches matériaux (`v42-new.entries.json`)
- 94 révisions (`v42-rev.entries.json`) : 52 zones, 17 donjons, 12 recettes, 10 bestiaire, 1 maîtres de classe, 2 fiches Collections (hub et montures)
- Les 3 autres fiches Collections (mascottes, jouets, héritage) n’ont pas été réémises : leur libellé « v41, publiée avec la v42 » était déjà dans l’instantané v41

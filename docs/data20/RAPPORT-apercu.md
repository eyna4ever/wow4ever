# DATA-20-APERCU — aperçu privé et local

Branche `feature/data20-apercu`, partie de la prod `6ab7ba600d` (491e35), séparée de 491e36. Base DATA20 ouverte en lecture seule (`?mode=ro`), SHA-256 inchangé `5cb71b69…3fe161`. Aucun paquet, tag, release, déploiement ni fusion.

## Résultat

- **Taux ajoutés : 0.** Le wiki affiche « Non documenté » sur 11 759 lignes `lootOfficial` (8 043 couples PNJ/objet distincts). La base contient 18 600 couples avec une estimation, mais **aucun** ne correspond à une ligne sans taux : tous portent déjà un taux officiel identique dans le wiki. Ces taux existants restent inchangés.
- **Quête 7741 :** la base n'a aucun nom FR (nom absent de `translation`, et la quarantaine indique « whitespace-only name »). Le nom FR « espace » est remplacé par **« Non documenté »** dans 2 fichiers de données (Gangrebois, Berceau-de-l'hiver). Le nom EN reste vide.
- **Pages touchées :** 0 page HTML modifiée. 2 fichiers JSON de zone modifiés. Aucune liste de quêtes n'est affichée à partir de ces fichiers, donc aucun changement visible.
- Aucune entité ajoutée. Coordonnées du wiki conservées.

## Changements

- `outils/data20/etl_apercu.py` : ETL déterministe. Il ajoute une estimation seulement sur une ligne sans taux, si le PNJ et l'objet ont un nom, et la marque `"estimate": true`. Rejoué : 0 fichier modifié.
- `wiki/wk-zone-bestiaire.js` : une ligne marquée `estimate` affiche la mention **« Estimation »** (EN **« Estimate »**) au lieu de « Probabilité officielle ». Aucune donnée ne l'utilise aujourd'hui.
- `tests/data20/test_data20_apercu.py` : 4 tests, OK.
- `docs/data20/etl-stats.json` : statistiques de l'ETL.

## Captures

`/workspace/elite-refonte/captures-data20/{avant,apres}/` : 4 pages × mobile 360×800 et PC 1440×900.
- Onglet Loot de Maleterres de l'Ouest
- Fiche PNJ Paladin écarlate (1834)
- Fiche objet Pendentif de Myzrael (4614)
- World Loot de Durotar

Avant et après : contenu identique.

## Limites

- Les fiches objet et PNJ publiées lisent `wiki/assets/loot/`, dont les taux sont étiquetés **Classic**. Elles ne sont pas touchées.
- Le jeton de cache 491e30 des données et du script n'est pas modifié. Sans importance tant qu'il n'y a rien à afficher.
- Droits DATA20 toujours `pending`.

## Rollback

`git revert` des commits de la branche, ou suppression de la branche. La prod `6ab7ba600d` n'est pas modifiée.

## GO / NO-GO

**NO-GO** pour toute intégration ou publication : 0 taux ajouté, droits non tranchés. L'aperçu privé est prêt pour relecture.

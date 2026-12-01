# Tableau d’écarts — étape 13 (KOA-23)

Référence : `/workspace/elite-refonte/ref-nav/reference-apres-durotar.png` (copie dans `captures-etape13/`).
Captures : `/workspace/elite-refonte/captures-etape13/`.
Aucune donnée ni illustration n’a été inventée.

| Élément de la référence | Statut | Commentaire honnête |
|---|---|---|
| Bandeau une ligne : logo + titre, recherche centrale, FR/EN, Armurerie (préparation) | OK sur PC / 4K | Fidèle sur 1648×928 et 3840×2160. Le sous-titre réel du site reste « L'encyclopédie de World of Warcraft : Forever » (libellé publié, non réécrit). |
| Sous-barre 6 catégories + icônes + chevrons, Monde actif souligné | OK | Menus au clic et au clavier (Entrée, Espace, Échap, flèches). Actualités est rangé sous Monde et Guides (la référence n’a pas de case dédiée). Accueil reste le logo. |
| Rail ~56–64 px, bouton « » », icône active dorée, préférence localStorage | OK | 60 px (PC), 72 px (4K). `localStorage['wk-rail']` comme `wk-density`. Forum et connexion Discord sont dans le pied du rail (absents de la référence, conservés). |
| Flyout Monde : Azeroth / Kalimdor › / Royaumes de l’Est › | OK, avec écart volontaire | **Pas d’Outreterre** : aucune zone Outreterre dans `atlas-data.json`. Les 3 zones sans continent (Vallée d’Alterac, Shen’dralas, Île de Zephras) sont regroupées sous « Autres zones ». Azeroth est un libellé de regroupement, sans page fictive. |
| Fil d’Ariane | Partiel | Accueil › Le jeu › Zones › Kalimdor › Durotar. « Kalimdor » est un libellé (pas de page continent). La référence dit Accueil › Monde › Kalimdor › Durotar. |
| Bannière héros + panorama existant | OK | Panorama Durotar réutilisé. Le texte sous le titre est la présentation déjà publiée (« 90 PNJ… »), **pas** le paragraphe marketing de la maquette. |
| Carte de zone | Partiel | Carte existante avec filtres et tuiles, un peu comprimée par la colonne Sommaire. Pas agrandie au format « poster » de la référence (si ce n’est en 4K, min-height augmentée). |
| Lieux principaux | Partiel, honnête | Uniquement les liens de zones déjà associés : Orgrimmar (et « Liste des zones »). **Pas** de Vallée des Épreuves ni Cratère de Tranchecolline : ces lieux n’ont pas de fiche / lien structuré. Pas de pastilles inventées. |
| Encart fiche à droite (Continent, Faction, Niveau, Capitale, Type + image) | Partiel, honnête | Continent = Kalimdor et Type = **Zone** (libellé réel, pas « Zone extérieure ») sont repris des données existantes. **Faction, Niveau 1–15 et Capitale Orgrimmar sont absents** : pas de champs structurés de ce type sur la fiche. L’encart peut passer sous la ligne de flottaison selon la densité ; le Sommaire existant reste à droite. |
| Mobile (390×844) | Partiel | Menu burger, rail en tiroir, pas de défilement horizontal mesuré, cibles ≥ 44 px. Le champ de recherche du bandeau est compacté mais un fragment du libellé peut encore être visible à droite ; FR/EN et Armurerie passent au menu compact. Pas de test sur appareil physique. |
| TV 4K (≥2560 / 3840×2160) | OK avec réserves | Typo et cartes agrandies, navigation clavier/souris classique. **Aucun support manette/télécommande** (demande explicite). Pas de test sur téléviseur réel. |
| Panorama / écussons d’en-tête Élite | Volontaire | Masqués dans le bandeau compact pour coller à la référence ; le logo-w est conservé. |
| Sélecteur de densité sous le bandeau | Écart | Présent (fonction existante), absent de la maquette. |


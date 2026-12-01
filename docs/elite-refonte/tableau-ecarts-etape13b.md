# Tableau d’écarts — étape 13b (corrections « Corrige »)

Référence : `/workspace/elite-refonte/ref-nav/reference-apres-durotar.png` (copie dans `captures-etape13b/`).
Captures : `/workspace/elite-refonte/captures-etape13b/`.
Contenu exclusivement Forever : pas d’Outreterre ni d’autre version. Aucune donnée inventée.

| Élément | Statut | Commentaire honnête |
|---|---|---|
| Bandeau mobile 390×844 sans débordement | OK (mesuré) | `scrollWidth === 390`. Une ligne : logo, recherche 44×44, FR/EN, hamburger 44 px. Plus de champ de recherche coupé. |
| Densité qui débordait sous le bandeau | OK | Le sélecteur a été déplacé dans le pied (`Affichage`, même `localStorage['wk-density']`). Plus sous le chrome ni en ligne de pilules trop large. |
| Carte de zone plus large et plus haute (PC) | OK, avec réserve | Colonne principale ~812×481 px (filtre en barre horizontale). Moins « poster » que la maquette ; les tuiles et filtres existants sont conservés. |
| Lieux principaux | Partiel, honnête | Uniquement **Orgrimmar** (lien déjà publié). Pas de Vallée des Épreuves ni Tranchecolline, pas de pastilles inventées. |
| Encart droit visible dès l’écran initial (PC) | OK, honnête | Visible (mesuré, top ≈ 126 px) : Localisation, Continent Kalimdor, Type « Zone », illustration existante. **Pas** de Faction, Niveau 1–15, Capitale (champs structurés absents). |
| Sommaire | OK | Conservé, compacté sous l’encart. |
| Texte marketing de la bannière | Écart volontaire | Présentation déjà publiée (« 90 PNJ… »), pas le paragraphe de la maquette. |
| Fil d’Ariane | Partiel | Accueil › Le jeu › Zones › Kalimdor › Durotar (pas « Monde »). |
| 4K | OK, avec réserve | Typo et carte agrandies, layout jusqu’à 2400 px. Pas de test sur téléviseur réel. Aucun support manette. |
| Vestige doré ponctuel (mobile) | Mineur | Un léger trait doré peut encore apparaître près du champ d’accueil ou du bouton Sommaire ; pas de défilement horizontal mesuré. |

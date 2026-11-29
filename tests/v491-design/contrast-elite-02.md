# Contrastes typographiques Wowkipedia V49.1 elite-02

Mesure WCAG 2.2 AA (Playwright, styles calculés) sur un échantillon représentatif
(accueil, actualités, encyclopédie, fiches, cartes, recherche, guides, FR+EN,
desktop+mobile, menus/tiroirs/selects/survol/focus).

Seuils : 4,5:1 texte normal, 3:1 texte agrandi et composants d’interface.

Avant (jetons parch / navy mélangés) : 1 251 paires mesurées, 17 paires de couleurs
réellement sous le seuil (58 titres décoratifs or-sur-or écartés ensuite par
l’outil). Après correctifs de jetons dans `wk-design.css` : **0 échec**.

Pires exemples corrigés :
- Rail Sommaire / En résumé : encre parchemin `#2A2014` / `#5B4A2E` sur panneau `#161B22`
- Liens d’encadré `#6A3C00` sur fond sombre
- Listes PNJ et puces : texte `#E2E8F0` sur parchemin `#EDDCB8` / `#F6EDD6`
- Bouton « Lire l’article » : or `#D4AF67` sur or `#C9A227` → encre `#0D1117` sur or
- Lien d’évitement : bleu sur or → encre sur or
- Entrée de sommaire active : bleu sur `#C9B07A`

La palette navy / or V49.1 est conservée. Aucune image régénérée.

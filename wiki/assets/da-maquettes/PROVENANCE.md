# Provenance des visuels `da-maquettes/`

- **Source :** maquettes desktop « Wowkipedia · Maquettes Warcraft » fournies par Mathieu le 08/12/2026 (archive t562, fichiers `00-accueil-reference.png`, `01-encyclopedie.png`, `11-fiche.png`).
- **Autorisation :** Mathieu (propriétaire du site) a autorisé explicitement, le 08/12/2026 (messages t562u/t563u), la réutilisation de ces visuels (emblèmes, blasons, logo, illustrations, cadres, panorama), après avoir été prévenu du risque lié aux marques.
- **Droits non vérifiés :** les maquettes ont été produites par un outil de génération à partir d’une image de référence ; le `LIRE-MOI.md` des maquettes précise que les emblèmes, visuels et marques reproduits exigent une vérification des droits. Cette vérification n’a **pas** été faite.
- **Méthode :** découpe simple au pixel près avec Pillow (`outils/etape22/decoupe_maquettes.py`), sans retouche ni génération d’image ; WebP (qualité 82) + PNG de secours.
- **Remplacement :** chaque fichier est référencé uniquement par `wiki/wk-site.css` (sections 25.x) et par le bloc d’accueil `<!-- e22-da -->` (`outils/etape22/accueil_tableau_de_bord.py`). Remplacer un fichier par un visuel libre du même nom et des mêmes proportions suffit ; supprimer le dossier et la section 25 rend l’ancien en-tête.

| Fichier | Maquette | Zone (x0,y0,x1,y1) |
|---|---|---|
| panorama-alliance / panorama-horde | 11-fiche | en-tête gauche / droite |
| blason-alliance / blason-horde | 11-fiche | bannières (non utilisés pour l’instant) |
| logo-w | 11-fiche | emblème « W » |
| bandeau-bas | 11-fiche | bandeau de pied |
| ico-* (8) | 00-accueil-reference | icônes des outils rapides |
| carte-* (6) | 01-encyclopedie | illustrations des rubriques (découpées, pas encore utilisées) |

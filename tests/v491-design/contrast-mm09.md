# Contrastes typographiques Wowkipedia V49.1 MM09

Palette centralisée dans `wiki/wk-design.css` (`:root`).
Mesure WCAG 2.2 : rapport de contraste (luminance relative).
Seuils : 4,5:1 texte normal, 3:1 texte agrandi et composants d’interface (1.4.11).

Le jeton indicatif de bordure `#30363D` ne passait pas (1,42:1 sur `#161B22`). Il a été adapté en `#6E7681` (3,77:1).

| Paire | Premier plan | Arrière-plan | Ratio | Seuil | Résultat |
|---|---|---|---:|---:|---|
| Texte principal / fond | #E2E8F0 | #0D1117 | 15,35:1 | 4,5:1 | OK |
| Texte principal / surface | #E2E8F0 | #161B22 | 14,03:1 | 4,5:1 | OK |
| Titres / fond | #F5F1E8 | #0D1117 | 16,79:1 | 4,5:1 | OK |
| Titres / surface | #F5F1E8 | #161B22 | 15,35:1 | 4,5:1 | OK |
| Texte secondaire / fond | #A8B3C5 | #0D1117 | 8,94:1 | 4,5:1 | OK |
| Texte secondaire / surface | #A8B3C5 | #161B22 | 8,17:1 | 4,5:1 | OK |
| Liens / fond | #8CB8FF | #0D1117 | 9,39:1 | 4,5:1 | OK |
| Liens / surface | #8CB8FF | #161B22 | 8,58:1 | 4,5:1 | OK |
| Or (accents, wordmark) / fond | #D4AF67 | #0D1117 | 9,13:1 | 4,5:1 | OK |
| Or / surface | #D4AF67 | #161B22 | 8,34:1 | 4,5:1 | OK |
| Or clair (hover, fil d’Ariane courant) / fond | #E8C984 | #0D1117 | 11,82:1 | 4,5:1 | OK |
| Or clair / surface | #E8C984 | #161B22 | 10,81:1 | 4,5:1 | OK |
| Texte sur bouton or | #0D1117 | #D4AF67 | 9,13:1 | 4,5:1 | OK |
| Texte sur bouton or clair | #0D1117 | #E8C984 | 11,82:1 | 4,5:1 | OK |
| Puce filtre (texte / surface) | #E2E8F0 | #161B22 | 14,03:1 | 4,5:1 | OK |
| Puce filtre active (encre / or) | #0D1117 | #D4AF67 | 9,13:1 | 4,5:1 | OK |
| En-tête de tableau / surface 2 | #F5F1E8 | #1C232C | 14,05:1 | 4,5:1 | OK |
| Cellule de tableau / surface | #E2E8F0 | #161B22 | 14,03:1 | 4,5:1 | OK |
| Placeholder et texte d’aide / fond | #A8B3C5 | #0D1117 | 8,94:1 | 4,5:1 | OK |
| Placeholder et texte d’aide / surface | #A8B3C5 | #161B22 | 8,17:1 | 4,5:1 | OK |
| Nav or / dégradé bouton (extrémité sombre) | #D4AF67 | #0A1626 | 8,76:1 | 4,5:1 | OK |
| Nav or / dégradé bouton (extrémité claire) | #D4AF67 | #17334E | 6,25:1 | 4,5:1 | OK |
| Bouton contour (lien / fond) | #8CB8FF | #0D1117 | 9,39:1 | 4,5:1 | OK |
| Wordmark or / bandeau (texte agrandi) | #D4AF67 | #102238 | 7,74:1 | 3:1 | OK |
| Bordure de contrôle / surface | #6E7681 | #161B22 | 3,77:1 | 3:1 | OK |
| Bordure de contrôle / fond | #6E7681 | #0D1117 | 4,12:1 | 3:1 | OK |
| Bordure de contrôle claire / surface | #8B949E | #161B22 | 5,62:1 | 3:1 | OK |
| Bordure de contrôle claire / fond | #8B949E | #0D1117 | 6,15:1 | 3:1 | OK |
| ~~Bordure indicative initiale~~ (écartée) | #30363D | #161B22 | 1,42:1 | 3:1 | Échoue — remplacée par #6E7681 |

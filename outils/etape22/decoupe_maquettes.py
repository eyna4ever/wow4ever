#!/usr/bin/env python3
"""Découpe (Pillow, sans génération) des visuels des maquettes fournies par Mathieu le 08/12/2026.
Sortie : wiki/assets/da-maquettes/<nom>.webp + .png (secours). Voir PROVENANCE.md."""
import sys
sys.path.insert(0, '/workspace/venv-v10/lib/python3.13/site-packages')
from pathlib import Path
from PIL import Image
SRC = Path('/workspace/uploads/zip-t562/Wowkipedia-Maquettes-Warcraft')
OUT = Path(__file__).resolve().parents[2] / 'wiki/assets/da-maquettes'
CROPS = {  # nom: (fichier, boîte x0,y0,x1,y1 en px natifs 1672×941)
    'panorama-alliance': ('11-fiche.png', (0, 52, 560, 190)),
    'panorama-horde': ('11-fiche.png', (1170, 52, 1672, 190)),
    'blason-alliance': ('11-fiche.png', (0, 40, 245, 262)),
    'blason-horde': ('11-fiche.png', (1500, 40, 1672, 272)),
    'logo-w': ('11-fiche.png', (86, 2, 154, 52)),
    'bandeau-bas': ('11-fiche.png', (24, 856, 1646, 922)),
    'ico-atlas': ('00-accueil-reference.png', (50, 336, 106, 384)),
    'ico-recherche': ('00-accueil-reference.png', (298, 330, 350, 384)),
    'ico-leveling': ('00-accueil-reference.png', (50, 403, 106, 454)),
    'ico-bestiaire': ('00-accueil-reference.png', (298, 403, 352, 454)),
    'ico-butin': ('00-accueil-reference.png', (50, 473, 106, 524)),
    'ico-gemme': ('00-accueil-reference.png', (298, 473, 352, 524)),
    'ico-metiers': ('00-accueil-reference.png', (50, 548, 110, 594)),
    'ico-guides': ('00-accueil-reference.png', (298, 546, 352, 597)),
    'carte-zones': ('01-encyclopedie.png', (388, 366, 782, 505)),
    'carte-creatures': ('01-encyclopedie.png', (804, 366, 1198, 505)),
    'carte-pnj': ('01-encyclopedie.png', (1222, 366, 1616, 505)),
    'carte-objets': ('01-encyclopedie.png', (388, 616, 782, 760)),
    'carte-quetes': ('01-encyclopedie.png', (804, 616, 1198, 760)),
    'carte-metiers': ('01-encyclopedie.png', (1222, 616, 1616, 760)),
}
OUT.mkdir(parents=True, exist_ok=True)
for name, (f, box) in CROPS.items():
    im = Image.open(SRC / f).convert('RGB').crop(box)
    im.save(OUT / f'{name}.webp', 'WEBP', quality=82, method=6)
    im.save(OUT / f'{name}.png', 'PNG', optimize=True)
    print(name, im.size)

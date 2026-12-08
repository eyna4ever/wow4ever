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

# --- Lot 1 (t564u) : bandeau titre, logo, ornement -------------------------------------------
M01 = Image.open(SRC / '01-encyclopedie.png').convert('RGB')
EXTRA = {
    'logo-w2': (86, 4, 153, 56),
    'ornement-w': (748, 148, 932, 186),
}
for name, box in EXTRA.items():
    im = M01.crop(box)
    im.save(OUT / f'{name}.webp', 'WEBP', quality=86, method=6)
    im.save(OUT / f'{name}.png', 'PNG', optimize=True)
    print(name, im.size)

def band_side(box, bar_x, side):
    """Panorama latéral du bandeau : la barre de recherche cuite (x au-delà de bar_x, y≥178) devient
    transparente (fondu 24 px), puis fondu alpha horizontal vers le centre."""
    im = M01.crop(box).convert('RGBA')
    w, h = im.size
    yb = 178 - box[1]
    xb = bar_x - box[0]
    fade = int(w * 0.38)
    a = Image.new('L', (w, h))
    px = a.load()
    for x in range(w):
        d = (w - 1 - x) if side == 'left' else x
        k = 1.0 if d >= fade else (d / fade) ** 1.3
        inbar = (x - xb) if side == 'left' else (xb - x)  # >0 : au-dessus de la barre cuite
        for y in range(h):
            v = k
            if inbar > -24 and y > yb - 24:
                fx = min(1.0, max(0.0, (inbar + 24) / 24))
                fy = min(1.0, max(0.0, (y - (yb - 24)) / 24))
                v *= 1 - fx * fy
            px[x, y] = int(255 * v)
    im.putalpha(a)
    return im

for name, box, bar_x, side in [('bandeau-gauche', (0, 54, 575, 250), 338, 'left'),
                               ('bandeau-droite', (1100, 54, 1672, 250), 1336, 'right')]:
    im = band_side(box, bar_x, side)
    im.save(OUT / f'{name}.webp', 'WEBP', quality=80, method=6)
    im.save(OUT / f'{name}.png', 'PNG', optimize=True)
    print(name, im.size)

# --- Lot 2 (t564u/t565u) : icônes de titres, statistiques, actualités et guides de l'accueil (maquette 00) ----
M00 = Image.open(SRC / '00-accueil-reference.png').convert('RGB')
HOME = {'ico-outils': (50, 266, 88, 310), 'ico-atlas-titre': (556, 270, 598, 314), 'ico-info': (1249, 266, 1295, 311),
        'stat-pnj': (362, 628, 426, 686), 'stat-objets': (630, 628, 688, 686), 'stat-quetes': (928, 632, 978, 684), 'stat-zones': (1208, 628, 1270, 686),
        'ico-actus': (48, 722, 110, 784), 'actu-1': (52, 778, 160, 872), 'actu-2': (394, 778, 501, 872), 'actu-3': (716, 778, 817, 872),
        'ico-guides-titre': (1061, 722, 1121, 776), 'guide-1': (1063, 776, 1117, 820), 'guide-2': (1063, 820, 1117, 858), 'guide-3': (1063, 862, 1117, 906)}
for name, box in HOME.items():
    im = M00.crop(box)
    im.save(OUT / f'{name}.webp', 'WEBP', quality=86, method=6)
    im.save(OUT / f'{name}.png', 'PNG', optimize=True)
    print(name, im.size)

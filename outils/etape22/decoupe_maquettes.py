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

# --- Lot 3 (encyclopédie, atlas, recherche, fiches) -------------------------------------------
def crop_save(src, name, box):
    im = Image.open(SRC / src).convert('RGB').crop(box)
    im.save(OUT / f'{name}.webp', 'WEBP', quality=84, method=6)
    im.save(OUT / f'{name}.png', 'PNG', optimize=True)
    print(name, im.size)
for name, box in {'side-livre': (45, 289, 104, 336), 'side-zones': (48, 471, 94, 511), 'side-creatures': (48, 526, 92, 567),
                  'side-pnj': (48, 587, 94, 620), 'side-objets': (51, 642, 94, 683), 'side-quetes': (51, 698, 89, 736),
                  'side-metiers': (46, 760, 101, 792)}.items():
    crop_save('01-encyclopedie.png', name, box)
for name, box in {'vide-livre': (629, 395, 955, 550), 'vide-parchemin': (1265, 371, 1551, 542), 'paysage-zone': (49, 689, 416, 820),
                  't-quetes': (60, 413, 136, 458), 't-creatures': (153, 413, 229, 458), 't-pnj': (245, 413, 320, 458), 't-objets': (334, 413, 410, 458),
                  't-zones': (60, 503, 136, 548), 't-lieux': (153, 503, 229, 548), 't-metiers': (245, 503, 320, 548), 't-professions': (334, 503, 410, 548)}.items():
    crop_save('03-recherche.png', name, box)
for name, box in {'paysage-hyjal': (57, 358, 416, 534), 'vue-ensemble': (465, 308, 1633, 420), 'ico-casque': (710, 648, 768, 714),
                  'ico-parchemin': (1298, 645, 1364, 717), 'ico-livre-ouvert': (988, 431, 1086, 485)}.items():
    crop_save('11-fiche.png', name, box)
for name, (x, y) in {'ci-zones': (388, 518), 'ci-creatures': (804, 518), 'ci-pnj': (1222, 518),
                     'ci-objets': (388, 770), 'ci-quetes': (804, 770), 'ci-metiers': (1222, 770)}.items():
    crop_save('01-encyclopedie.png', name, (x + 8, y, x + 88, y + 76))
crop_save('02-atlas.png', 'vide-carte', (1370, 440, 1610, 640))

# --- Lot 4 (bestiaire, butin, guides, actualités, article, forum) -----------------------------
LOT4 = {
 '05-bestiaire.png': {'silhouette': (624, 322, 748, 441), 'vide-bestiaire': (1233, 367, 1609, 539),
     'b-betes': (60, 637, 131, 694), 'b-humanoides': (150, 637, 222, 694), 'b-monstres': (245, 637, 318, 694), 'b-dragons': (340, 637, 412, 694),
     'b-elementaires': (60, 727, 131, 784), 'b-morts': (150, 727, 222, 784), 'b-constructions': (245, 727, 318, 784), 'b-autres': (340, 727, 412, 784)},
 '06-loot.png': {'vide-coffre': (882, 416, 1151, 629), 'l-objet': (490, 327, 526, 363), 'l-source': (950, 327, 986, 363), 'l-taux': (1359, 327, 1391, 363)},
 '12-guides.png': {'g-banniere': (576, 306, 1633, 418), 'g-progression': (51, 398, 418, 490), 'g-exploration': (51, 588, 418, 674),
     'g-professions': (51, 760, 418, 821), 'g-carte': (490, 461, 1072, 800)},
 '13-actualites.png': {'a-une': (398, 302, 1225, 453), 'a-articles': (398, 480, 792, 596), 'a-guides': (817, 480, 1211, 596),
     'a-maj': (1235, 480, 1629, 596), 'a-retour': (398, 663, 980, 827), 'a-cote': (41, 629, 347, 827)},
 '16-article.png': {'art-hero': (398, 378, 1343, 612), 'art-vue': (404, 637, 612, 729), 'art-sources': (404, 745, 612, 833)},
 '14-forum.png': {'f-banniere': (457, 302, 1641, 485), 'f-bulles': (972, 514, 1094, 604)},
}
for src, boxes in LOT4.items():
    for name, box in boxes.items():
        crop_save(src, name, box)

# --- Lot 5 (outils, butin mondial, professions, routes de farm, connexion) ---------------------
LOT5 = {
 '10-outils.png': {'o-banniere': (470, 305, 1650, 418)},
 '07-world-loot.png': {'w-banniere': (480, 307, 1640, 440), 'w-prov': (1239, 459, 1273, 496), 'w-gemme': (985, 536, 1077, 629)},
 '08-professions.png': {'p-atelier': (822, 301, 1648, 648)},
 '09-farm.png': {'r-itineraire': (455, 322, 752, 497), 'r-carte': (792, 306, 1648, 838)},
 '15-connexion.png': {'c-gauche': (454, 300, 728, 834), 'c-droite': (1290, 300, 1646, 834), 'c-discord': (849, 350, 1150, 458), 'c-discord-mini': (807, 609, 867, 651)},
}
for i, (n, x) in enumerate([('atlas', 470), ('recherche', 765), ('leveling', 1055), ('bestiaire', 1350)]):
    LOT5['10-outils.png'][f'o-{n}'] = (x + 4, 441, x + 278, 567)
    LOT5['10-outils.png'][f'oi-{n}'] = (x + 18, 576, x + 50, 608)
for i, (n, x) in enumerate([('loot', 470), ('worldloot', 765), ('professions', 1055), ('farm', 1350)]):
    LOT5['10-outils.png'][f'o-{n}'] = (x + 4, 636, x + 278, 762)
    LOT5['10-outils.png'][f'oi-{n}'] = (x + 18, 769, x + 50, 801)
for n, c in zip(['forge', 'alchimie', 'couture', 'cuir', 'joaillerie', 'herbes', 'minage', 'menuiserie'], [348, 410, 472, 534, 596, 656, 718, 780]):
    LOT5['08-professions.png'][f'p-{n}'] = (493, c - 26, 559, c + 26)
for n, (x0, x1), (y0, y1) in [('minerai', (57, 135), (412, 488)), ('herbe', (152, 228), (412, 488)), ('bois', (238, 316), (412, 488)), ('cristal', (325, 402), (412, 488)),
                              ('gemme', (57, 135), (504, 580)), ('cuir', (152, 228), (504, 580)), ('lingot', (238, 316), (504, 580)), ('potion', (325, 402), (504, 580))]:
    LOT5['09-farm.png'][f'r-{n}'] = (x0 + 5, y0 + 5, x1 - 5, y1 - 5)
for src, boxes in LOT5.items():
    for name, box in boxes.items():
        crop_save(src, name, box)

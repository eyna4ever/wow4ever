#!/usr/bin/env python3
"""Étape 22 (DA maquettes) : accueil en tableau de bord.
Ajoute, sans rien retirer : outils rapides (fonctions existantes), aperçu Atlas, fiche rapide (vraie fiche Hogger),
statistiques comptées dans le dépôt. Idempotent (bloc entre marqueurs). Aucun script ni style en ligne."""
import re, html
from pathlib import Path
W = Path(__file__).resolve().parents[2] / 'wiki'
START, END = '<!-- e22-da:debut -->', '<!-- e22-da:fin -->'

def count(lang, d):
    p = W / lang / d
    return sum(1 for x in p.iterdir() if x.is_dir() and (x / 'index.html').exists())

def fmt(n, lang):
    return f'{n:,}'.replace(',', '\u202f' if lang == 'fr' else ',')

def dl_pairs(path):
    t = path.read_text('utf-8')
    m = re.search(r'<dl.*?</dl>', t, re.S)
    pairs = re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>', m.group(0), re.S)
    clean = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
    return [(clean(a), clean(b)) for a, b in pairs]

T = {
 'fr': dict(tools='Outils rapides', tools_sub='Les outils déjà disponibles sur Wowkipedia.', atlas='Atlas interactif', atlas_sub='Cartes du client, zones et repères.',
            atlas_btn='Ouvrir l’atlas complet', fiche='Fiche rapide', fiche_sub='Une fiche publiée du wiki.', fiche_btn='Voir la fiche complète', stats='Statistiques',
            stats_note='Fiches publiées, comptées dans le wiki.', creatures='Créatures et PNJ', items='Objets', quests='Quêtes', zones='Zones',
            dirs=dict(creatures='creatures', items='objets', quests='quetes', zones='zones'), hogger='creatures/hogger-448', name='Hogger', kind='Créature',
            cards=[('ico-atlas', 'Atlas mondial', 'Cartes, zones, PNJ et ressources', 'guides/atlas-mondial/'),
                   ('ico-recherche', 'Recherche', 'Tout le wiki de A à Z', 'wiki/'),
                   ('ico-leveling', 'Générateur de leveling', 'Parcours par zones', 'guides/generateur-de-leveling/'),
                   ('ico-bestiaire', 'Bestiaire', 'Créatures, boss et butins', 'creatures/bestiaire/'),
                   ('ico-butin', 'Objets', 'Fiches et tables de butin', 'objets/'),
                   ('ico-gemme', 'Simulateur de talents', 'Arbres de talents', 'guides/simulateur-de-talents/'),
                   ('ico-metiers', 'Métiers', 'Recettes et composants', 'metiers/'),
                   ('ico-guides', 'Guides', 'Bien débuter et progresser', 'guides/')]),
 'en': dict(tools='Quick tools', tools_sub='Tools already available on Wowkipedia.', atlas='Interactive atlas', atlas_sub='Client maps, zones and markers.',
            atlas_btn='Open the full atlas', fiche='Quick sheet', fiche_sub='A published wiki sheet.', fiche_btn='See the full sheet', stats='Statistics',
            stats_note='Published sheets, counted in the wiki.', creatures='Creatures and NPCs', items='Items', quests='Quests', zones='Zones',
            dirs=dict(creatures='creatures', items='items', quests='quests', zones='zones'), hogger='creatures/hogger-448', name='Hogger', kind='Creature',
            cards=[('ico-atlas', 'World atlas', 'Maps, zones, NPCs and resources', 'guides/world-atlas/'),
                   ('ico-recherche', 'Search', 'The whole wiki A to Z', 'wiki/'),
                   ('ico-leveling', 'Leveling builder', 'Zone-by-zone route', 'guides/leveling-builder/'),
                   ('ico-bestiaire', 'Bestiary', 'Creatures, bosses and loot', 'creatures/bestiary/'),
                   ('ico-butin', 'Items', 'Sheets and loot tables', 'items/'),
                   ('ico-gemme', 'Talent builder', 'Talent trees', 'guides/talent-builder/'),
                   ('ico-metiers', 'Professions', 'Recipes and reagents', 'professions/'),
                   ('ico-guides', 'Guides', 'Get started and progress', 'guides/')]),
}
STAT_ICONS = {  # SVG simples, trait or
 'creatures': '<path d="M7 14c-2 0-3-1.5-3-3s1-3 2.5-3S9 9.5 9 11s-.8 3-2 3zm10 0c-1.2 0-2-1.5-2-3s1-3 2.5-3S20 9.5 20 11s-1 3-3 3zM12 21c-3 0-5-1.6-5-3.5S9.2 14 12 14s5 1.6 5 3.5S15 21 12 21zM9.5 8C8.4 8 8 6.8 8 5.5S8.6 3 9.6 3 11 4.2 11 5.5 10.6 8 9.5 8zm5 0C13.4 8 13 6.8 13 5.5S13.6 3 14.6 3 16 4.2 16 5.5 15.6 8 14.5 8z"/>',
 'items': '<path d="M5 19 15 9M14 5l5 5M13 6l5 5M5 15l4 4M4 20l2-2"/>',
 'quests': '<circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5v.5"/>',
 'zones': '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>',
}
def svg(inner):
    return f'<svg class="wk-da-svg" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{inner}</svg>'

def block(lang, pre):
    t = T[lang]; a = pre + 'assets/da-maquettes/'
    def pic(name, w, h, cls):
        return (f'<picture class="{cls}"><source type="image/webp" srcset="{a}{name}.webp">'
                f'<img src="{a}{name}.png" width="{w}" height="{h}" alt="" loading="lazy" decoding="async"></picture>')
    sizes = {'ico-atlas': (56, 48), 'ico-recherche': (52, 54), 'ico-leveling': (56, 51), 'ico-bestiaire': (54, 51), 'ico-butin': (56, 51),
             'ico-gemme': (54, 51), 'ico-metiers': (60, 46), 'ico-guides': (54, 51)}
    cards = ''.join(f'<a class="wk-da-tool" href="{pre}{lang}/{href}">{pic(ic, *sizes[ic], "wk-da-tool-ico")}'
                    f'<span class="wk-da-tool-txt"><strong>{html.escape(n)}</strong><span>{html.escape(d)}</span></span></a>'
                    for ic, n, d, href in t['cards'])
    pairs = dl_pairs(W / lang / t['hogger'] / 'index.html')
    dl = ''.join(f'<div><dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd></div>' for k, v in pairs)
    stats = ''.join(f'<a class="wk-da-stat" href="{pre}{lang}/{t["dirs"][k]}/">{svg(STAT_ICONS[k])}<span class="wk-da-stat-txt"><span>{t[k]}</span>'
                    f'<strong>{fmt(count(lang, t["dirs"][k]), lang)}</strong></span></a>'
                    for k in ('creatures', 'items', 'quests', 'zones'))
    atlas_href = f'{pre}{lang}/' + t['cards'][0][3]
    return f'''{START}
<div class="wk-da-dash">
<section class="wk-ds-box wk-da-panel wk-da-tools" data-wk-widget="outils-rapides" aria-labelledby="da-tools-title">
<h2 class="wk-ds-box-title wk-da-title" id="da-tools-title">{t["tools"]}</h2><p class="wk-ds-note">{t["tools_sub"]}</p>
<nav class="wk-da-toolgrid" aria-label="{t["tools"]}">{cards}</nav>
</section>
<section class="wk-ds-box wk-da-panel wk-da-atlas" data-wk-widget="apercu-atlas" aria-labelledby="da-atlas-title">
<h2 class="wk-ds-box-title wk-da-title" id="da-atlas-title">{t["atlas"]}</h2><p class="wk-ds-note">{t["atlas_sub"]}</p>
<a class="wk-da-atlas-map" href="{atlas_href}"><img src="{pre}assets/v25-map-azeroth-1280.webp" width="1280" height="720" alt="" loading="lazy" decoding="async"><span class="wk-da-btn">{t["atlas_btn"]} <span aria-hidden="true">→</span></span></a>
</section>
<section class="wk-ds-box wk-da-panel wk-da-fiche" data-wk-widget="fiche-rapide" aria-labelledby="da-fiche-title">
<h2 class="wk-ds-box-title wk-da-title" id="da-fiche-title">{t["fiche"]}</h2><p class="wk-ds-note">{t["fiche_sub"]}</p>
<div class="wk-da-fiche-head">{pic("ico-bestiaire", 54, 51, "wk-da-fiche-ico")}<p><strong>{t["name"]}</strong><span>{t["kind"]}</span></p></div>
<dl class="wk-da-dl">{dl}</dl>
<a class="wk-da-btn" href="{pre}{lang}/{t["hogger"]}/">{t["fiche_btn"]} <span aria-hidden="true">→</span></a>
</section>
<section class="wk-ds-box wk-da-panel wk-da-stats" data-wk-widget="statistiques" aria-labelledby="da-stats-title">
<h2 class="wk-ds-box-title wk-da-title" id="da-stats-title">{t["stats"]}</h2><p class="wk-ds-note">{t["stats_note"]}</p>
<div class="wk-da-statrow">{stats}</div>
</section>
</div>
{END}'''

def apply():
    for rel, lang, pre in [('fr/index.html', 'fr', '../'), ('en/index.html', 'en', '../'), ('index.html', 'fr', './')]:
        p = W / rel; s = p.read_text('utf-8')
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', s, flags=re.S)
        anchor = '<div class="wk-ds-dashboard" data-wk-dashboard>'
        assert anchor in s, rel
        s = s.replace(anchor, block(lang, pre) + '\n' + anchor, 1)
        s = re.sub(r'<body class="([^"]*)"', lambda m: m.group(0) if 'wk-da-home' in m.group(1) else f'<body class="{m.group(1)} wk-da-home"', s, count=1)
        p.write_text(s, 'utf-8'); print('accueil', rel)
if __name__ == '__main__':
    apply()

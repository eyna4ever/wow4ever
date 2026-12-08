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
            cards=[('ico-atlas', 'Atlas interactif', 'Cartes, zones, PNJ, ressources', 'guides/atlas-mondial/'),
                   ('ico-recherche', 'Recherche avancée', 'Filtres et données détaillées', 'wiki/'),
                   ('ico-leveling', 'Constructeur de leveling', 'Parcours par zones', 'guides/generateur-de-leveling/'),
                   ('ico-bestiaire', 'Bestiaire', 'PNJ, créatures et leurs butins', 'creatures/bestiaire/'),
                   ('ico-butin', 'Tables de loot', 'Fiches d’objets et tables de butin', 'objets/'),
                   ('ico-gemme', 'World Loot', 'Butin mondial : {wl} entrées', 'butin-mondial/'),
                   ('ico-metiers', 'Professions', 'Recettes, composants et niveaux', 'metiers/'),
                   ('ico-guides', 'Routes de farm', 'Itinéraires de récolte (herbes, minerais)', 'routes-de-farm/')]),
 'en': dict(tools='Quick tools', tools_sub='Tools already available on Wowkipedia.', atlas='Interactive atlas', atlas_sub='Client maps, zones and markers.',
            atlas_btn='Open the full atlas', fiche='Quick sheet', fiche_sub='A published wiki sheet.', fiche_btn='See the full sheet', stats='Statistics',
            stats_note='Published sheets, counted in the wiki.', creatures='Creatures and NPCs', items='Items', quests='Quests', zones='Zones',
            dirs=dict(creatures='creatures', items='items', quests='quests', zones='zones'), hogger='creatures/hogger-448', name='Hogger', kind='Creature',
            cards=[('ico-atlas', 'Interactive atlas', 'Maps, zones, NPCs, resources', 'guides/world-atlas/'),
                   ('ico-recherche', 'Advanced search', 'Filters and detailed data', 'wiki/'),
                   ('ico-leveling', 'Leveling builder', 'Zone-by-zone route', 'guides/leveling-builder/'),
                   ('ico-bestiaire', 'Bestiary', 'NPCs, creatures and their loot', 'creatures/bestiary/'),
                   ('ico-butin', 'Loot tables', 'Item pages and loot tables', 'items/'),
                   ('ico-gemme', 'World Loot', 'World loot: {wl} entries', 'world-loot/'),
                   ('ico-metiers', 'Professions', 'Recipes, reagents and skill levels', 'professions/'),
                   ('ico-guides', 'Farm routes', 'Gathering routes (herbs, ores)', 'farm-routes/')]),
}
STAT_ICONS = {  # SVG simples, trait or
 'creatures': '<path d="M7 14c-2 0-3-1.5-3-3s1-3 2.5-3S9 9.5 9 11s-.8 3-2 3zm10 0c-1.2 0-2-1.5-2-3s1-3 2.5-3S20 9.5 20 11s-1 3-3 3zM12 21c-3 0-5-1.6-5-3.5S9.2 14 12 14s5 1.6 5 3.5S15 21 12 21zM9.5 8C8.4 8 8 6.8 8 5.5S8.6 3 9.6 3 11 4.2 11 5.5 10.6 8 9.5 8zm5 0C13.4 8 13 6.8 13 5.5S13.6 3 14.6 3 16 4.2 16 5.5 15.6 8 14.5 8z"/>',
 'items': '<path d="M5 19 15 9M14 5l5 5M13 6l5 5M5 15l4 4M4 20l2-2"/>',
 'quests': '<circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5v.5"/>',
 'zones': '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>',
}
def svg(inner):
    return f'<svg class="wk-da-svg" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{inner}</svg>'

import json
GUIDE_TITLES = {'fr': 'Guides recommandés', 'en': 'Recommended guides'}
H = {
 'fr': dict(tools_note='Accédez en un clic aux outils essentiels de Wowkipedia.', atlas_t='Atlas', atlas_note='Explorez le monde, ses zones et ses points d’intérêt.',
            atlas_open='Ouvrir l’atlas complet', zone='Forêt d’Elwynn', legend=[('quetes', 'Quêtes'), ('pnj', 'PNJ'), ('creatures', 'Créatures'), ('ressources', 'Ressources')],
            zin='Zoomer', zout='Dézoomer', fiche_note='Informations clés sur l’élément sélectionné.', kind='Créature (Élite)',
            rows=dict(niveau='Niveau', faction='Faction', butin='Butin', ressources='Ressources', coords='Coordonnées'), nd='Non documenté',
            news_t='Actualités & derniers articles', news_note='Les dernières nouveautés, mises à jour et articles de l’encyclopédie.', news_all='Voir tous les articles',
            guides_note='Notre sélection de guides essentiels pour bien progresser.', guides_all='Voir tous les guides', news_dir='actualites', map_alt='Carte de la Forêt d’Elwynn (client du jeu)'),
 'en': dict(tools_note='One click to Wowkipedia’s essential tools.', atlas_t='Atlas', atlas_note='Explore the world, its zones and points of interest.',
            atlas_open='Open the full atlas', zone='Elwynn Forest', legend=[('quetes', 'Quests'), ('pnj', 'NPCs'), ('creatures', 'Creatures'), ('ressources', 'Resources')],
            zin='Zoom in', zout='Zoom out', fiche_note='Key facts about the selected entry.', kind='Creature (Elite)',
            rows=dict(niveau='Level', faction='Faction', butin='Loot', ressources='Resources', coords='Coordinates'), nd='Not documented',
            news_t='News & latest articles', news_note='The latest news, updates and encyclopedia articles.', news_all='See all articles',
            guides_note='Our pick of essential guides to progress.', guides_all='See all guides', news_dir='news', map_alt='Elwynn Forest map (game client)'),
}
ROW_ICONS = {
 'niveau': '<path d="M5 18V10M11 18V6M17 18v-8"/><path d="M4 18h16"/>',
 'faction': '<path d="M6 4h8v8l-4 2-4-2V4zM18 7v10"/>',
 'butin': '<path d="M4 9h16v10H4zM4 9l2-4h12l2 4M10 13h4"/>',
 'ressources': '<path d="M12 21c-4-3-6-6-6-9a6 6 0 0 1 12 0c0 3-2 6-6 9z"/><path d="M12 8v8"/>',
 'coords': '<path d="M12 21s-6-5.2-6-10a6 6 0 1 1 12 0c0 4.8-6 10-6 10z"/><circle cx="12" cy="11" r="2"/>',
}
def pins_1429():
    d = json.loads((W / 'assets/carte/1429/donnees.json').read_text('utf-8'))
    cats = {'quetes': [], 'pnj': [], 'creatures': [], 'ressources': []}
    seen = set()
    for p in d['pins']:
        r = set(p.get('r', []))
        if r & {'giver', 'ender'}: c = 'quetes'
        elif p['k'] == 'object': c = 'ressources'
        elif 'dropper' in r: c = 'creatures'
        else: c = 'pnj'
        key = (c, p['id'])
        if key in seen: continue
        seen.add(key)
        cats[c].append(p)
    return cats
def lardeur():
    """Lardeur / Hogger (PNJ 448) dans le bestiaire de la Forêt d'Elwynn (données Forever publiées)."""
    z = json.loads((W / 'data/zones/foret-d-elwynn-bestiaire.json').read_text('utf-8'))
    npc = next(n for n in z['npcs'] if n['id'] == 448)
    return z, npc
def loot_448(lang):
    z, npc = lardeur()
    off = sorted([e for e in npc.get('lootOfficial', []) if e.get('chance') is not None], key=lambda e: -e['chance'])[:3]
    out = []
    for e in off:
        it = z['items'].get(str(e['itemId']), {})
        name = (it.get('name') or {}).get(lang) or (it.get('name') or {}).get('en') or f'#{e["itemId"]}'
        pct = (f'{e["chance"]:g}'.replace('.', ',') if lang == 'fr' else f'{e["chance"]:g}') + '\u202f%'
        out.append((name, it.get('quality', 1), pct))
    return out
def news_items(lang):
    return json.loads((W / 'data' / f'da-actualites-{lang}.json').read_text('utf-8'))[:3]
def guide_items(lang):
    return json.loads((W / 'data' / f'da-guides-{lang}.json').read_text('utf-8'))[:3]

def block(lang, pre):
    t = T[lang]; h = H[lang]; a = pre + 'assets/da-maquettes/'
    esc = lambda x: html.escape(x, quote=True)
    def pic(name, w, h_, cls, alt=''):
        return (f'<picture class="{cls}"><source type="image/webp" srcset="{a}{name}.webp">'
                f'<img src="{a}{name}.png" width="{w}" height="{h_}" alt="{esc(alt)}" loading="lazy" decoding="async"></picture>')
    def head(ico, w, h_, hid, title, note, extra=''):
        return (f'<div class="wk-da-head">{pic(ico, w, h_, "wk-da-head-ico")}<div class="wk-da-head-txt">'
                f'<h2 class="wk-da-title" id="{hid}">{title}</h2><p class="wk-da-note">{note}</p></div>{extra}</div>')
    sizes = {'ico-atlas': (56, 48), 'ico-recherche': (52, 54), 'ico-leveling': (56, 51), 'ico-bestiaire': (54, 51), 'ico-butin': (56, 51),
             'ico-gemme': (54, 51), 'ico-metiers': (60, 46), 'ico-guides': (54, 51)}
    cards = ''.join(f'<a class="wk-da-tool" href="{pre}{lang}/{href}">{pic(ic, *sizes[ic], "wk-da-tool-ico")}'
                    f'<span class="wk-da-tool-txt"><strong>{esc(n)}</strong><span>{esc(d)}</span></span></a>'
                    for ic, n, d, href in [(a, b, c.replace('{wl}', fmt(json.loads((W / 'data/da-world-loot.json').read_text('utf-8'))['count'], lang)), e) for a, b, c, e in t['cards']])
    atlas_href = f'{pre}{lang}/' + t['cards'][0][3]
    tiles = ''.join(f'<img src="{pre}assets/carte/1429/{"fr/" if lang == "fr" else ""}r{r}-c{c}.webp" width="256" height="256" alt="" loading="lazy" decoding="async">'
                    for r in range(3) for c in range(4))
    pins = ''
    for cat, items in pins_1429().items():
        step = max(1, len(items) // 10)
        for p in items[::step][:10]:
            pins += f'<span class="wk-da-pin is-{cat}" data-x="{round(p["x"])}" data-y="{round(p["y"])}" title="{esc(p["n"])}"></span>'
    _z, _n = lardeur()
    pins += f'<span class="wk-da-pin is-focus" data-x="{round(_n["locations"][0]["x"])}" data-y="{round(_n["locations"][0]["y"])}" title="{esc(_n["name"][lang])}"></span>'
    legend = ''.join(f'<label class="wk-da-leg is-{k}"><input type="checkbox" checked data-wk-da-layer="{k}"><span class="wk-da-leg-dot"></span>{v}</label>' for k, v in h['legend'])
    atlas = (f'<div class="wk-da-map" data-wk-da-map><div class="wk-da-map-view"><div class="wk-da-map-inner" data-wk-da-zoom="1">'
             f'<div class="wk-da-tiles" role="img" aria-label="{esc(h["map_alt"])}">{tiles}</div>{pins}</div></div>'
             f'<a class="wk-da-map-zone" href="{atlas_href}?z=1429">{h["zone"]}</a>'
             f'<div class="wk-da-zoom"><button type="button" data-wk-da-zoom-in aria-label="{h["zin"]}">+</button><button type="button" data-wk-da-zoom-out aria-label="{h["zout"]}">−</button></div>'
             f'<fieldset class="wk-da-legend"><legend class="visually-hidden">{h["atlas_t"]}</legend>{legend}</fieldset></div>')
    loot = '<ul class="wk-da-lootlist">' + ''.join(f'<li><span class="wk-da-loot" data-q="{q}" aria-hidden="true"></span><span class="wk-da-loot-n" data-q="{q}">{esc(n)}</span> <span class="wk-da-loot-r">{esc(r)}</span></li>' for n, q, r in loot_448(lang)) + '</ul>'
    z, npc = lardeur()
    loc = npc['locations'][0]
    coord = (f"{loc['x']:.1f} · {loc['y']:.1f}".replace('.', ',').replace(',', '.', 0) if lang == 'fr' else f"{loc['x']:.1f} · {loc['y']:.1f}")
    if lang == 'fr': coord = f"{loc['x']:.1f}".replace('.', ',') + ' · ' + f"{loc['y']:.1f}".replace('.', ',')
    lvl = str(npc['levelMin']) if npc['levelMin'] == npc['levelMax'] else f"{npc['levelMin']}–{npc['levelMax']}"
    rows = [('niveau', lvl), ('faction', h['nd']), ('butin', loot), ('ressources', h['nd']), ('coords', f"{h['zone']}<br>({coord})")]
    dl = ''.join(f'<div><dt><svg class="wk-da-row-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ROW_ICONS[k]}</svg>{h["rows"][k]}</dt><dd>{v}</dd></div>' for k, v in rows)
    stat_ico = {'creatures': 'stat-pnj', 'items': 'stat-objets', 'quests': 'stat-quetes', 'zones': 'stat-zones'}
    stats = ''.join(f'<a class="wk-da-stat" href="{pre}{lang}/{t["dirs"][k]}/">{pic(stat_ico[k], 58, 58, "wk-da-stat-ico")}<span class="wk-da-stat-txt"><span>{t[k]}</span>'
                    f'<strong>{fmt(count(lang, t["dirs"][k]), lang)}</strong></span></a>' for k in ('creatures', 'items', 'quests', 'zones'))
    news = ''
    for i, n in enumerate(news_items(lang), 1):
        news += (f'<a class="wk-da-news" href="{pre}{n["u"].lstrip("/")}">{pic(f"actu-{i}", 108, 94, "wk-da-news-img")}'
                 f'<span class="wk-da-news-txt"><span class="wk-da-badge2">{esc(n["c"] or ("Actualité" if lang == "fr" else "News"))}</span>'
                 f'<strong>{esc(n["t"])}</strong><time datetime="{n["d"]}">{esc(n["dl"])}</time></span></a>')
    guides = ''
    for i, g in enumerate(guide_items(lang), 1):
        guides += (f'<a class="wk-da-guide" href="{pre}{g["u"].lstrip("/")}">{pic(f"guide-{i}", 54, 44, "wk-da-guide-ico")}'
                   f'<span class="wk-da-guide-txt"><strong>{esc(g["t"])}</strong><span>{esc(g["s"])}</span></span></a>')
    news_dir = h['news_dir']
    fiche_url = f'/{lang}/{t["hogger"]}/'
    return f'''{START}
<div class="wk-da-dash">
<section class="wk-da-panel wk-da-tools" aria-labelledby="da-tools-title">
{head("ico-outils", 38, 44, "da-tools-title", t["tools"], h["tools_note"])}
<nav class="wk-da-toolgrid" aria-label="{t["tools"]}">{cards}</nav>
</section>
<section class="wk-da-panel wk-da-atlas" aria-labelledby="da-atlas-title">
{head("ico-atlas-titre", 42, 44, "da-atlas-title", h["atlas_t"], h["atlas_note"], f'<a class="wk-da-outline" href="{atlas_href}">{h["atlas_open"]} <span aria-hidden="true">↗</span></a>')}
{atlas}
</section>
<section class="wk-da-panel wk-da-fiche" aria-labelledby="da-fiche-title">
{head("ico-info", 46, 45, "da-fiche-title", t["fiche"], h["fiche_note"])}
<div class="wk-da-fiche-card" data-wk-da-fav-target="{fiche_url}" data-wk-da-fav-title="{npc["name"][lang]}" data-wk-da-fav-cat="{"Créatures" if lang == "fr" else "Creatures"}">
<div class="wk-da-fiche-head">{pic("ico-bestiaire", 54, 51, "wk-da-fiche-ico")}<p><strong>{npc["name"][lang]}</strong><span>{h["kind"]}</span></p></div>
<dl class="wk-da-dl">{dl}</dl>
</div>
<a class="wk-da-btn" href="{pre}{lang}/{t["hogger"]}/">{t["fiche_btn"]} <span aria-hidden="true">→</span></a>
</section>
<section class="wk-da-statsbar" aria-labelledby="da-stats-title">
<h2 class="wk-da-ribbon" id="da-stats-title">{t["stats"]}</h2>
<div class="wk-da-statrow">{stats}</div>
</section>
<section class="wk-da-panel wk-da-newsbox" aria-labelledby="da-news-title">
{head("ico-actus", 62, 62, "da-news-title", h["news_t"], h["news_note"], f'<a class="wk-da-more" href="{pre}{lang}/{news_dir}/">{h["news_all"]} <span aria-hidden="true">→</span></a>')}
<div class="wk-da-newsrow">{news}</div>
</section>
<section class="wk-da-panel wk-da-guidesbox" aria-labelledby="da-guides-title">
{head("ico-guides-titre", 60, 54, "da-guides-title", GUIDE_TITLES[lang], h["guides_note"], f'<a class="wk-da-more" href="{pre}{lang}/guides/">{h["guides_all"]} <span aria-hidden="true">→</span></a>')}
<div class="wk-da-guidelist">{guides}</div>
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

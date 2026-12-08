#!/usr/bin/env python3
"""Étape 22, lot 3 (t564u/t565u) : pages 01 encyclopédie, 02 atlas, 03 recherche et 11 fiches, composition des maquettes.
Blocs statiques idempotents (marqueurs e22-page / e22-side), liens et chiffres réels, aucun style ni script inline.
Le contenu existant des pages est conservé sous la composition (fonctions inchangées)."""
import html, json, re, sys
from pathlib import Path
W = Path(__file__).resolve().parents[2] / 'wiki'
P0, P1 = '<!-- e22-page:debut -->', '<!-- e22-page:fin -->'
S0, S1 = '<!-- e22-side:debut -->', '<!-- e22-side:fin -->'
esc = lambda x: html.escape(str(x), quote=True)
def fmt(n, lang): return f'{n:,}'.replace(',', '\u202f' if lang == 'fr' else ',')
def count(lang, d):
    p = W / lang / d
    return sum(1 for x in p.iterdir() if x.is_dir() and (x / 'index.html').exists()) if p.exists() else 0

def pic(pre, name, w, h, cls, alt='', lazy=True):
    a = pre + 'assets/da-maquettes/'
    return (f'<picture class="{cls}"><source type="image/webp" srcset="{a}{name}.webp"><img src="{a}{name}.png" width="{w}" height="{h}" '
            f'alt="{esc(alt)}"{" loading=\"lazy\"" if lazy else ""} decoding="async"></picture>')

L = {
 'fr': dict(ency='Encyclopédie', ency_note='L’encyclopédie complète et détaillée de World of Warcraft Forever.',
            nav=[('index', 'Index des rubriques', 'encyclopedie/', 'side-livre'), ('atlas', 'Atlas', 'guides/atlas-mondial/', 'ico-atlas'),
                 ('zones', 'Zones', 'zones/', 'side-zones'), ('creatures', 'Créatures', 'creatures/bestiaire/', 'side-creatures'),
                 ('pnj', 'PNJ', 'creatures/', 'side-pnj'), ('objets', 'Objets', 'objets/', 'side-objets'),
                 ('quetes', 'Quêtes', 'quetes/', 'side-quetes'), ('metiers', 'Professions', 'metiers/', 'side-metiers')],
            idx_t='Index des rubriques', idx_note='Explorez toutes les rubriques de l’encyclopédie et accédez aux informations détaillées.',
            cards=[('carte-zones', 't-zones', 'Zones', 'Continents, régions et lieux à explorer.', 'zones/', 'zones'),
                   ('carte-creatures', 't-creatures', 'Créatures', 'Le bestiaire : bêtes, humanoïdes, boss et leurs butins.', 'creatures/bestiaire/', 'creatures'),
                   ('carte-pnj', 't-pnj', 'PNJ', 'Personnages non-joueurs, alliés, neutres et adversaires.', 'creatures/', 'creatures'),
                   ('carte-objets', 't-objets', 'Objets', 'Équipements, consommables, matériaux et biens divers.', 'objets/', 'objets'),
                   ('carte-quetes', 't-quetes', 'Quêtes', 'Missions, suites de quêtes et grandes histoires du monde.', 'quetes/', 'quetes'),
                   ('carte-metiers', 't-professions', 'Professions', 'Métiers de collecte, de fabrication et leurs recettes.', 'metiers/', 'metiers')],
            fiches='fiches', atlas_t='Atlas interactif', atlas_note='Naviguez sur la carte, filtrez les éléments et consultez leur fiche détaillée.',
            quick='Fiche rapide', quick_note='Informations sur l’élément sélectionné sur la carte.',
            quick_empty='Sélectionnez un élément sur la carte pour afficher sa fiche rapide.',
            filters='Filtres de recherche', type='Type', all_types='Tous les types', zone='Zone', all_zones='Toutes les zones',
            tiles=[('t-quetes', 'Quêtes', 'quetes/'), ('t-creatures', 'Créatures', 'creatures/bestiaire/'), ('t-pnj', 'PNJ', 'creatures/'), ('t-objets', 'Objets', 'objets/'),
                   ('t-zones', 'Zones', 'zones/'), ('t-lieux', 'Lieux', 'zones/lieux-nommes-acces/'), ('t-metiers', 'Métiers', 'metiers/'), ('t-professions', 'Recettes', 'metiers/recettes-alchimie/')],
            results='Résultats de recherche', empty_t='Saisissez une recherche.', empty_p='Entrez un terme dans le champ ci-dessus ou ci-dessous : les résultats s’affichent ici.',
            none_t='Aucun élément sélectionné.', none_p='Survolez ou sélectionnez un résultat dans la liste pour afficher sa fiche rapide.',
            back='Retour à l’Atlas', back_cat='Retour', zones_dir='zones', atlas_dir='guides/atlas-mondial/'),
 'en': dict(ency='Encyclopedia', ency_note='The complete, detailed World of Warcraft Forever encyclopedia.',
            nav=[('index', 'Category index', 'encyclopedia/', 'side-livre'), ('atlas', 'Atlas', 'guides/world-atlas/', 'ico-atlas'),
                 ('zones', 'Zones', 'zones/', 'side-zones'), ('creatures', 'Creatures', 'creatures/bestiary/', 'side-creatures'),
                 ('pnj', 'NPCs', 'creatures/', 'side-pnj'), ('objets', 'Items', 'items/', 'side-objets'),
                 ('quetes', 'Quests', 'quests/', 'side-quetes'), ('metiers', 'Professions', 'professions/', 'side-metiers')],
            idx_t='Category index', idx_note='Browse every encyclopedia category and open the detailed pages.',
            cards=[('carte-zones', 't-zones', 'Zones', 'Continents, regions and places to explore.', 'zones/', 'zones'),
                   ('carte-creatures', 't-creatures', 'Creatures', 'The bestiary: beasts, humanoids, bosses and their loot.', 'creatures/bestiary/', 'creatures'),
                   ('carte-pnj', 't-pnj', 'NPCs', 'Non-player characters: allies, neutrals and foes.', 'creatures/', 'creatures'),
                   ('carte-objets', 't-objets', 'Items', 'Gear, consumables, materials and more.', 'items/', 'items'),
                   ('carte-quetes', 't-quetes', 'Quests', 'Missions, quest chains and the world’s great stories.', 'quests/', 'quests'),
                   ('carte-metiers', 't-professions', 'Professions', 'Gathering and crafting professions and their recipes.', 'professions/', 'professions')],
            fiches='pages', atlas_t='Interactive atlas', atlas_note='Browse the map, filter markers and open their detailed page.',
            quick='Quick sheet', quick_note='Details of the marker selected on the map.',
            quick_empty='Select a marker on the map to show its quick sheet.',
            filters='Search filters', type='Type', all_types='All types', zone='Zone', all_zones='All zones',
            tiles=[('t-quetes', 'Quests', 'quests/'), ('t-creatures', 'Creatures', 'creatures/bestiary/'), ('t-pnj', 'NPCs', 'creatures/'), ('t-objets', 'Items', 'items/'),
                   ('t-zones', 'Zones', 'zones/'), ('t-lieux', 'Places', 'zones/named-places-access/'), ('t-metiers', 'Professions', 'professions/'), ('t-professions', 'Recipes', 'professions/alchemy-recipes/')],
            results='Search results', empty_t='Type a search.', empty_p='Enter a term in the field above or below: results appear here.',
            none_t='Nothing selected.', none_p='Hover or select a result in the list to show its quick sheet.',
            back='Back to the Atlas', back_cat='Back', zones_dir='zones', atlas_dir='guides/world-atlas/'),
}
CHEV = '<span class="wk-da-chev" aria-hidden="true"></span>'

def ribbon(text, tag='h2', hid=''):
    return f'<{tag} class="wk-da-ribbon2"{f" id={chr(34)}{hid}{chr(34)}" if hid else ""}>{text}</{tag}>'

def ency_side(lang, pre, active):
    t = L[lang]
    items = ''.join(f'<li><a class="wk-da-sidelink{" is-current" if k == active else ""}" href="{pre}{lang}/{href}"{" aria-current=\"page\"" if k == active else ""}>'
                    f'{pic(pre, ico, 46, 40, "wk-da-sideico")}<span>{esc(lab)}</span>{CHEV}</a></li>' for k, lab, href, ico in t['nav'])
    return (f'<aside class="wk-da-side wk-da-frame" aria-label="{t["ency"]}"><div class="wk-da-sidehead">{pic(pre, "side-livre", 59, 47, "wk-da-sidehead-ico")}'
            f'<p class="wk-da-sidehead-t">{t["ency"]}</p><p class="wk-da-sidehead-n">{t["ency_note"]}</p></div>'
            f'<nav aria-label="{t["ency"]}"><ul class="wk-da-sidelist">{items}</ul></nav></aside>')

def head(pre, ico, w, h, title, note, hid):
    return (f'<div class="wk-da-head">{pic(pre, ico, w, h, "wk-da-head-ico")}<div class="wk-da-head-txt"><h2 class="wk-da-title" id="{hid}">{title}</h2>'
            f'<p class="wk-da-note">{note}</p></div></div>')

def page_ency(lang, pre):
    t = L[lang]
    cards = ''.join(f'<a class="wk-da-card" href="{pre}{lang}/{href}">{pic(pre, img, 394, 139, "wk-da-card-img")}'
                    f'<span class="wk-da-card-body">{pic(pre, "ci-" + img[6:], 80, 76, "wk-da-card-ico")}<span class="wk-da-card-txt"><strong>{esc(n)}</strong>'
                    f'<span>{esc(d)}</span><small>{fmt(count(lang, cnt), lang)} {t["fiches"]}</small></span>{CHEV}</span></a>'
                    for img, ico, n, d, href, cnt in t['cards'])
    return (f'<div class="wk-da-layout is-2col">{ency_side(lang, pre, "index")}'
            f'<section class="wk-da-mainpanel wk-da-frame" aria-labelledby="da-idx-title">{head(pre, "side-livre", 59, 47, t["idx_t"], t["idx_note"], "da-idx-title")}'
            f'<div class="wk-da-cardgrid">{cards}</div></section></div>')

def page_atlas(lang, pre, s):
    t = L[lang]
    m = re.search(r'<div id="wk-atlas-root"[^>]*>.*?</noscript></div>', s, re.S)
    root = m.group(0) if m else ''
    return (f'<div class="wk-da-layout is-3col">{ency_side(lang, pre, "atlas")}'
            f'<section class="wk-da-mainpanel wk-da-frame" aria-labelledby="da-atlas-title">{head(pre, "ico-atlas-titre", 42, 44, t["atlas_t"], t["atlas_note"], "da-atlas-title")}'
            f'<div class="wk-da-atlasbox">{root}</div></section>'
            f'<aside class="wk-da-aside wk-da-frame" aria-labelledby="da-quick-title">{head(pre, "ico-info", 46, 45, t["quick"], t["quick_note"], "da-quick-title")}'
            f'<div class="wk-da-empty" data-wk-da-atlas-quick>{pic(pre, "vide-carte", 240, 200, "wk-da-empty-img")}<p class="wk-da-empty-p">{t["quick_empty"]}</p></div></aside></div>'), root

def zones_list(lang, pre):
    d = W / lang / 'zones'
    out = []
    for z in sorted(d.iterdir()):
        f = z / 'index.html'
        if not f.exists(): continue
        s = f.read_text('utf-8')
        if 'v39-layout is-entry' not in s: continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        if h1: out.append((re.sub(r'<[^>]+>', '', h1.group(1)).strip(), z.name))
    return sorted(out, key=lambda x: x[0].lower())

def search_side(lang, pre):
    t = L[lang]
    tiles = ''.join(f'<a class="wk-da-type" href="{pre}{lang}/{href}">{pic(pre, ico, 76, 45, "wk-da-type-ico")}<span>{esc(lab)}</span></a>' for ico, lab, href in t['tiles'])
    zl = ''.join(f'<li><a href="{pre}{lang}/zones/{slug}/">{esc(n)}</a></li>' for n, slug in zones_list(lang, pre))
    return (f'<aside class="wk-da-side wk-da-frame is-filters" aria-labelledby="da-filt-title">{ribbon(t["filters"], "h2", "da-filt-title")}'
            f'<div class="wk-da-subpanel"><p class="wk-da-subhead">{pic(pre, "side-livre", 59, 47, "wk-da-subico")}{t["type"]}</p>'
            f'<details class="wk-da-select"><summary>{t["all_types"]}</summary><ul>' + ''.join(f'<li><a href="{pre}{lang}/{href}">{esc(lab)}</a></li>' for _, lab, href in t['tiles']) + '</ul></details>'
            f'<div class="wk-da-types">{tiles}</div></div>'
            f'<div class="wk-da-subpanel"><p class="wk-da-subhead">{pic(pre, "side-zones", 46, 40, "wk-da-subico")}{t["zone"]}</p>'
            f'<details class="wk-da-select"><summary>{t["all_zones"]}</summary><ul class="is-scroll">{zl}</ul></details>'
            f'{pic(pre, "paysage-zone", 367, 131, "wk-da-subimg")}</div></aside>')

def page_search(lang, pre, s):
    t = L[lang]
    m = re.search(r'<div class="wk-home-search" id="wk-home-search" data-wk-search-mount>.*?</div>', s, re.S)
    mount = f'<div class="wk-home-search" id="wk-home-search" data-wk-search-mount><p class="wk-home-search-fallback"><a href="{pre}{lang}/wiki/">{t["results"]}</a></p></div>'
    return (f'<div class="wk-da-layout is-3col">{search_side(lang, pre)}'
            f'<section class="wk-da-mainpanel wk-da-frame is-results" aria-labelledby="da-res-title">{ribbon(t["results"], "h2", "da-res-title")}'
            f'{mount}<div class="wk-da-empty is-results-empty">{pic(pre, "vide-livre", 326, 155, "wk-da-empty-img")}<p class="wk-da-empty-t">{t["empty_t"]}</p>'
            f'<p class="wk-da-empty-p">{t["empty_p"]}</p><span class="wk-da-orn2" aria-hidden="true"></span></div></section>'
            f'<aside class="wk-da-aside wk-da-frame" aria-labelledby="da-q-title">{ribbon(t["quick"], "h2", "da-q-title")}'
            f'<div class="wk-da-empty" data-wk-da-preview>{pic(pre, "vide-parchemin", 286, 171, "wk-da-empty-img")}<p class="wk-da-empty-t">{t["none_t"]}</p>'
            f'<p class="wk-da-empty-p">{t["none_p"]}</p><span class="wk-da-orn2" aria-hidden="true"></span></div></aside></div>')

# ---- fiches (3 133 pages « is-entry ») : colonne gauche de la maquette 11 ----
CAT = {  # dossier -> (image, retour fr, retour en)
 'zones': 'paysage-hyjal', 'creatures': 'carte-creatures', 'objets': 'carte-objets', 'items': 'carte-objets', 'quetes': 'carte-quetes',
 'quests': 'carte-quetes', 'metiers': 'carte-metiers', 'professions': 'carte-metiers', 'races': 'carte-pnj', 'classes': 'carte-pnj',
 'donjons-raids': 'paysage-zone', 'dungeons-raids': 'paysage-zone', 'jcj': 'paysage-zone', 'pvp': 'paysage-zone'}
def fiche_side(lang, pre, s, rel):
    t = L[lang]
    parts = rel.split('/')
    cat = parts[1] if len(parts) > 2 else ''
    img = CAT.get(cat, 'carte-zones')
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    name = re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else ''
    if cat == 'zones':
        back = (f'{pre}{lang}/{t["atlas_dir"]}', t['back'])
    else:
        crumbs = re.findall(r'<li><a href="([^"]+)">([^<]+)</a></li>', (re.search(r'<nav class="v2-crumbs".*?</nav>', s, re.S) or [''])[0] if re.search(r'<nav class="v2-crumbs".*?</nav>', s, re.S) else '')
        back = (crumbs[-1][0], f'{t["back_cat"]} : {html.unescape(crumbs[-1][1])}') if crumbs else (f'{pre}{lang}/{t["nav"][0][2]}', t['back_cat'])
    tiles = ''.join(f'<a class="wk-da-type" href="{pre}{lang}/{href}">{pic(pre, ico, 76, 45, "wk-da-type-ico")}<span>{esc(lab)}</span></a>' for ico, lab, href in t['tiles'])
    return (f'{S0}<aside class="wk-da-side wk-da-fiche-side">'
            f'<a class="wk-da-backbtn" href="{back[0]}"><span aria-hidden="true">←</span> {esc(back[1])}</a>'
            f'<div class="wk-da-subpanel wk-da-frame"><p class="wk-da-subhead is-name">{pic(pre, "side-zones" if cat == "zones" else "side-livre", 46, 40, "wk-da-subico")}<span>{esc(name)}</span></p>'
            f'{pic(pre, img, 394, 139, "wk-da-subimg", lazy=False)}</div>'
            f'<div class="wk-da-subpanel wk-da-frame"><p class="wk-da-subhead">{pic(pre, "side-livre", 59, 47, "wk-da-subico")}{t["type"]}</p>'
            f'<div class="wk-da-types">{tiles}</div></div></aside>{S1}')

TARGETS = {'fr/encyclopedie/index.html': 'ency', 'en/encyclopedia/index.html': 'ency',
           'fr/guides/atlas-mondial/index.html': 'atlas', 'en/guides/world-atlas/index.html': 'atlas',
           'fr/wiki/index.html': 'search', 'en/wiki/index.html': 'search'}

def prefix_of(s):
    b = re.search(r'class="wk-brand v24-brand" href="([^"]*)(fr|en)/"', s)
    return b.group(1) if b else '/'

def add_body(s, cls):
    return re.sub(r'<body class="([^"]*)"', lambda m: m.group(0) if cls in m.group(1).split() else f'<body class="{m.group(1)} {cls}"', s, count=1)

def apply_page(p, kind):
    s = p.read_text('utf-8'); s0 = s
    lang = 'en' if '/en/' in '/' + p.relative_to(W).as_posix() else 'fr'
    pre = prefix_of(s)
    old = re.search(re.escape(P0) + r'.*?' + re.escape(P1), s, re.S)
    if old:
        blk = old.group(0)
        root = re.search(r'<div id="wk-atlas-root"[^>]*>.*?</noscript></div>', blk, re.S)
        s = s.replace(blk, '')
        if root and 'id="wk-atlas-root"' not in s:  # remet la racine de l'atlas à sa place d'origine
            s = s.replace('<h2 id="atlas-title">Atlas mondial</h2>', '<h2 id="atlas-title">Atlas mondial</h2>' + root.group(0), 1).replace(
                '<h2 id="atlas-title">World atlas</h2>', '<h2 id="atlas-title">World atlas</h2>' + root.group(0), 1)
    if kind == 'ency':
        blk = page_ency(lang, pre)
    elif kind == 'atlas':
        blk, root = page_atlas(lang, pre, s)
        if root: s = s.replace(root, '', 1)
    else:
        blk = page_search(lang, pre, s)
    m = re.search(r'<main id="main-content"[^>]*>(\s*<fieldset class="wk-ds-density".*?</fieldset>)?', s, re.S)
    s = s[:m.end()] + P0 + blk + P1 + s[m.end():]
    s = add_body(s, 'wk-da-page')
    s = add_body(s, 'wk-da-p-' + kind)
    if s != s0: p.write_text(s, 'utf-8'); return True
    return False

def apply_fiche(p):
    s = p.read_text('utf-8'); s0 = s
    if 'v39-layout is-entry' not in s: return False
    rel = p.relative_to(W).as_posix()
    lang = rel.split('/')[0]
    if lang not in ('fr', 'en'): return False
    pre = prefix_of(s)
    s = re.sub(re.escape(S0) + r'.*?' + re.escape(S1), '', s, flags=re.S)
    s = s.replace('<div class="v39-layout is-entry">', '<div class="v39-layout is-entry">' + fiche_side(lang, pre, s, rel), 1)
    s = add_body(s, 'wk-da-fiche')
    if s != s0: p.write_text(s, 'utf-8'); return True
    return False

if __name__ == '__main__':
    n = 0
    for rel, kind in TARGETS.items():
        if (W / rel).exists(): n += apply_page(W / rel, kind)
    print('pages composées', n)
    m = sum(apply_fiche(f) for f in sorted(W.glob('[fe][rn]/**/index.html')))
    print('fiches', m)

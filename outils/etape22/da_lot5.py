#!/usr/bin/env python3
"""Étape 22, lot 5 : pages 10 hub Outils, 07 Butin mondial (World Loot), 08 Professions, 09 Routes de farm,
« Mes favoris » ; données réelles uniquement (fichiers de zone du bestiaire, données de métiers du client Forever).
Idempotent : les pages neuves sont régénérées, les pages existantes ne reçoivent que le bloc e22-page.
Aucun style ni script inline. Voir docs/elite-refonte/RAPPORT-etape22.md."""
import html, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import da_pages as dp
import da_bandeau as db
W = dp.W
ROOT = W.parent
esc, pic, ribbon, fmt, CHEV, P0, P1 = dp.esc, dp.pic, dp.ribbon, dp.fmt, dp.CHEV, dp.P0, dp.P1
B0, B1 = db.B0, db.B1

# ------------------------------------------------------------------ chemins des pages
PAGES = {  # clé: (fr, en)
    'outils': ('outils', 'tools'),
    'loot': ('butin-mondial', 'world-loot'),
    'farm': ('routes-de-farm', 'farm-routes'),
    'favoris': ('favoris', 'favourites'),
}
PROF_PAGES = {'fr': 'fr/metiers/index.html', 'en': 'en/professions/index.html'}
DIRS = {
 'fr': dict(atlas='guides/atlas-mondial/', search='wiki/', leveling='guides/generateur-de-leveling/', bestiary='creatures/bestiaire/',
            loot_tables='objets/', worldloot='butin-mondial/', professions='metiers/', farm='routes-de-farm/', favoris='favoris/', talents='guides/simulateur-de-talents/'),
 'en': dict(atlas='guides/world-atlas/', search='wiki/', leveling='guides/leveling-builder/', bestiary='creatures/bestiary/',
            loot_tables='items/', worldloot='world-loot/', professions='professions/', farm='farm-routes/', favoris='favourites/', talents='guides/talent-builder/'),
}
T5 = {
 'fr': dict(
    outils_h1='Outils', outils_t='Outils', outils_d='Une suite d’outils pratiques pour explorer, planifier et optimiser votre aventure.',
    cards=[('atlas', 'Atlas interactif', 'atlas'), ('recherche', 'Recherche avancée', 'search'), ('leveling', 'Constructeur de leveling', 'leveling'),
           ('bestiaire', 'Bestiaire', 'bestiary'), ('loot', 'Tables de loot', 'loot_tables'), ('worldloot', 'World Loot', 'worldloot'),
           ('professions', 'Professions', 'professions'), ('farm', 'Routes de farm', 'farm')],
    loot_h1='Butin mondial', loot_d='Recherchez des objets et filtrez leurs sources dans tout le monde.', loot_t='Recherche d’objet',
    col_obj='Objet', col_src='Source', col_prov='Provenance', loot_empty_t='Saisissez une recherche.',
    loot_empty_p='Recherchez un objet et utilisez les filtres Zone et Type pour afficher les résultats.',
    loot_q='Rechercher un objet', all_zones='Toutes les zones', all_types='Tous les types', zone='Zone', type='Type',
    prof_t='Index des professions', prof_r='Recettes et Composants', prof_empty_t='Choisissez une profession.',
    prof_empty_p='Sélectionnez une profession dans l’index pour consulter ses recettes et ses composants.', prof_more='Autres métiers',
    farm_h1='Routes de farm', farm_d='Explorez des routes de farm selon la ressource.', res='Ressource', all_res='Toutes les ressources',
    itin='Itinéraire', carte='Carte topographique', farm_empty_t='Sélectionnez une ressource.', farm_empty_p='Choisissez une ressource dans les filtres pour afficher un itinéraire de farm.',
    gen='Générer l’itinéraire', nd='Non documenté', herbs='Herbes', ores='Minerais',
    res_tiles=[('minerai', 'Minerai', 'ore'), ('herbe', 'Herbes', 'herb'), ('bois', 'Bois', ''), ('cristal', 'Cristaux', ''),
               ('gemme', 'Gemmes', ''), ('cuir', 'Cuir', ''), ('lingot', 'Lingots', ''), ('potion', 'Potions', '')],
    fav_h1='Mes favoris', fav_d='Les fiches marquées d’une étoile, gardées dans ce navigateur.', fav_t='Mes favoris', fav_side='Vos favoris',
    fav_note='Vos favoris restent dans ce navigateur (stockage local) : aucun compte, aucun envoi.', fav_how='Ajoutez une fiche avec l’étoile ☆ à côté de son titre.',
    fav_empty_t='Aucun favori pour le moment.', crumbs_home='Accueil', tools='Outils'),
 'en': dict(
    outils_h1='Tools', outils_t='Tools', outils_d='A suite of handy tools to explore, plan and optimise your adventure.',
    cards=[('atlas', 'Interactive atlas', 'atlas'), ('recherche', 'Advanced search', 'search'), ('leveling', 'Leveling builder', 'leveling'),
           ('bestiaire', 'Bestiary', 'bestiary'), ('loot', 'Loot tables', 'loot_tables'), ('worldloot', 'World Loot', 'worldloot'),
           ('professions', 'Professions', 'professions'), ('farm', 'Farm routes', 'farm')],
    loot_h1='World loot', loot_d='Search items and filter their sources across the world.', loot_t='Item search',
    col_obj='Item', col_src='Source', col_prov='Origin', loot_empty_t='Type a search.',
    loot_empty_p='Search for an item and use the Zone and Type filters to show results.',
    loot_q='Search an item', all_zones='All zones', all_types='All types', zone='Zone', type='Type',
    prof_t='Profession index', prof_r='Recipes and reagents', prof_empty_t='Choose a profession.',
    prof_empty_p='Select a profession in the index to browse its recipes and reagents.', prof_more='Other professions',
    farm_h1='Farm routes', farm_d='Explore farm routes by resource.', res='Resource', all_res='All resources',
    itin='Route', carte='Topographic map', farm_empty_t='Select a resource.', farm_empty_p='Choose a resource in the filters to show a farm route.',
    gen='Generate the route', nd='Not documented', herbs='Herbs', ores='Ores',
    res_tiles=[('minerai', 'Ore', 'ore'), ('herbe', 'Herbs', 'herb'), ('bois', 'Wood', ''), ('cristal', 'Crystals', ''),
               ('gemme', 'Gems', ''), ('cuir', 'Leather', ''), ('lingot', 'Bars', ''), ('potion', 'Potions', '')],
    fav_h1='My favourites', fav_d='Pages marked with a star, kept in this browser.', fav_t='My favourites', fav_side='Your favourites',
    fav_note='Your favourites stay in this browser (local storage): no account, nothing sent.', fav_how='Add a page with the ☆ star next to its title.',
    fav_empty_t='No favourites yet.', crumbs_home='Home', tools='Tools'),
}
PROFS = [  # id, fr, en, icône (maquette 08), dossier fr, dossier en
    ('blacksmithing', 'Forge', 'Blacksmithing', 'p-forge', 'recettes-forge', 'blacksmithing-recipes'),
    ('alchemy', 'Alchimie', 'Alchemy', 'p-alchimie', 'recettes-alchimie', 'alchemy-recipes'),
    ('tailoring', 'Couture', 'Tailoring', 'p-couture', 'recettes-couture', 'tailoring-recipes'),
    ('leatherworking', 'Travail du cuir', 'Leatherworking', 'p-cuir', 'recettes-travail-du-cuir', 'leatherworking-recipes'),
    ('enchanting', 'Enchantement', 'Enchanting', 'p-joaillerie', 'recettes-enchantement', 'enchanting-recipes'),
    ('herbalism', 'Herboristerie', 'Herbalism', 'p-herbes', 'recettes-herboristerie', 'herbalism-recipes'),
    ('mining', 'Minage', 'Mining', 'p-minage', 'recettes-minage', 'mining-recipes'),
    ('engineering', 'Ingénierie', 'Engineering', 'p-menuiserie', 'recettes-ingenierie', 'engineering-recipes'),
    ('skinning', 'Dépeçage', 'Skinning', '', 'recettes-depecage', 'skinning-recipes'),
    ('cooking', 'Cuisine', 'Cooking', '', 'recettes-cuisine', 'cooking-recipes'),
    ('first-aid', 'Secourisme', 'First Aid', '', 'recettes-secourisme', 'first-aid-recipes'),
    ('fishing', 'Pêche', 'Fishing', '', 'recettes-peche', 'fishing-recipes'),
]
MAT_PAGES = {'objets': ('materiaux-objets-utilises', 'materials-items-used'), 'divers': ('materiaux-composants-divers', 'materials-other-reagents'),
             'viandes': ('materiaux-viandes-ingredients', 'materials-meat-ingredients'), 'cuirs': ('materiaux-cuirs-peaux', 'materials-leather-hides'),
             'minerais': ('materiaux-minerais-barres-pierres', 'materials-ore-bars-stone'), 'elements': ('materiaux-elements-enchantement', 'materials-elemental-enchanting'),
             'pieces': ('materiaux-pieces-ingenierie', 'materials-engineering-parts'), 'herbes': ('materiaux-herbes', 'materials-herbs'), 'tissus': ('materiaux-tissus', 'materials-cloth')}

def wjson(rel, obj):
    p = W / rel
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    if not p.exists() or p.read_text('utf-8') != s: p.write_text(s, 'utf-8')
    return len(s)

# ------------------------------------------------------------------ données
def zone_names():
    m = json.loads((W / 'data/zones/bestiaire-manifest.json').read_text('utf-8'))
    out = {}
    for key, z in m['zones'].items():
        names = {}
        for lang in ('fr', 'en'):
            f = W / z['href'][lang] / 'index.html'
            n = key
            if f.exists():
                h1 = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text('utf-8'), re.S)
                if h1: n = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1)).strip())
            names[lang] = n
        out[key] = dict(fr=names['fr'], en=names['en'], file=z['file'], ui=z['uiMap'], href=z['href'])
    return out

def fiche_index(lang):
    d = W / lang / ('objets' if lang == 'fr' else 'items')
    out = {}
    for x in d.iterdir():
        m = re.search(r'-(\d+)$', x.name)
        if m and (x / 'index.html').exists(): out[int(m.group(1))] = f'{lang}/{d.name}/{x.name}/'
    return out

def two(n):
    fr = n.get('fr') or n.get('en') or ''
    en = n.get('en') or fr
    return fr, (0 if en == fr else en)  # 0 : nom anglais identique

def build_world_loot(zones):
    fr_f, en_f = fiche_index('fr'), fiche_index('en')
    zkeys = sorted(zones, key=lambda k: zones[k]['fr'].lower())
    zi = {k: i for i, k in enumerate(zkeys)}
    rows, classes, items_out, npcs_out = [], {}, {}, {}
    labels = None
    for k in zkeys:
        d = json.loads((W / 'data/zones' / zones[k]['file']).read_text('utf-8'))
        labels = labels or d['labels']
        items, npcs = d['items'], {n['id']: n for n in d['npcs']}
        for w in d['worldLoot']:
            iid = w['itemId']
            it = items[str(iid)]
            if iid not in items_out:
                ic = re.search(r'(\d+)', it.get('icon') or '')
                items_out[iid] = [*two(it['name']), it.get('quality'), it.get('classId'),
                                  fr_f[iid].split('/')[-2] if iid in fr_f else '', en_f[iid].split('/')[-2] if iid in en_f else '', int(ic.group(1)) if ic else 0]
                cid = it.get('classId')
                classes[cid] = classes.get(cid, 0)
            classes[it.get('classId')] += 1
            mons = sorted(w['monsters'], key=lambda m: -(m.get('rate') or 0))
            src = []
            for m in mons[:3]:
                if m['npcId'] not in npcs: continue
                npcs_out.setdefault(m['npcId'], list(two(npcs[m['npcId']]['name'])))
                src.append([m['npcId'], m.get('rate'), m.get('drops'), m.get('kills')])
            rows.append([iid, zi[k], w.get('weightedObservedRate'), w.get('drops'), w.get('kills'), w.get('levelMin'), w.get('levelMax'), src, len(mons)])
    zl = [[k, zones[k]['fr'], zones[k]['en'], zones[k]['href']['fr'], zones[k]['href']['en']] for k in zkeys]
    cl = {str(c): [labels['itemClass']['fr'].get(str(c), '?'), labels['itemClass']['en'].get(str(c), '?'), n] for c, n in classes.items() if c is not None}
    obj = dict(v='491e37', source='data/zones/*-bestiaire.json (worldLoot, taux observés)', count=len(rows), zones=zl, classes=cl,
               quality=labels['quality'], items={str(k): v for k, v in items_out.items()}, npcs={str(k): v for k, v in npcs_out.items()}, rows=rows)
    return obj

def build_farm(zones):
    out = []
    for k in sorted(zones, key=lambda k: zones[k]['fr'].lower()):
        z = zones[k]
        d = json.loads((W / 'data/zones' / z['file']).read_text('utf-8'))
        nodes = []
        for o in d['objects']:
            if o.get('profession') not in ('herb', 'ore'): continue
            pts = [[round(l['x'], 1), round(l['y'], 1)] for l in o.get('locations', []) if l.get('x') is not None and l.get('y') is not None]
            if not pts: continue
            srcs = sorted({l.get('source', '') for l in o['locations']})
            nodes.append([o['id'], o['name'].get('fr') or o['name'].get('en'), o['name'].get('en'), o['profession'], pts, srcs])
        if not nodes: continue
        tiles = sorted((W / 'assets/carte' / str(z['ui'])).glob('r*-c*.webp'))
        rmax = max(int(re.search(r'r(\d+)', t.name).group(1)) for t in tiles) + 1 if tiles else 0
        cmax = max(int(re.search(r'c(\d+)', t.name).group(1)) for t in tiles) + 1 if tiles else 0
        out.append(dict(k=k, fr=z['fr'], en=z['en'], ui=z['ui'], grid=[rmax, cmax], h=[z['href']['fr'], z['href']['en']], nodes=nodes))
    return dict(v='491e37', source='data/zones/*-bestiaire.json (objets de récolte, positions du client Forever)', zones=out)

def build_professions():
    d = json.loads((ROOT / 'pipeline/data/professions/professions-v46.json').read_text('utf-8'))
    mats = {m['itemId']: m for m in d['materials']}
    idx = []
    for pid, fr, en, ico, dfr, den in PROFS:
        recs = [r for r in d['recipes'] if r['profession'] == pid]
        used = {}
        rows = []
        for r in sorted(recs, key=lambda r: (r.get('skill') or 0, r['name'].get('fr') or '')):
            rg = []
            for g in r.get('reagents') or []:
                m = mats.get(g['itemId'])
                if m:
                    page = re.sub(r'^forever-professions-materials-', '', m.get('pageEntryId') or '')
                    used[g['itemId']] = [m['name'].get('fr') or m['name'].get('en'), m['name'].get('en'), m.get('quality'), page if page in MAT_PAGES else '']
                rg.append([g['itemId'], g.get('qty', 1)])
            a = r.get('acquisition') or {}
            src = (a.get('source') or {})
            rows.append([r['name'].get('fr') or r['name'].get('en'), r['name'].get('en'), r.get('skill'), a.get('kind', 'unknown'),
                         src.get('fr') or '', src.get('en') or '', rg, (r.get('anchor') or {}).get('fr', ''), (r.get('anchor') or {}).get('en', '')])
        acq = {}
        for r in recs: acq[(r.get('acquisition') or {}).get('kind', 'unknown')] = acq.get((r.get('acquisition') or {}).get('kind', 'unknown'), 0) + 1
        wjson(f'data/da-metier-{pid}.json', dict(v='491e37', id=pid, fr=fr, en=en, pages=[f'fr/metiers/{dfr}/', f'en/professions/{den}/'],
                                                 gameVersion=d['gameVersion'], recipes=rows, materials={str(k): v for k, v in used.items()},
                                                 matPages={k: [f'fr/metiers/{a}/', f'en/professions/{b}/'] for k, (a, b) in MAT_PAGES.items()}))
        idx.append(dict(id=pid, fr=fr, en=en, n=len(recs), acq=acq))
    return idx, d['gameVersion']

# ------------------------------------------------------------------ fragments communs
def zone_select_links(lang, pre, zones):
    lst = ''.join(f'<li><a href="{pre}{z["href"][lang]}">{esc(z[lang])}</a></li>' for z in sorted(zones.values(), key=lambda z: z[lang].lower()))
    return f'<details class="wk-da-select"><summary>{T5[lang]["all_zones"]}</summary><ul class="is-scroll">{lst}</ul></details>'

def type_tiles(lang, pre):
    t = dp.L[lang]
    return ''.join(f'<a class="wk-da-type" href="{pre}{lang}/{href}">{pic(pre, ico, 76, 45, "wk-da-type-ico")}<span>{esc(lab)}</span></a>' for ico, lab, href in t['tiles'])

def type_select_links(lang, pre):
    t = dp.L[lang]
    return f'<details class="wk-da-select"><summary>{t["all_types"]}</summary><ul>' + ''.join(f'<li><a href="{pre}{lang}/{href}">{esc(lab)}</a></li>' for _, lab, href in t['tiles']) + '</ul></details>'

def filters_nav(lang, pre, zones, order=('zone', 'type'), hid='da-f5-title'):
    """Colonne « Filtres de recherche » des maquettes 07/08/10/15 : liens réels (zones publiées, rubriques)."""
    u = T5[lang]
    zone = (f'<div class="wk-da-subpanel"><p class="wk-da-subhead">{pic(pre, "side-zones", 46, 40, "wk-da-subico")}{u["zone"]}</p>'
            f'{zone_select_links(lang, pre, zones)}{pic(pre, "paysage-zone", 367, 131, "wk-da-subimg")}</div>')
    typ = (f'<div class="wk-da-subpanel"><p class="wk-da-subhead">{pic(pre, "side-livre", 59, 47, "wk-da-subico")}{u["type"]}</p>'
           f'{type_select_links(lang, pre)}<div class="wk-da-types">{type_tiles(lang, pre)}</div></div>')
    parts = {'zone': zone, 'type': typ}
    return (f'<aside class="wk-da-side wk-da-frame is-filters" aria-labelledby="{hid}">{ribbon(dp.L[lang]["filters"], "h2", hid)}'
            + ''.join(parts[k] for k in order) + '</aside>')

# ------------------------------------------------------------------ pages
def page_outils(lang, pre, zones):
    u, dd = T5[lang], DIRS[lang]
    cards = ''.join(f'<li><a class="wk-da-tcard" href="{pre}{lang}/{dd[key]}">{pic(pre, "o-" + img, 274, 126, "wk-da-tcard-img")}'
                    f'<span class="wk-da-tcard-lab">{pic(pre, "oi-" + img, 32, 32, "wk-da-tcard-ico")}<span>{esc(lab)}</span></span></a></li>' for img, lab, key in u['cards'])
    return (f'<div class="wk-da-layout is-2col is-outils">{filters_nav(lang, pre, zones)}'
            f'<section class="wk-da-mainpanel wk-da-frame" aria-labelledby="da-o-title">{ribbon(u["outils_t"], "h2", "da-o-title")}'
            f'{pic(pre, "o-banniere", 1180, 113, "wk-da-banner", lazy=False)}<ul class="wk-da-toolcards">{cards}</ul></section></div>')

def page_loot(lang, pre, zones, wl):
    u = T5[lang]
    zopts = ''
    counts = {}
    for r in wl['rows']: counts[r[1]] = counts.get(r[1], 0) + 1
    for i, z in enumerate(wl['zones']):
        zopts += f'<option value="{i}">{esc(z[1] if lang == "fr" else z[2])} ({fmt(counts.get(i, 0), lang)})</option>'
    copts = ''.join(f'<option value="{c}">{esc(v[0] if lang == "fr" else v[1])} ({fmt(v[2], lang)})</option>'
                    for c, v in sorted(wl['classes'].items(), key=lambda kv: -kv[1][2]))  # nombre d'entrées
    side = (f'<aside class="wk-da-side wk-da-frame is-filters" aria-labelledby="da-wf-title">{ribbon(dp.L[lang]["filters"], "h2", "da-wf-title")}'
            f'<div class="wk-da-subpanel"><label class="wk-da-subhead" for="wk-da-wzone">{pic(pre, "side-zones", 46, 40, "wk-da-subico")}{u["zone"]}</label>'
            f'<select id="wk-da-wzone" class="wk-da-nselect" data-wk-da-wzone><option value="">{u["all_zones"]}</option>{zopts}</select>'
            f'{pic(pre, "paysage-zone", 367, 131, "wk-da-subimg")}</div>'
            f'<div class="wk-da-subpanel"><label class="wk-da-subhead" for="wk-da-wtype">{pic(pre, "side-livre", 59, 47, "wk-da-subico")}{u["type"]}</label>'
            f'<select id="wk-da-wtype" class="wk-da-nselect" data-wk-da-wtype><option value="">{u["all_types"]}</option>{copts}</select>'
            f'<div class="wk-da-types">{type_tiles(lang, pre)}</div></div></aside>')
    head = (f'<div class="wk-da-lt-head is-3" role="presentation"><span>{pic(pre, "l-objet", 36, 36, "wk-da-lt-ico")}{u["col_obj"]}</span>'
            f'<span>{pic(pre, "l-source", 36, 36, "wk-da-lt-ico")}{u["col_src"]}</span><span>{pic(pre, "w-prov", 34, 37, "wk-da-lt-ico")}{u["col_prov"]}</span></div>')
    return (f'<div class="wk-da-layout is-2col is-wloot" data-wk-da-wloot data-lang="{lang}" data-data="{pre}data/da-world-loot.json" data-pre="{pre}">{side}'
            f'<section class="wk-da-mainpanel wk-da-frame" aria-labelledby="da-w-title">{ribbon(u["loot_t"], "h2", "da-w-title")}'
            f'{pic(pre, "w-banniere", 1160, 133, "wk-da-banner", lazy=False)}'
            f'<div class="wk-da-wbox">{head}<p class="wk-da-bstatus" data-wk-da-wstatus role="status" aria-live="polite"></p>'
            f'<div class="wk-da-wrows" data-wk-da-wrows></div>'
            f'<div class="wk-da-empty" data-wk-da-wempty>{pic(pre, "w-gemme", 92, 93, "wk-da-empty-img")}<p class="wk-da-empty-t">{u["loot_empty_t"]}</p>'
            f'<p class="wk-da-empty-p">{u["loot_empty_p"]} <span class="wk-da-wcount">{fmt(wl["count"], lang)} {"entrées documentées" if lang == "fr" else "documented entries"}.</span></p>'
            f'<span class="wk-da-orn2" aria-hidden="true"></span></div>'
            f'<button type="button" class="wk-da-outline wk-da-bmore" data-wk-da-wmore hidden></button></div></section></div>')

def page_prof(lang, pre, zones, idx, gv):
    u = T5[lang]
    by = {p['id']: p for p in idx}
    def btn(pid, fr, en, ico, dfr, den, small=False):
        href = f'{pre}{lang}/{"metiers/" + dfr if lang == "fr" else "professions/" + den}/'
        n = by[pid]['n']
        lab = fr if lang == 'fr' else en
        ic = pic(pre, ico, 66, 52, 'wk-da-prof-ico') if ico else ''
        return (f'<li><a class="wk-da-prof{" is-small" if small else ""}" href="{href}" data-wk-da-prof="{pid}" aria-pressed="false">{ic}'
                f'<span class="wk-da-prof-n">{esc(lab)}</span><span class="wk-da-prof-c">{fmt(n, lang)}</span></a></li>')
    main8 = ''.join(btn(*p) for p in PROFS if p[3])
    more = ''.join(btn(*p, small=True) for p in PROFS if not p[3])
    total = sum(p['n'] for p in idx)
    side = filters_nav(lang, pre, zones, order=('type', 'zone'), hid='da-pf-title')
    note = (f'{fmt(total, lang)} recettes relevées dans le client Forever {gv}.' if lang == 'fr' else f'{fmt(total, lang)} recipes read from the Forever client {gv}.')
    return (f'<div class="wk-da-layout is-3col is-prof" data-wk-da-profs data-lang="{lang}" data-data="{pre}data/" data-pre="{pre}">{side}'
            f'<section class="wk-da-side wk-da-frame is-profidx" aria-labelledby="da-pi-title">{ribbon(u["prof_t"], "h2", "da-pi-title")}'
            f'<ul class="wk-da-proflist">{main8}</ul><p class="wk-da-subhead is-more">{u["prof_more"]}</p><ul class="wk-da-proflist is-more">{more}</ul></section>'
            f'<section class="wk-da-mainpanel wk-da-frame is-profmain" aria-labelledby="da-pr-title">{ribbon(u["prof_r"], "h2", "da-pr-title")}'
            f'<div class="wk-da-profview" data-wk-da-profview><div class="wk-da-hero">{pic(pre, "p-atelier", 826, 347, "wk-da-hero-img", lazy=False)}'
            f'<div class="wk-da-hero-txt"><p class="wk-da-empty-t">{u["prof_empty_t"]}</p><p class="wk-da-empty-p">{u["prof_empty_p"]}</p>'
            f'<p class="wk-da-note">{note}</p><span class="wk-da-orn2" aria-hidden="true"></span></div></div></div></section></div>')

def page_farm(lang, pre, farm):
    u = T5[lang]
    herb, ore = {}, {}
    for z in farm['zones']:
        for n in z['nodes']:
            (herb if n[3] == 'herb' else ore).setdefault(n[1] if lang == 'fr' else n[2], 0)
            (herb if n[3] == 'herb' else ore)[n[1] if lang == 'fr' else n[2]] += len(n[4])
    ropts = (f'<option value="herb">{u["herbs"]}</option><option value="ore">{u["ores"]}</option>'
             f'<optgroup label="{u["herbs"]}">' + ''.join(f'<option value="n:{esc(k)}">{esc(k)}</option>' for k in sorted(herb, key=str.lower)) + '</optgroup>'
             f'<optgroup label="{u["ores"]}">' + ''.join(f'<option value="n:{esc(k)}">{esc(k)}</option>' for k in sorted(ore, key=str.lower)) + '</optgroup>')
    tiles = ''
    for ico, lab, kind in u['res_tiles']:
        if kind:
            tiles += f'<button type="button" class="wk-da-type is-res" data-wk-da-res="{kind}" aria-pressed="false" title="{esc(lab)}">{pic(pre, "r-" + ico, 68, 66, "wk-da-type-ico")}<span>{esc(lab)}</span></button>'
        else:
            tiles += (f'<span class="wk-da-type is-res is-nd" title="{esc(lab)} : {u["nd"]}">{pic(pre, "r-" + ico, 68, 66, "wk-da-type-ico")}'
                      f'<span>{esc(lab)}</span><small>{u["nd"]}</small></span>')
    zopts = ''.join(f'<option value="{z["k"]}">{esc(z[lang])}</option>' for z in farm['zones'])
    side = (f'<aside class="wk-da-side wk-da-frame is-filters" aria-labelledby="da-rf-title">{ribbon(dp.L[lang]["filters"], "h2", "da-rf-title")}'
            f'<div class="wk-da-subpanel"><label class="wk-da-subhead" for="wk-da-rres">{pic(pre, "side-metiers", 46, 40, "wk-da-subico")}{u["res"]}</label>'
            f'<select id="wk-da-rres" class="wk-da-nselect" data-wk-da-rres><option value="">{u["all_res"]}</option>{ropts}</select>'
            f'<div class="wk-da-types is-res">{tiles}</div></div>'
            f'<div class="wk-da-subpanel"><label class="wk-da-subhead" for="wk-da-rzone">{pic(pre, "side-zones", 46, 40, "wk-da-subico")}{u["zone"]}</label>'
            f'<select id="wk-da-rzone" class="wk-da-nselect" data-wk-da-rzone><option value="">{u["all_zones"]}</option>{zopts}</select>'
            f'{pic(pre, "paysage-zone", 367, 131, "wk-da-subimg")}</div></aside>')
    return (f'<div class="wk-da-layout is-3col is-farm" data-wk-da-farm data-lang="{lang}" data-data="{pre}data/da-farm.json" data-pre="{pre}">{side}'
            f'<section class="wk-da-side wk-da-frame is-itin" aria-labelledby="da-ri-title">{ribbon(u["itin"], "h2", "da-ri-title")}'
            f'<div class="wk-da-itin" data-wk-da-itin><div class="wk-da-empty">{pic(pre, "r-itineraire", 297, 175, "wk-da-empty-img")}'
            f'<p class="wk-da-empty-t">{u["farm_empty_t"]}</p><p class="wk-da-empty-p">{u["farm_empty_p"]}</p><span class="wk-da-orn2" aria-hidden="true"></span></div></div>'
            f'<button type="button" class="wk-da-genbtn" data-wk-da-gen disabled>{u["gen"]}</button></section>'
            f'<section class="wk-da-mainpanel wk-da-frame is-topo" aria-labelledby="da-rc-title">{ribbon(u["carte"], "h2", "da-rc-title")}'
            f'<div class="wk-da-topo" data-wk-da-topo>{pic(pre, "r-carte", 856, 532, "wk-da-topo-img", lazy=False)}</div></section></div>')

def page_favoris(lang, pre):
    u = T5[lang]
    return (f'<div class="wk-da-layout is-2col is-favs"><aside class="wk-da-side wk-da-frame is-filters" aria-labelledby="da-fs-title">{ribbon(u["fav_side"], "h2", "da-fs-title")}'
            f'<div class="wk-da-subpanel"><p class="wk-da-subhead">{pic(pre, "side-livre", 59, 47, "wk-da-subico")}{u["fav_t"]} <span data-wk-da-favcount></span></p>'
            f'<nav aria-label="{u["fav_side"]}"><ul class="wk-da-sidelist" data-wk-da-favcats></ul></nav><p class="wk-da-note">{u["fav_note"]}</p></div>'
            f'{pic(pre, "a-cote", 306, 198, "wk-da-subimg")}</aside>'
            f'<section class="wk-da-mainpanel wk-da-frame" aria-labelledby="da-fv-title">{ribbon(u["fav_t"], "h2", "da-fv-title")}'
            f'{pic(pre, "o-banniere", 1180, 113, "wk-da-banner", lazy=False)}'
            f'<div class="wk-da-favbox" data-wk-da-favoris data-empty-t="{esc(u["fav_empty_t"])}" data-empty-p="{esc(u["fav_how"])}" data-empty-img="{pre}assets/da-maquettes/vide-parchemin">'
            f'<div class="wk-da-empty">{pic(pre, "vide-parchemin", 286, 171, "wk-da-empty-img")}<p class="wk-da-empty-t">{u["fav_empty_t"]}</p>'
            f'<p class="wk-da-empty-p">{u["fav_how"]}</p><span class="wk-da-orn2" aria-hidden="true"></span></div></div></section></div>')

# ------------------------------------------------------------------ fabrication des pages neuves
def strip_current(header):
    header = re.sub(r'<li class="wk-item is-current">', '<li class="wk-item">', header)
    header = header.replace(' aria-current="true"', '').replace(' aria-current="page"', '')
    return header

def new_page(lang, key, title, desc, blk, kind):
    fr_dir, en_dir = PAGES[key]
    rel = f'{lang}/{fr_dir if lang == "fr" else en_dir}/index.html'
    alt = f'{"en" if lang == "fr" else "fr"}/{en_dir if lang == "fr" else fr_dir}/'
    tpl = (W / ('fr/encyclopedie/index.html' if lang == 'fr' else 'en/encyclopedia/index.html')).read_text('utf-8')
    head = tpl[:tpl.find('<body')]
    me = f'{lang}/{fr_dir if lang == "fr" else en_dir}/'
    frp = f'fr/{fr_dir}/'; enp = f'en/{en_dir}/'
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://wowkipedia.com/{me}">', head)
    head = re.sub(r'<link rel="alternate" hreflang="fr" href="[^"]*">', f'<link rel="alternate" hreflang="fr" href="https://wowkipedia.com/{frp}">', head)
    head = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', f'<link rel="alternate" hreflang="en" href="https://wowkipedia.com/{enp}">', head)
    head = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', f'<link rel="alternate" hreflang="x-default" href="https://wowkipedia.com/{frp}">', head)
    head = re.sub(r'<title>.*?</title>', f'<title>{esc(title)} — Wowkipedia</title>', head)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', head)
    b = tpl.find('<body'); m = tpl.find('<main id="main-content"')
    body_open = tpl[b:tpl.find('>', b) + 1]
    header = tpl[tpl.find('>', b) + 1:m]
    header = re.sub(re.escape(B0) + r'.*?' + re.escape(B1) + r'\n?', '', header, flags=re.S)
    header = strip_current(header)
    header = re.sub(r'(class="wk-lang" href=")[^"]*(")', lambda mm: mm.group(1) + '../../' + alt + mm.group(2), header)
    body_open = f'<body class="wk-elite-ency v2 v39 wk-da-page wk-da-hub wk-da-p-{kind}">'
    tail = tpl[tpl.find('</main>'):]
    crumbs = (f'<nav class="v2-crumbs wk-da-crumbs" aria-label="{"Fil d’Ariane" if lang == "fr" else "Breadcrumb"}"><ol><li><a href="../../{lang}/">{T5[lang]["crumbs_home"]}</a></li>'
              + (f'<li><a href="../../{lang}/{"outils" if lang == "fr" else "tools"}/">{T5[lang]["tools"]}</a></li>' if key != 'outils' else '')
              + f'<li><span aria-current="page">{esc(title)}</span></li></ol></nav>')
    main = (f'<main id="main-content" tabindex="-1">{P0}{blk}{P1}<div class="wk-da-hubfoot">{crumbs}'
            f'<h1 id="page-title" class="visually-hidden">{esc(title)}</h1></div>\n')
    s = head + body_open + header + main + tail
    p = W / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    old = p.read_text('utf-8') if p.exists() else ''
    p.write_text(s, 'utf-8')
    db.apply(p)
    return p.read_text('utf-8') != old

def compose_existing(rel, blk, kind):
    p = W / rel
    s = p.read_text('utf-8'); s0 = s
    s = re.sub(re.escape(P0) + r'.*?' + re.escape(P1), '', s, flags=re.S)
    m = re.search(r'<main id="main-content"[^>]*>(\s*<fieldset class="wk-ds-density".*?</fieldset>)?', s, re.S)
    s = s[:m.end()] + P0 + blk + P1 + s[m.end():]
    s = dp.add_body(s, 'wk-da-page'); s = dp.add_body(s, 'wk-da-p-' + kind)
    if s != s0: p.write_text(s, 'utf-8'); return True
    return False

def community_filters(zl):
    """Colonne « Filtres de recherche » de la maquette 15 pour /account/ (gabarit Flask inclus, chemins absolus)."""
    blk = filters_nav('fr', '/', zl, order=('zone', 'type'), hid='da-af-title')
    out = ROOT / 'community/templates/_da_filtres.html'
    txt = '{# Généré par outils/etape22/da_lot5.py (maquette 15) : liens réels vers les zones et rubriques du wiki. #}\n' + blk + '\n'
    if not out.exists() or out.read_text('utf-8') != txt: out.write_text(txt, 'utf-8')

def main():
    zones = zone_names()
    zl = {k: dict(fr=v['fr'], en=v['en'], href=v['href']) for k, v in zones.items()}
    community_filters(zl)
    wl = build_world_loot(zones)
    print('world loot', wl['count'], 'octets', wjson('data/da-world-loot.json', wl))
    farm = build_farm(zones)
    print('farm zones', len(farm['zones']), 'octets', wjson('data/da-farm.json', farm))
    idx, gv = build_professions()
    print('métiers', sum(p['n'] for p in idx))
    n = 0
    for lang in ('fr', 'en'):
        pre = '../../'
        u = T5[lang]
        n += new_page(lang, 'outils', u['outils_h1'], u['outils_d'], page_outils(lang, pre, zl), 'outils')
        n += new_page(lang, 'loot', u['loot_h1'], u['loot_d'], page_loot(lang, pre, zl, wl), 'wloot')
        n += new_page(lang, 'farm', u['farm_h1'], u['farm_d'], page_farm(lang, pre, farm), 'farm')
        n += new_page(lang, 'favoris', u['fav_h1'], u['fav_d'], page_favoris(lang, pre), 'favoris')
        n += compose_existing(PROF_PAGES[lang], page_prof(lang, pre, zl, idx, gv), 'prof')
        db.apply(W / PROF_PAGES[lang])
    print('pages', n)

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""V49 MM1 — couche de données de l'atlas (marqueurs unifiés).

Réutilise uniquement des sources déjà présentes (aucun nouvel audit, aucun téléchargement) :
  cartes wiki/assets/carte/*/donnees.json (repères communautaires, « à confirmer »),
  pipeline/data/lots/v42-research/npc-data.json et bestiaire (PNJ, rôles, quelques niveaux),
  leveling-v47 (zones, donjons, liens de fiches), search-index, professions-v46 (formateurs),
  materials.json (noms d'herbes pour classer un nœud déjà nommé),
  et, s'ils sont là, AreaTable (continents, noms de zones du client) et les quêtes du cache V42
  (noms français des PNJ quand un nom distinct existe).

Déduplication par identifiant stable (npc:ID, object:ID, npcslug:slug, zone:slug, instance:slug).
Une entité + plusieurs positions = un seul enregistrement, champ locations[].
Mise à jour différentielle : empreinte SHA-256 par source, par marqueur et par paquet de zone ;
--check recalcule et compare. Rien n'est inventé : champ manquant = unavailable.
"""
import hashlib, json, os, re, sys, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'pipeline/data/atlas'
CATALOG = OUT / 'atlas-v49.json'
MARKERS = OUT / 'markers-v49.json'
ZDIR = OUT / 'zones'
TOOLS = Path(os.environ.get('WK_CLIENT_TOOLS', '/workspace/wowkipedia-v21-elite/collections-v41/outils'))
AREA = Path(os.environ.get('WK_AREA_TABLE', '/workspace/wowkipedia-v21-elite/v42-research/db2'))
QUESTS = Path(os.environ.get('WK_QUESTS', '/workspace/wowkipedia-v21-elite/collections-v41/cache/quests'))
SCHEMA, ATLAS_VERSION, BUILD = 'wk-atlas/1', 'forever-70862-1', '1.60.1.70862'

# Taxonomie demandée (t454u). Les catégories sans source restent à 0 : ce n'est pas une invention.
CATEGORIES = [
    ('zone', 'Zone / sous-zone', 'Zone / subzone'),
    ('settlement', 'Ville, village, camp', 'City, village, camp'),
    ('npc', 'PNJ (amical, neutre, hostile)', 'NPC (friendly, neutral, hostile)'),
    ('quest', 'Donneur ou objectif de quête', 'Quest giver or objective'),
    ('creature', 'Créature, rare, élite, boss', 'Creature, rare, elite, boss'),
    ('vendor', 'Vendeur, réparateur', 'Vendor, repair'),
    ('trainer-class', 'Maître de classe', 'Class trainer'),
    ('trainer-prof', 'Maître de métier', 'Profession trainer'),
    ('quartermaster', 'Intendant de faction', 'Faction quartermaster'),
    ('service', 'Banque, hôtel des ventes, auberge, boîte aux lettres', 'Bank, auction house, inn, mailbox'),
    ('transport', 'Maître de vol, bateau, zeppelin, portail', 'Flight master, boat, zeppelin, portal'),
    ('instance', 'Donjon, raid, champ de bataille', 'Dungeon, raid, battleground'),
    ('treasure', 'Coffre, relique, cache', 'Chest, relic, cache'),
    ('resource-ore', 'Gisement (minerai)', 'Ore node'),
    ('resource-herb', 'Plante (herbe)', 'Herb node'),
    ('fishing', 'Zone de pêche', 'Fishing spot'),
    ('skinnable', 'Créature dépeçable', 'Skinnable creature'),
    ('drop-component', 'Composant obtenu sur une créature', 'Creature-dropped component'),
    ('event', 'Événement saisonnier ou mondial', 'Seasonal or world event'),
    ('poi', 'Autre point d’intérêt', 'Other point of interest'),
]

ST_CONF, ST_EST, ST_NA = 'confirmed', 'estimated', 'unavailable'
# estimated = valeur tierce / communautaire, à confirmer en jeu (pas une estimation inventée).


def dump(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=False) + '\n'

EMPTY = (None, [], {}, '', {'min': None, 'max': None}, {'given': [], 'ended': []})

def slim(rec, locations=None):
    """Omet les champs vides pour alléger les paquets, sans perdre un champ renseigné."""
    skip = {'trainer_prof', 'trainer_class', 'sells', '_zone_status'}
    out = {}
    for k, v in rec.items():
        if k in skip:
            continue
        if k == 'locations':
            loc = rec['locations'] if locations is None else locations
            if loc:
                out[k] = loc
            continue
        if v in EMPTY:
            continue
        out[k] = v
    return out



def sha_bytes(b):
    return hashlib.sha256(b if isinstance(b, (bytes, bytearray)) else b.encode()).hexdigest()


def sha_obj(o):
    return sha_bytes(json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=True))


def file_sha(p):
    return sha_bytes(Path(p).read_bytes())


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').casefold().replace('’', "'")).strip()


def parse_level(v):
    if v is None or v == '':
        return None, None
    if isinstance(v, (int, float)):
        n = int(v); return n, n
    s = str(v).strip()
    m = re.match(r'^(\d+)\s*[-–]\s*(\d+)$', s)
    if m:
        a, b = int(m.group(1)), int(m.group(2)); return (a, b) if a <= b else (b, a)
    if s.isdigit():
        n = int(s); return n, n
    return None, None


def load_zone_pages():
    """Carte uiMapID → slugs des pages de zones du wiki (déjà générées)."""
    maps = {}
    for lang, root in (('fr', ROOT / 'wiki/fr/zones'), ('en', ROOT / 'wiki/en/zones')):
        for p in root.glob('*/index.html'):
            m = re.search(r'assets/carte/(\d+)/donnees\.json', p.read_text(encoding='utf-8', errors='replace'))
            if m:
                maps.setdefault(int(m.group(1)), {})[lang] = p.parent.name
    return maps


def load_area():
    """Continents et noms de zones du client, si les DB2 sont déjà là (pas de téléchargement)."""
    out = {'en_to_fr': {}, 'en_to_continent': {}}
    en_p, fr_p = AREA / 'AreaTable.enUS.db2', AREA / 'AreaTable.frFR.db2'
    if not (en_p.exists() and fr_p.exists()):
        return out, False
    sys.path.insert(0, str(TOOLS))
    import db2
    area, areaf = db2.read(str(en_p), 'AreaTable'), db2.read(str(fr_p), 'AreaTable')
    for k, v in area.items():
        name, parent, cid = v.get('AreaName_lang') or '', v.get('ParentAreaID'), v.get('ContinentID')
        if not name:
            continue
        if k in areaf and areaf[k].get('AreaName_lang'):
            out['en_to_fr'].setdefault(name, areaf[k]['AreaName_lang'])
        if parent == 0 and cid in (0, 1):
            out['en_to_continent'].setdefault(name, 'eastern-kingdoms' if cid == 0 else 'kalimdor')
    return out, True


def load_quest_npc_fr():
    """Noms FR des PNJ seulement quand le cache de quêtes (déjà là, V42) donne un nom distinct de l'anglais."""
    if not QUESTS.is_dir():
        return {}, False
    qe, qf = {}, {}
    for f in QUESTS.glob('en-*.json'):
        qe.update({int(k): v for k, v in json.loads(f.read_text()).items()})
    for f in QUESTS.glob('fr-*.json'):
        qf.update({int(k): v for k, v in json.loads(f.read_text()).items()})
    nfr, qnames = {}, {}
    for k, q in qe.items():
        frq = qf.get(k) or {}
        if frq.get('n') and q.get('n'):
            qnames[k] = {'en': q['n'], 'fr': frq['n']}
        elif q.get('n'):
            qnames[k] = {'en': q['n'], 'fr': None}
        for key in ('start', 'ende'):
            a, b = (q.get(key) or {}).get('npc'), (frq.get(key) or {}).get('npc')
            if a and b and a != b:
                nfr.setdefault(a, b)
    return {'npc_fr': nfr, 'quests': qnames}, True


def herb_names(materials):
    return {v['en'] for v in materials.values() if (v.get('fam') or '') == 'Herbe' and v.get('en')}


def classify_object(name, herbs):
    if re.search(r'\b(Vein|Deposit)\b', name):
        return 'resource-ore', 'ore'
    if name in herbs:
        return 'resource-herb', 'herb'
    if re.search(r'(Chest|Footlocker|Lockbox|Coffer)\b', name):
        return 'treasure', 'chest'
    if re.search(r'\bMailbox\b', name):
        return 'service', 'mailbox'
    if re.search(r'\bSchool of\b|^School of\b|Fishing School', name):
        return 'fishing', 'school'
    return 'poi', 'object'


def classify_npc(rec):
    """Catégorie à partir de champs déjà sourcés (ventes, enseignement, titre, rôles de quête). Pas de conjecture sur la faction."""
    name = (rec.get('name') or {}).get('en') or ''
    services = rec.get('services') or []
    if 'flight' in services or re.search(r'^(Gryphon Master|Wind Rider Master|Hippogryph Master|Bat Handler|Flight Master)\b', name):
        return 'transport', 'flight'
    if 'inn' in services or name.startswith('Innkeeper '):
        return 'service', 'inn'
    if 'bank' in services or re.search(r'\bBanker\b', name):
        return 'service', 'bank'
    if 'auction' in services or re.search(r'\bAuctioneer\b', name):
        return 'service', 'auction'
    if 'mailbox' in services:
        return 'service', 'mailbox'
    if rec.get('trainer_prof'):
        return 'trainer-prof', 'profession'
    if rec.get('trainer_class'):
        return 'trainer-class', 'class'
    if rec.get('sells'):
        return 'vendor', 'vendor'
    roles = set()
    for loc in rec.get('locations') or []:
        roles.update(loc.get('roles') or [])
    if roles & {'giver', 'ender'} and not (roles & {'target', 'dropper', 'holder'}):
        return 'quest', 'quest-npc'
    typ = (rec.get('creature_type') or '').lower()
    if rec.get('elite') or typ in ('beast', 'dragonkin', 'elemental', 'demon', 'undead', 'giant', 'critter', 'mechanical', 'totem', 'aberration'):
        return 'creature', typ or 'elite'
    if roles & {'target', 'dropper'}:
        return 'creature', 'quest-objective'
    if roles & {'giver', 'ender'}:
        return 'quest', 'quest-npc'
    return 'npc', None


def st_name(en, fr):
    if en and fr:
        return ST_CONF if False else ST_EST  # filled below with source
    return ST_NA if not en else ST_EST


def field_status(value, source):
    if value is None or value == '' or value == [] or value == {}:
        return ST_NA
    if source in ('client', 'official'):
        return ST_CONF
    return ST_EST


def new_rec(mid, kind, src_id, origin):
    return {
        'id': mid, 'kind': kind, 'src_id': src_id,
        'name': {'en': None, 'fr': None},
        'category': None, 'subcategory': None,
        'level': {'min': None, 'max': None},
        'faction': None, 'access': None, 'subzone': None, 'spawn': None,
        'services': [], 'quests': {'given': [], 'ended': []},
        'items': [], 'recipes': [],
        'elite': None, 'creature_type': None, 'slug': None,
        'locations': [],
        'sheet': None,
        'source': {'origin': origin, 'version': BUILD},
        'flags': [],
        'trainer_prof': False, 'trainer_class': False, 'sells': False,
    }


def add_loc(rec, map_id, slug, x, y, roles, status):
    if x is None or y is None:
        return
    x, y = round(float(x), 2), round(float(y), 2)
    for loc in rec['locations']:
        if loc['map'] == map_id and abs(loc['x'] - x) < 0.05 and abs(loc['y'] - y) < 0.05:
            for r in roles or []:
                if r not in loc['roles']:
                    loc['roles'].append(r)
            return
    rec['locations'].append({'map': map_id, 'zone': slug, 'x': x, 'y': y, 'roles': list(roles or []), 'status': status})


def build():
    src_hashes = {}
    def take(p, key=None):
        p = Path(p)
        if p.exists():
            src_hashes[key or str(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p)] = file_sha(p)
        return p

    maps = load_zone_pages()
    leveling = json.loads(take(ROOT / 'pipeline/data/leveling/leveling-v47.json').read_text())
    npc_data = json.loads(take(ROOT / 'pipeline/data/lots/v42-research/npc-data.json').read_text())
    best_fr = json.loads(take(ROOT / 'pipeline/data/lots/bestiaire/npc-liste-fr.json').read_text())
    best_en = json.loads(take(ROOT / 'pipeline/data/lots/bestiaire/npc-liste-en.json').read_text())
    materials = json.loads(take(ROOT / 'pipeline/data/lots/v42-research/materials.json').read_text())
    prof = json.loads(take(ROOT / 'pipeline/data/professions/professions-v46.json').read_text())
    search = json.loads(take(ROOT / 'wiki/search-index.json').read_text())
    herbs = herb_names(materials)
    area, has_area = load_area()
    qenrich, has_quests = load_quest_npc_fr()
    if has_area:
        src_hashes['AreaTable.enUS.db2'] = file_sha(AREA / 'AreaTable.enUS.db2')
        src_hashes['AreaTable.frFR.db2'] = file_sha(AREA / 'AreaTable.frFR.db2')
    if has_quests:
        src_hashes['quests-cache'] = sha_obj({'n': len(qenrich.get('npc_fr') or {}), 'k': sorted((qenrich.get('npc_fr') or {}).items())[:20]})

    # --- zones (fiches officielles / wiki) ---
    zones_by_slug, zones_by_en, zones_by_map = {}, {}, {}
    for z in leveling['zones']:
        rec = {
            'id': z['id'], 'entry': z['entry'], 'name': {'fr': z['f'], 'en': z['e']}, 'u': z['u'],
            'official': bool(z.get('official')), 'capital': bool(z.get('capital')),
            'map': None, 'continent': area['en_to_continent'].get(z['e']),
        }
        zones_by_slug[z['id']] = rec
        zones_by_en[norm(z['e'])] = rec
        zones_by_en[norm(z['f'])] = rec
    for mid, sl in maps.items():
        rec = zones_by_slug.get(sl.get('fr')) or zones_by_slug.get(sl.get('en'))
        if rec is None:
            # rare : une carte sans fiche leveling — on enregistre le slug, noms plus tard
            rec = {'id': sl.get('fr') or sl.get('en'), 'entry': None, 'name': {'fr': None, 'en': None},
                   'u': {'fr': f"fr/zones/{sl.get('fr')}/" if sl.get('fr') else None, 'en': f"en/zones/{sl.get('en')}/" if sl.get('en') else None},
                   'official': False, 'capital': False, 'map': mid, 'continent': None}
            zones_by_slug[rec['id']] = rec
        rec['map'] = mid
        zones_by_map[mid] = rec
        # complément client : nom FR / continent
        en = rec['name']['en']
        if en and not rec['continent']:
            rec['continent'] = area['en_to_continent'].get(en)
        if en and not rec['name']['fr']:
            rec['name']['fr'] = area['en_to_fr'].get(en)

    # --- index des fiches encyclopédiques ---
    sheets = {}
    for e in search['entries']:
        if e.get('status') != 'published':
            continue
        title = e.get('title') or {}
        for key in filter(None, [title.get('en'), title.get('fr'), e.get('id')]):
            sheets.setdefault(norm(key), {'id': e['id'], 'u': None, 'title': title})
        # urls: from known patterns later; leveling already has u for zones/instances

    def sheet_for(*names, url=None, entry=None):
        if url:
            return {'entry': entry, 'u': url}
        for n in names:
            if n and norm(n) in sheets:
                s = sheets[norm(n)]
                return {'entry': s['id'], 'u': url}
        return None

    records = {}

    def rec_of(mid, **kw):
        if mid not in records:
            records[mid] = new_rec(mid, kw.get('kind'), kw.get('src_id'), kw.get('origin', 'third-party'))
        return records[mid]

    # --- 1. repères des cartes (plusieurs positions → un enregistrement) ---
    pin_files = sorted((ROOT / 'wiki/assets/carte').glob('*/donnees.json'))
    for p in pin_files:
        mid = int(p.parent.name)
        take(p)
        data = json.loads(p.read_text())
        zone = zones_by_map.get(mid)
        slug = zone['id'] if zone else str(mid)
        qmap = data.get('quests') or {}
        for pin in data.get('pins') or []:
            kind, src_id = pin['k'], pin['id']
            rid = f'{kind}:{src_id}'
            rec = rec_of(rid, kind=kind, src_id=src_id, origin='third-party')
            if pin.get('n') and not rec['name']['en']:
                rec['name']['en'] = pin['n']
            add_loc(rec, mid, slug, pin.get('x'), pin.get('y'), pin.get('r') or [], ST_EST)
            q = qmap.get(f'{kind}:{src_id}') or {}
            for key, dest in (('g', 'given'), ('e', 'ended')):
                for title in q.get(key) or []:
                    if title not in rec['quests'][dest]:
                        rec['quests'][dest].append(title)

    # --- 2. npc-data V42 (niveaux, ventes, formateurs, butin, quelques coords) ---
    id_by_slug, id_by_namezone = {}, {}
    for nid, n in npc_data['npcs'].items():
        nid = int(n.get('id') or nid)
        rid = f'npc:{nid}'
        rec = rec_of(rid, kind='npc', src_id=nid, origin='third-party')
        rec['slug'] = n.get('slug') or rec['slug']
        if n.get('name') and not rec['name']['en']:
            rec['name']['en'] = n['name']
        elif n.get('name') and rec['name']['en'] and rec['name']['en'] != n['name'] and n.get('german_only'):
            rec['flags'] = list(set(rec['flags'] + ['german_only']))
        if n.get('german_only'):
            rec['flags'] = list(set(rec['flags'] + ['german_only']))
        a, b = parse_level(n.get('level'))
        if a is not None and rec['level']['min'] is None:
            rec['level'] = {'min': a, 'max': b}
        if n.get('elite') is not None:
            rec['elite'] = bool(n['elite'])
        if n.get('type'):
            rec['creature_type'] = n['type']
        if n.get('sells'):
            rec['sells'] = True
            rec['items'] = [{'name': s.get('n') if isinstance(s, dict) else str(s), 'status': ST_EST} for s in (n['sells'] if isinstance(n['sells'], list) else [])][:40]
        if n.get('teaches'):
            rec['recipes'] = [{'name': t.get('n') if isinstance(t, dict) else str(t), 'status': ST_EST} for t in n['teaches'][:40]]
            names = ' '.join(t.get('n', '') if isinstance(t, dict) else str(t) for t in n['teaches']).lower()
            if re.search(r'apprentice|journeyman|expert|artisan|master |leatherworking|blacksmith|alchemy|herbalism|mining|tailoring|engineering|enchanting|skinning|cooking|first aid|fishing', names):
                rec['trainer_prof'] = True
            else:
                rec['trainer_class'] = True
        if n.get('loot'):
            if not rec['items']:
                rec['items'] = [{'name': L.get('n') if isinstance(L, dict) else str(L), 'status': ST_EST} for L in n['loot'][:20]]
        z = n.get('zone') or n.get('coord_zone')
        zr = zones_by_en.get(norm(z)) if z else None
        if n.get('coord') and zr and zr.get('map'):
            xy = n['coord']
            if isinstance(xy, (list, tuple)) and len(xy) >= 2:
                add_loc(rec, zr['map'], zr['id'], xy[0], xy[1], [], ST_EST)
        if rec['slug']:
            id_by_slug[rec['slug']] = nid
        if n.get('name') and z:
            id_by_namezone[(norm(n['name']), norm(z))] = nid

    # cartes V42 (faction + xy par nom)
    for zname, rows in (npc_data.get('maps') or {}).items():
        zr = zones_by_en.get(norm(zname))
        for r in rows or []:
            nm, xy, fac = r.get('name'), r.get('xy'), r.get('faction')
            if not nm:
                continue
            nid = id_by_namezone.get((norm(nm), norm(zname)))
            rec = records.get(f'npc:{nid}') if nid else None
            if rec is None:
                # pas d'id numérique : on ne crée pas de doublon ; on attend le bestiaire
                continue
            if fac and not rec['faction']:
                rec['faction'] = {'Alliance': 'alliance', 'Horde': 'horde'}.get(fac, fac.lower() if isinstance(fac, str) else None)
            if xy and zr and zr.get('map'):
                add_loc(rec, zr['map'], zr['id'], xy[0], xy[1], [], ST_EST)

    # formateurs de métiers (V46)
    for t in prof.get('trainers') or []:
        nid = t.get('npcId')
        if not nid:
            continue
        rec = rec_of(f'npc:{int(nid)}', kind='npc', src_id=int(nid), origin='third-party')
        rec['trainer_prof'] = True
        if t.get('name') and not rec['name']['en']:
            rec['name']['en'] = t['name']
        if t.get('nameOnlyInGerman'):
            rec['flags'] = list(set(rec['flags'] + ['german_only']))

    # --- 3. listes bestiaire (slug, zone, parfois niveau) ---
    for fr, en in zip(best_fr, best_en):
        slug, name_en, zone_en, zone_fr = en[0], en[1], en[3], fr[3]
        level, roles = en[4] or fr[4], en[5] or fr[5]
        nid = id_by_slug.get(slug) or id_by_namezone.get((norm(name_en), norm(zone_en))) or id_by_namezone.get((norm(name_en), norm(zone_fr)))
        if nid:
            rec = rec_of(f'npc:{nid}', kind='npc', src_id=nid, origin='third-party')
        else:
            rec = rec_of(f'npcslug:{slug}', kind='npc', src_id=slug, origin='third-party')
        rec['slug'] = slug
        if name_en and not rec['name']['en']:
            rec['name']['en'] = name_en
        a, b = parse_level(level)
        if a is not None and rec['level']['min'] is None:
            rec['level'] = {'min': a, 'max': b}
        if 'l' in (roles or '') and not rec['trainer_prof'] and not rec['sells']:
            rec['trainer_class'] = rec['trainer_class'] or ('h' not in roles)
        if 'h' in (roles or ''):
            rec['sells'] = True
        if 'l' in (roles or '') and rec['trainer_prof'] is False and rec.get('recipes'):
            pass

    # --- noms FR depuis le cache de quêtes (déjà extrait en V42, pas un nouveau corpus) ---
    npc_fr = (qenrich or {}).get('npc_fr') or {}
    for rec in records.values():
        en = rec['name']['en']
        if en and not rec['name']['fr'] and en in npc_fr:
            rec['name']['fr'] = npc_fr[en]
            rec['flags'] = list(set(rec['flags'] + ['name_fr_from_quests']))

    # --- 4. zones et donjons comme enregistrements (une fiche, pas de doublon) ---
    for z in zones_by_slug.values():
        rid = f"zone:{z['id']}"
        rec = rec_of(rid, kind='zone', src_id=z['id'], origin='official')
        rec['name'] = {'en': z['name']['en'], 'fr': z['name']['fr']}
        rec['category'] = 'settlement' if z.get('capital') else 'zone'
        rec['subcategory'] = 'capital' if z.get('capital') else ('subzone' if z.get('map') is None else 'zone')
        rec['sheet'] = {'entry': z.get('entry'), 'u': z.get('u')} if z.get('u') else None
        rec['source'] = {'origin': 'official', 'version': BUILD}
        rec['map'] = z.get('map')
        rec['continent'] = z.get('continent')
        # pas de coordonnées de centroïde (aucune source) : locations reste vide
        rec['_zone_status'] = ST_CONF if z['name']['en'] and z['name']['fr'] else ST_NA

    for d in leveling['dungeons']:
        rid = f"instance:{d['id']}"
        rec = rec_of(rid, kind='instance', src_id=d['id'], origin='official' if d.get('status') == 'official' else 'third-party')
        rec['name'] = {'en': d['e'], 'fr': d['f']}
        rec['category'] = 'instance'
        rec['subcategory'] = d.get('basis') or 'dungeon'
        rec['level'] = {'min': (d.get('levels') or [None, None])[0], 'max': (d.get('levels') or [None, None])[-1]}
        rec['sheet'] = {'entry': d.get('entry'), 'u': d.get('u')}
        rec['source'] = {'origin': rec['source']['origin'], 'version': BUILD, 'level_status': d.get('status')}
        rec['access'] = f"{d.get('players')} players" if d.get('players') else None

    # --- classification + statuts de champs ---
    for rec in records.values():
        if rec['kind'] == 'object':
            rec['category'], rec['subcategory'] = classify_object(rec['name']['en'] or '', herbs)
        elif rec['kind'] in ('zone', 'instance'):
            pass
        else:
            rec['category'], rec['subcategory'] = classify_npc(rec)
        # fiche : Onyxia et pages déjà liées
        if rec['sheet'] is None:
            rec['sheet'] = sheet_for(rec['name']['en'], rec['name']['fr'])
        rec['services'] = sorted({s for s in (
            'vendor' if rec['sells'] else None,
            'profession-trainer' if rec['trainer_prof'] else None,
            'class-trainer' if rec['trainer_class'] else None,
            rec['subcategory'] if rec['category'] == 'service' else None,
            rec['subcategory'] if rec['category'] == 'transport' else None,
        ) if s})
        # nettoyage des aides internes avant sérialisation
        origin = rec['source']['origin']
        rec['fields'] = {
            'name_en': field_status(rec['name']['en'], origin if rec['kind'] in ('zone', 'instance') else 'third-party'),
            'name_fr': field_status(rec['name']['fr'], 'official' if rec['kind'] in ('zone', 'instance') else ('third-party' if rec['name']['fr'] else 'none')),
            'coords': ST_EST if rec['locations'] else ST_NA,
            'level': field_status(rec['level']['min'], origin if rec['kind'] == 'instance' and rec['source'].get('level_status') == 'official' else 'third-party'),
            'faction': field_status(rec['faction'], 'third-party'),
            'subzone': ST_NA,
            'spawn': ST_NA,
            'access': field_status(rec['access'], origin),
            'sheet': field_status(rec['sheet'], 'official' if rec['sheet'] else 'none'),
        }
        # statut global : confirmed seulement si l'entité et ses positions (s'il y en a) sont officielles/client
        if rec['kind'] in ('zone', 'instance') and rec['source']['origin'] == 'official' and rec['name']['fr'] and rec['name']['en']:
            rec['status'] = ST_CONF
        elif rec['locations'] or rec['name']['en']:
            rec['status'] = ST_EST
        else:
            rec['status'] = ST_NA
        rec['source'] = {'origin': rec['source']['origin'], 'version': BUILD,
                         'credit': 'Données du client et sources officielles Blizzard' if rec['source']['origin'] in ('client', 'official')
                         else 'Données communautaires, à confirmer en jeu.'}

    # retirer les clés techniques
    for rec in records.values():
        for k in ('trainer_prof', 'trainer_class', 'sells', '_zone_status'):
            rec.pop(k, None)
        rec['locations'].sort(key=lambda L: (L['map'] or 0, L['x'], L['y']))
        rec['quests']['given'] = sorted({t for t in rec['quests']['given'] if t})
        rec['quests']['ended'] = sorted({t for t in rec['quests']['ended'] if t})

    # --- paquets par zone + couverture ---
    by_zone = collections.defaultdict(list)
    for rec in records.values():
        maps_present = {L['map'] for L in rec['locations'] if L.get('map') is not None}
        if rec['kind'] == 'zone' and rec.get('map') is not None:
            maps_present.add(rec['map'])
        for m in maps_present:
            by_zone[m].append(rec['id'])
        if not maps_present:
            by_zone[None].append(rec['id'])

    def coverage_bucket(ids):
        rows = [records[i] for i in ids]
        n = len(rows)
        if not n:
            return {'n': 0, 'with_coords': 0, 'with_fr_en': 0, 'confirmed': 0, 'estimated': 0, 'unavailable': 0,
                    'pct_coords': 0, 'pct_fr_en': 0}
        wc = sum(1 for r in rows if r['locations'])
        wf = sum(1 for r in rows if r['name']['en'] and r['name']['fr'])
        c = collections.Counter(r['status'] for r in rows)
        return {'n': n, 'with_coords': wc, 'with_fr_en': wf,
                'confirmed': c[ST_CONF], 'estimated': c[ST_EST], 'unavailable': c[ST_NA],
                'pct_coords': round(100 * wc / n, 1), 'pct_fr_en': round(100 * wf / n, 1)}

    all_ids = list(records)
    cov_all = coverage_bucket(all_ids)
    cov_cat, cov_zone = {}, {}
    for cid, _, _ in CATEGORIES:
        cov_cat[cid] = coverage_bucket([i for i in all_ids if records[i]['category'] == cid])
    for mid, ids in by_zone.items():
        z = zones_by_map.get(mid) if mid is not None else None
        key = str(mid) if mid is not None else 'unlocated'
        cats = {}
        for cid, _, _ in CATEGORIES:
            cats[cid] = coverage_bucket([i for i in ids if records[i]['category'] == cid])
        cov_zone[key] = {
            'map': mid, 'zone': z['id'] if z else None,
            'name': z['name'] if z else {'en': 'Zone not given', 'fr': 'Zone non indiquée'},
            **coverage_bucket(ids), 'by_category': cats,
        }

    # champs manquants (taux globaux)
    missing = {
        'name_fr': round(100 * sum(1 for r in records.values() if not r['name']['fr']) / max(len(records), 1), 1),
        'coords': round(100 * sum(1 for r in records.values() if not r['locations']) / max(len(records), 1), 1),
        'level': round(100 * sum(1 for r in records.values() if r['level']['min'] is None) / max(len(records), 1), 1),
        'faction': round(100 * sum(1 for r in records.values() if not r['faction']) / max(len(records), 1), 1),
        'subzone': 100.0,
        'spawn': 100.0,
        'sheet': round(100 * sum(1 for r in records.values() if not r['sheet']) / max(len(records), 1), 1),
        'access': round(100 * sum(1 for r in records.values() if not r['access']) / max(len(records), 1), 1),
    }
    located_zones = [v for k, v in cov_zone.items() if k != 'unlocated' and v['n']]
    weakest_zones = sorted(located_zones, key=lambda v: (v['pct_coords'], v['n']))[:5]
    weakest_cat = sorted(({'id': k, **v} for k, v in cov_cat.items()), key=lambda v: (v['n'], v['pct_coords']))[:8]

    # --- écriture différentielle ---
    ZDIR.mkdir(parents=True, exist_ok=True)
    chunk_hashes, written, skipped = {}, 0, 0
    for mid, ids in sorted(((k, v) for k, v in by_zone.items() if k is not None), key=lambda kv: kv[0]):
        z = zones_by_map.get(mid)
        payload = {
            'map': mid, 'zone': z['id'] if z else None,
            'name': z['name'] if z else {'en': None, 'fr': None},
            'markers': [],
        }
        for mid_id in sorted(ids):
            rec = records[mid_id]
            payload['markers'].append(slim(rec, [L for L in rec['locations'] if L.get('map') == mid]))
        digest = sha_obj(payload)
        chunk_hashes[str(mid)] = digest
        dest = ZDIR / f'{mid}.json'
        payload['hash'] = digest
        text = dump(payload)
        if dest.exists() and dest.read_text(encoding='utf-8') == text:
            skipped += 1
        else:
            dest.write_text(text, encoding='utf-8'); written += 1

    # enregistrements sans carte (zones non cartographiées, donjons, bestiaire sans coords)
    unlocated = [records[i] for i in sorted(by_zone.get(None) or [])]
    unloc_path = OUT / 'unlocated-v49.json'
    unlocated_slim = [slim(r) for r in unlocated]
    unloc_payload = {'markers': unlocated_slim, 'hash': sha_obj(unlocated_slim)}
    unloc_text = dump(unloc_payload)

    markers_sorted = [slim(records[i]) for i in sorted(records, key=lambda x: (records[x]['kind'], str(records[x]['src_id'])))]
    markers_text = dump({'schema': SCHEMA, 'atlas_version': ATLAS_VERSION, 'markers': markers_sorted, 'hash': sha_obj(markers_sorted)})

    catalog = {
        'schema': SCHEMA, 'atlas_version': ATLAS_VERSION, 'client_build': BUILD,
        'source': 'Fichiers déjà présents dans le dépôt et, le cas échéant, AreaTable / quêtes du cache V42 (CDN officiel, lecture seule). Repères de carte et PNJ de recherche : données communautaires, à confirmer en jeu. Aucune donnée inventée, aucune source tierce nommée dans les textes.',
        'rules': {
            'dedup': 'Identifiant stable kind:id (npc, object, npcslug, zone, instance). Une entité, plusieurs locations[].',
            'status': {
                'confirmed': 'Client Forever ou source officielle Blizzard.',
                'estimated': 'Valeur issue de données communautaires déjà importées : à confirmer en jeu (pas une valeur calculée ou inventée).',
                'unavailable': 'Absente des sources utilisées.',
            },
            'tier_rule': 'Les positions des cartes existantes restent « estimated » (à confirmer). Les fiches de zones et les donjons officiels sont « confirmed » pour les noms, sans coordonnées.',
        },
        'categories': [{'id': i, 'name': {'fr': f, 'en': e}} for i, f, e in CATEGORIES],
        'zones': [{'map': z.get('map'), 'id': z['id'], 'name': z['name'], 'continent': z.get('continent'),
                   'capital': z.get('capital'), 'chunk': f"zones/{z['map']}.json" if z.get('map') else None,
                   'hash': chunk_hashes.get(str(z['map'])) if z.get('map') else None,
                   'u': z.get('u')} for z in sorted(zones_by_slug.values(), key=lambda x: (x.get('map') is None, x.get('map') or 0, x['id']))],
        'counts': {
            'markers': len(records),
            'with_locations': sum(1 for r in records.values() if r['locations']),
            'locations_total': sum(len(r['locations']) for r in records.values()),
            'by_kind': dict(collections.Counter(r['kind'] for r in records.values())),
            'by_category': {c: cov_cat[c]['n'] for c, *_ in CATEGORIES},
            'zones_with_map': len(chunk_hashes),
            'unlocated': len(unlocated),
        },
        'coverage': {
            'all': cov_all, 'by_category': cov_cat, 'by_zone': cov_zone,
            'missing_fields_pct': missing,
            'weakest_zones': [{'map': w['map'], 'zone': w['zone'], 'name': w['name'], 'n': w['n'],
                               'pct_coords': w['pct_coords'], 'pct_fr_en': w['pct_fr_en'],
                               'confirmed': w['confirmed'], 'estimated': w['estimated'], 'unavailable': w['unavailable']} for w in weakest_zones],
            'weakest_categories': weakest_cat,
            'optional_sources': {'area_table': has_area, 'quest_npc_fr': has_quests, 'quest_npc_fr_names': len(npc_fr)},
        },
        'manifest': {
            'sources': src_hashes,
            'chunks': chunk_hashes,
            'markers': sha_obj(markers_sorted),
            'unlocated': unloc_payload['hash'],
            'note': 'Paquets de zone réécrits seulement si leur empreinte change.',
        },
    }
    return catalog, markers_text, unloc_text, written, skipped, src_hashes


def main():
    check = '--check' in sys.argv
    catalog, markers_text, unloc_text, written, skipped, _ = build()
    cat_text = dump(catalog)
    if check:
        ok = (CATALOG.exists() and CATALOG.read_text(encoding='utf-8') == cat_text
              and MARKERS.exists() and MARKERS.read_text(encoding='utf-8') == markers_text
              and (OUT / 'unlocated-v49.json').exists() and (OUT / 'unlocated-v49.json').read_text(encoding='utf-8') == unloc_text)
        print('OK identique' if ok else 'DIFFÉRENT', f'({written} paquets écrits, {skipped} inchangés au calcul)')
        sys.exit(0 if ok else 1)
    OUT.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(cat_text, encoding='utf-8')
    MARKERS.write_text(markers_text, encoding='utf-8')
    (OUT / 'unlocated-v49.json').write_text(unloc_text, encoding='utf-8')
    c = catalog['counts']; cov = catalog['coverage']['all']
    print(f"{CATALOG.relative_to(ROOT)}  marqueurs={c['markers']}  positions={c['locations_total']}  "
          f"coords={cov['pct_coords']}%  FR+EN={cov['pct_fr_en']}%  "
          f"confirmed={cov['confirmed']} estimated={cov['estimated']} unavailable={cov['unavailable']}")
    print('écrits', written, 'inchangés', skipped, 'octets catalogue', CATALOG.stat().st_size,
          'marqueurs', MARKERS.stat().st_size)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""V49 search catalog — lazy, chunked name index of everything we already hold.

Sources (read-only, nothing invented):
  atlas markers-v49 + atlas-data zones,
  forever-db npc/object/quest/item/spawn/ui_map (third-party: zone/name status estimated),
  client DB2 ItemSparse / Mount / Toy / BattlePetSpecies (official names),
  crafting-data.json recipes,
  bestiaire + V42 quest-cache FR names when a distinct name exists.

Wiki sheets stay in search-index.json (221) and are not duplicated here.
Output: wiki/assets/search/catalog-v49.json + wiki/assets/search/v49/*.json
"""
from __future__ import annotations
import hashlib, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'wiki/assets/search'
CHUNK_DIR = OUT / 'v49'
FD = Path('/workspace/polestar/forever-db/data')
DB2 = Path('/workspace/wowkipedia-v21-elite/collections-v41/cache/db2')
DB2_TOOLS = Path('/workspace/wowkipedia-v21-elite/collections-v41/outils')
QUESTS = Path('/workspace/wowkipedia-v21-elite/collections-v41/cache/quests')
SCHEMA, VERSION = 'wk-search-catalog/1', '49npc'

# Search type → (id, FR, EN). Align with search-detail types when they exist.
TYPES = {
    'npc': ('PNJ', 'NPC'),
    'creature': ('Créature', 'Creature'),
    'quest': ('Quête', 'Quest'),
    'vendor': ('Vendeur', 'Vendor'),
    'trainer': ('Maître', 'Trainer'),
    'service': ('Service', 'Service'),
    'transport': ('Transport', 'Transport'),
    'treasure': ('Trésor', 'Treasure'),
    'ore': ('Gisement', 'Ore node'),
    'herb': ('Plante', 'Herb node'),
    'poi': ('Point d’intérêt', 'Point of interest'),
    'zone': ('Zone', 'Zone'),
    'settlement': ('Ville', 'Settlement'),
    'instance': ('Instance', 'Instance'),
    'object': ('Objet du décor', 'World object'),
    'item': ('Objet', 'Item'),
    'recipe': ('Recette', 'Recipe'),
    'mount': ('Monture', 'Mount'),
    'pet': ('Mascotte', 'Pet'),
    'toy': ('Jouet', 'Toy'),
}

ATLAS_CAT = {
    'npc': 'npc', 'quest': 'quest', 'creature': 'creature', 'vendor': 'vendor',
    'trainer-class': 'trainer', 'trainer-prof': 'trainer', 'service': 'service',
    'transport': 'transport', 'treasure': 'treasure', 'resource-ore': 'ore',
    'resource-herb': 'herb', 'poi': 'poi', 'zone': 'zone', 'settlement': 'settlement',
    'instance': 'instance',
}

SKIP_NAME = re.compile(
    r'(?i)(only gm can see|^zzold|^zzold|^waypoint$|^waypoint \(|^\[PH\]|^unused:|^do not|^dnt )'
)

FOLD_MAP = str.maketrans({'œ': 'oe', 'Œ': 'oe', 'æ': 'ae', 'Æ': 'ae', 'ß': 'ss', 'ø': 'o', 'Ø': 'o', 'ł': 'l', 'Ł': 'l', 'đ': 'd'})


def fold(value: str) -> str:
    if not value:
        return ''
    s = unicodedata.normalize('NFD', value.lower().translate(FOLD_MAP))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^\w+%]+', ' ', s, flags=re.UNICODE)
    s = re.sub(r'_+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def chunk_key(folded: str) -> str:
    # URL-safe: letters and digits only (a "5%" item must not create 5%.json).
    compact = re.sub(r'[^a-z0-9]', '_', folded.replace(' ', ''))
    compact = re.sub(r'_+', '_', compact).strip('_')
    if len(compact) >= 2:
        return compact[:2]
    if len(compact) == 1:
        return compact + '_'
    return ''


def skip_name(name: str) -> bool:
    if not name or not str(name).strip():
        return True
    return bool(SKIP_NAME.search(name.strip()))


def names(fr, en):
    en = (en or '').strip() or None
    fr = (fr or '').strip() or None
    if not en and not fr:
        return None
    if not en:
        en = fr
    if not fr:
        fr = en  # held name, not a translation
    if skip_name(en) and skip_name(fr):
        return None
    return fr, en


def load_json(path: Path):
    return json.loads(path.read_text('utf-8'))


def iter_jsonl(path: Path):
    with path.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


class Catalog:
    def __init__(self):
        self.rows = {}  # id -> dict
        self.sheet_urls = set()

    def add(self, rid, typ, fr, en, zone_fr='', zone_en='', zid='', sheet='', origin='third-party'):
        pair = names(fr, en)
        if not pair:
            return
        fr, en = pair
        if typ not in TYPES:
            typ = 'poi'
        if rid in self.rows:
            rec = self.rows[rid]
            # fill blanks only
            if not rec['fr'] and fr:
                rec['fr'] = fr
            if not rec['en'] and en:
                rec['en'] = en
            if not rec['zf'] and zone_fr:
                rec['zf'], rec['ze'], rec['zid'] = zone_fr, zone_en or zone_fr, zid
            if not rec['u'] and sheet:
                rec['u'] = sheet
            if rec['o'] == 'third-party' and origin == 'official':
                rec['o'] = 'official'
            return
        self.rows[rid] = {
            'id': rid, 't': typ, 'fr': fr, 'en': en,
            'zf': zone_fr or '', 'ze': zone_en or zone_fr or '',
            'zid': zid or '', 'u': sheet or '', 'o': origin,
        }


def load_sheets(cat: Catalog):
    si = load_json(ROOT / 'wiki/search-index.json')
    for e in si.get('entries') or []:
        u = e.get('url') or {}
        if u.get('fr'):
            cat.sheet_urls.add(u['fr'])
        if u.get('en'):
            cat.sheet_urls.add(u['en'])


def load_atlas_zones():
    ad = load_json(ROOT / 'wiki/atlas-data.json')
    by_id = {}
    by_map = {}
    for z in ad['zones']:
        by_id[z['id']] = z
        by_map[z['map']] = z
    return by_id, by_map


def load_atlas(cat: Catalog, by_id):
    data = load_json(ROOT / 'pipeline/data/atlas/markers-v49.json')
    for rec in data['markers']:
        typ = ATLAS_CAT.get(rec.get('category') or rec.get('kind') or '')
        if not typ:
            typ = 'poi'
        nm = rec.get('name') or {}
        loc = (rec.get('locations') or [{}])[0]
        zid = loc.get('zone') or ''
        z = by_id.get(zid) if zid else None
        if not z and loc.get('map'):
            z = next((zz for zz in by_id.values() if zz['map'] == loc['map']), None)
            zid = z['id'] if z else zid
        zf = (z['name']['fr'] if z else '') or ''
        ze = (z['name']['en'] if z else '') or ''
        sheet = ((rec.get('sheet') or {}).get('u') or rec.get('u') or {})
        surl = sheet.get('fr') or ''
        if surl in cat.sheet_urls:
            # keep catalog row so type/zone appear, but point at the sheet
            pass
        origin = 'official' if (rec.get('source') or {}).get('origin') == 'official' else 'third-party'
        cat.add(rec['id'], typ, nm.get('fr'), nm.get('en'), zf, ze, zid, surl, origin)


def load_ui_maps(by_map):
    frames = []
    for row in iter_jsonl(FD / 'ui_map.jsonl'):
        z = by_map.get(row['ui_map'])
        if not z:
            continue  # skip continent / unused frames (no atlas name)
        xmin, xmax = sorted((row['left'], row['right']))
        ymin, ymax = sorted((row['bottom'], row['top']))
        area = (xmax - xmin) * (ymax - ymin)
        frames.append((area, row['ui_map'], z, xmin, xmax, ymin, ymax))
    frames.sort()  # smallest first
    return frames


def resolve_zone(frames, spawn_x, spawn_y):
    # forever-db spawn x/y are world yards; ui_map left/right follow spawn.y, top/bottom follow spawn.x
    px, py = spawn_y, spawn_x
    for area, mid, z, xmin, xmax, ymin, ymax in frames:
        if xmin <= px <= xmax and ymin <= py <= ymax:
            return z
    return None


def load_spawns(frames):
    """id kind -> most common atlas zone for that npc/object."""
    votes = defaultdict(Counter)
    for row in iter_jsonl(FD / 'spawn.jsonl'):
        z = resolve_zone(frames, row['x'], row['y'])
        if z:
            votes[(row['kind'], row['id'])][z['id']] += row.get('n') or 1
    best = {}
    for key, ctr in votes.items():
        best[key] = ctr.most_common(1)[0][0]
    return best


def fr_npc_names():
    """FR names we already hold (bestiaire + quest cache), keyed by English name or id."""
    out = {}
    best = ROOT / 'pipeline/data/lots/bestiaire/npc-liste-fr.json'
    beste = ROOT / 'pipeline/data/lots/bestiaire/npc-liste-en.json'
    if best.exists() and beste.exists():
        frs, ens = load_json(best), load_json(beste)
        # try to pair by id if present
        def rows(obj):
            if isinstance(obj, list):
                return obj
            if isinstance(obj, dict):
                if 'npcs' in obj:
                    v = obj['npcs']
                    return v.values() if isinstance(v, dict) else v
                return obj.values()
            return []
        en_by_id = {}
        for r in rows(ens):
            if not isinstance(r, dict):
                continue
            i, n = r.get('id') or r.get('npcId'), r.get('name') or r.get('en') or r.get('nom')
            if i is not None and n:
                en_by_id[int(i) if str(i).isdigit() else i] = n
        for r in rows(frs):
            if not isinstance(r, dict):
                continue
            i = r.get('id') or r.get('npcId')
            n = r.get('name') or r.get('fr') or r.get('nom')
            if i is not None and n:
                key = int(i) if str(i).isdigit() else i
                out[('id', key)] = n
                en = en_by_id.get(key)
                if en:
                    out[('en', en)] = n
    # quest cache: {english: french}
    if QUESTS.exists():
        for p in QUESTS.rglob('*.json'):
            try:
                data = load_json(p)
            except Exception:
                continue
            # reuse atlas strategy: npc names if present
            blob = data if isinstance(data, dict) else {}
            for key in ('npc_fr', 'npcs', 'names'):
                part = blob.get(key)
                if isinstance(part, dict):
                    for en, fr in part.items():
                        if isinstance(en, str) and isinstance(fr, str) and fr and fr != en:
                            out[('en', en)] = fr
    return out


def load_forever(cat: Catalog, by_id, frames, fr_names):
    zones = load_spawns(frames)
    for row in iter_jsonl(FD / 'npc.jsonl'):
        nid = row['id']
        rid = f'npc:{nid}'
        if rid in cat.rows:
            # already from atlas; fill FR if we have it and atlas FR is missing/same
            fr = fr_names.get(('id', nid)) or fr_names.get(('en', row.get('name') or ''))
            if fr:
                cat.add(rid, cat.rows[rid]['t'], fr, row.get('name'), '', '', '', '', 'third-party')
            continue
        zid = zones.get(('npc', nid), '')
        z = by_id.get(zid)
        fr = fr_names.get(('id', nid)) or fr_names.get(('en', row.get('name') or ''))
        cat.add(rid, 'npc', fr, row.get('name'),
                (z['name']['fr'] if z else ''), (z['name']['en'] if z else ''),
                zid, '', 'third-party')
    for row in iter_jsonl(FD / 'object.jsonl'):
        oid = row['id']
        rid = f'object:{oid}'
        if rid in cat.rows:
            continue
        zid = zones.get(('object', oid), '')
        z = by_id.get(zid)
        typ = 'object'
        cat.add(rid, typ, None, row.get('name'),
                (z['name']['fr'] if z else ''), (z['name']['en'] if z else ''),
                zid, '', 'third-party')
    for row in iter_jsonl(FD / 'quest.jsonl'):
        qid = row['id']
        rid = f'quest:{qid}'
        if rid in cat.rows:
            continue
        title = row.get('title') or row.get('name')
        cat.add(rid, 'quest', None, title, '', '', '', '', 'third-party')
    for row in iter_jsonl(FD / 'item.jsonl'):
        iid = row['id']
        rid = f'item:{iid}'
        if rid in cat.rows:
            continue
        cat.add(rid, 'item', None, row.get('name'), '', '', '', '', 'third-party')


def db2_read(name, locale='enUS'):
    sys.path.insert(0, str(DB2_TOOLS))
    import db2
    path = DB2 / f'{name}.{locale}.db2'
    if not path.exists():
        return {}
    return db2.read(path, name)


def load_client(cat: Catalog):
    items_en = db2_read('ItemSparse', 'enUS')
    items_fr = db2_read('ItemSparse', 'frFR')
    for iid, row in items_en.items():
        en = (row.get('Display_lang') or '').strip()
        fr = ((items_fr.get(iid) or {}).get('Display_lang') or '').strip() or None
        if not en and not fr:
            continue
        cat.add(f'item:{int(row.get("ID") or iid)}', 'item', fr, en, '', '', '', '', 'official')
    mounts_en = db2_read('Mount', 'enUS')
    mounts_fr = db2_read('Mount', 'frFR')
    for mid, row in mounts_en.items():
        en = (row.get('Name_lang') or '').strip()
        fr = ((mounts_fr.get(mid) or {}).get('Name_lang') or '').strip() or None
        cat.add(f'mount:{int(row.get("ID") or mid)}', 'mount', fr, en, '', '', '', '', 'official')
    toys = db2_read('Toy', 'enUS')
    for tid, row in toys.items():
        item_id = row.get('ItemID')
        rec = cat.rows.get(f'item:{item_id}')
        if rec:
            # also publish as toy (same names), keep item row
            cat.add(f'toy:{int(row.get("ID") or tid)}', 'toy', rec['fr'], rec['en'], '', '', '', rec['u'], 'official')
        else:
            cat.add(f'toy:{int(row.get("ID") or tid)}', 'toy', None, None, '', '', '', '', 'official')
    # battle pets: name from forever-db / atlas npc of CreatureID
    pets = db2_read('BattlePetSpecies', 'enUS')
    for pid, row in pets.items():
        cid = row.get('CreatureID')
        rec = cat.rows.get(f'npc:{cid}')
        if not rec:
            continue
        cat.add(f'pet:{int(row.get("ID") or pid)}', 'pet', rec['fr'], rec['en'], rec['zf'], rec['ze'], rec['zid'], rec['u'], 'official')


def load_recipes(cat: Catalog):
    data = load_json(ROOT / 'wiki/crafting-data.json')
    profs = {p['id'] if 'id' in p else p.get('i'): p for p in data['professions']}
    # professions also keyed by index
    plist = data['professions']
    for rec in data['recipes']:
        idx = rec.get('p', 0)
        prof = plist[idx] if 0 <= idx < len(plist) else None
        sheet = (prof.get('u') or {}).get('fr', '') if prof else ''
        if rec.get('af') and sheet:
            sheet = sheet  # page; anchor is language-specific, added in the UI via id
        cat.add(rec['i'], 'recipe', rec.get('f'), rec.get('e'), '', '', '', sheet, 'official')


def pack(rec):
    # compact array: id, type, fr, en, zfr, zen, zid, sheet, origin(c|e)
    return [rec['id'], rec['t'], rec['fr'], rec['en'], rec['zf'], rec['ze'], rec['zid'], rec['u'],
            'c' if rec['o'] == 'official' else 'e']


def write_chunks(cat: Catalog):
    CHUNK_DIR.mkdir(parents=True, exist_ok=True)
    for old in CHUNK_DIR.glob('*.json'):
        old.unlink()
    buckets = defaultdict(list)
    for rec in cat.rows.values():
        keys = {chunk_key(fold(rec['fr'])), chunk_key(fold(rec['en']))}
        keys.discard('')
        if not keys:
            continue
        packed = pack(rec)
        for k in keys:
            buckets[k].append(packed)
    # stable sort
    for k, rows in buckets.items():
        rows.sort(key=lambda r: (r[3].lower(), r[0]))
        # dedupe identical rows in a chunk
        seen, uniq = set(), []
        for r in rows:
            t = tuple(r)
            if t in seen:
                continue
            seen.add(t)
            uniq.append(r)
        buckets[k] = uniq
    hashes = {}
    sizes = {}
    for k, rows in sorted(buckets.items()):
        payload = json.dumps({'v': VERSION, 'k': k, 'e': rows}, ensure_ascii=False, separators=(',', ':'))
        path = CHUNK_DIR / f'{k}.json'
        path.write_text(payload + '\n', 'utf-8')
        hashes[k] = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        sizes[k] = path.stat().st_size
    counts = Counter(r['t'] for r in cat.rows.values())
    origins = Counter(r['o'] for r in cat.rows.values())
    manifest = {
        'schema': SCHEMA,
        'version': VERSION,
        'prefix': 'assets/search/v49/',
        'minQuery': 2,
        'types': {k: {'fr': v[0], 'en': v[1]} for k, v in TYPES.items()},
        'atlas': {'fr': 'fr/guides/atlas-mondial/', 'en': 'en/guides/world-atlas/'},
        'chunks': {k: {'h': hashes[k], 'n': len(buckets[k]), 'b': sizes[k]} for k in sorted(buckets)},
        'counts': dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        'total': len(cat.rows),
        'origins': dict(origins),
    }
    (OUT / 'catalog-v49.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    return manifest, buckets


def main():
    cat = Catalog()
    load_sheets(cat)
    by_id, by_map = load_atlas_zones()
    load_atlas(cat, by_id)
    frames = load_ui_maps(by_map)
    fr_names = fr_npc_names()
    load_forever(cat, by_id, frames, fr_names)
    load_client(cat)
    load_recipes(cat)
    manifest, buckets = write_chunks(cat)
    # sanity: Gamon
    g = cat.rows.get('npc:6466')
    print(json.dumps({
        'total': manifest['total'],
        'counts': manifest['counts'],
        'origins': manifest['origins'],
        'chunks': len(manifest['chunks']),
        'chunk_bytes_max': max((c['b'] for c in manifest['chunks'].values()), default=0),
        'chunk_bytes_sum': sum(c['b'] for c in manifest['chunks'].values()),
        'gamon': g,
        'gamon_chunk': chunk_key(fold('Gamon')) if g else None,
    }, ensure_ascii=False, indent=2))
    if not g:
        print('ERREUR: Gamon (npc:6466) absent du catalogue', file=sys.stderr)
        sys.exit(1)
    if (g.get('zid') != 'orgrimmar') and (g.get('ze', '').lower() != 'orgrimmar'):
        print('ATTENTION: zone Gamon =', g.get('zid'), g.get('ze'), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())

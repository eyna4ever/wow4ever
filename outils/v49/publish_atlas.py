#!/usr/bin/env python3
"""V49 MM2 — publie le catalogue, les paquets de zone et l'index de recherche sous wiki/
à partir du jeu MM1 (pipeline/data/atlas/). Usage : python3 outils/v49/publish_atlas.py [--check]
Aucun téléchargement, aucune donnée inventée."""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'pipeline/data/atlas'
WIKI = ROOT / 'wiki'
OUT_CAT = WIKI / 'atlas-data.json'
OUT_ZONES = WIKI / 'assets/atlas/zones'
OUT_SEARCH = WIKI / 'assets/atlas/search-v49.json'
SCHEMA = 'wk-atlas/1'
TILE_V = '43b'


def dump(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=False) + '\n'


def tiles_for(map_id):
    if int(map_id) == 2665:
        return {'rows': 1, 'cols': 1, 'aspect': 'sq', 'frame': 'wk-a-sq', 'grid': 'wk-g1-one', 'tile_v': TILE_V}
    return {'rows': 3, 'cols': 4, 'aspect': 'std', 'frame': 'wk-a-std', 'grid': 'wk-g4-std', 'tile_v': TILE_V}


def build():
    cat = json.loads((SRC / 'atlas-v49.json').read_text('utf-8'))
    assert cat['schema'] == SCHEMA
    published = {
        'schema': cat['schema'],
        'atlas_version': cat['atlas_version'],
        'client_build': cat['client_build'],
        'source': cat['source'],
        'rules': cat['rules'],
        'categories': cat['categories'],
        'zones': [{**z, 'tiles': tiles_for(z['map']), 'chunk': f"assets/atlas/zones/{z['map']}.json"} for z in cat['zones']],
        'counts': cat['counts'],
        'coverage': {
            'all': cat['coverage']['all'],
            'missing_fields_pct': cat['coverage']['missing_fields_pct'],
            'by_category': cat['coverage']['by_category'],
            'weakest_zones': cat['coverage']['weakest_zones'],
        },
        'search': 'assets/atlas/search-v49.json',
        'unlocated': cat['counts']['unlocated'],
    }
    index = []
    for rec in json.loads((SRC / 'markers-v49.json').read_text('utf-8'))['markers']:
        name = rec.get('name') or {}
        item = {'id': rec['id'], 'c': rec['category'], 's': rec['status'],
                'n': {'en': name.get('en') or ''},
                'm': sorted({L['map'] for L in rec.get('locations') or [] if L.get('map')})}
        if name.get('fr'):
            item['n']['fr'] = name['fr']
        if rec.get('sheet') and rec['sheet'].get('u'):
            item['u'] = rec['sheet']['u']
        index.append(item)
    chunks = {}
    for z in cat['zones']:
        mid = z['map']
        src = SRC / 'zones' / f'{mid}.json'
        chunks[mid] = src.read_bytes()
    return dump(published), dump({'schema': SCHEMA, 'atlas_version': cat['atlas_version'], 'markers': index}), chunks


def main():
    check = '--check' in sys.argv
    cat_text, search_text, chunks = build()
    bad = 0
    planned = {OUT_CAT: cat_text.encode('utf-8'), OUT_SEARCH: search_text.encode('utf-8')}
    planned.update({OUT_ZONES / f'{mid}.json': data for mid, data in chunks.items()})
    if check:
        for path, data in planned.items():
            if not path.exists() or path.read_bytes() != data:
                print('DIFF', path)
                bad += 1
        print('OK' if not bad else f'ÉCART {bad}')
        sys.exit(1 if bad else 0)
    OUT_ZONES.mkdir(parents=True, exist_ok=True)
    for path, data in planned.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"écrit catalogue {OUT_CAT.stat().st_size}  recherche {OUT_SEARCH.stat().st_size}  paquets {len(chunks)}")


if __name__ == '__main__':
    main()

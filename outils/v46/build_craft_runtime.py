#!/usr/bin/env python3
"""V46 MM2 : fichier d'exécution du calculateur `wiki/crafting-data.json`, dérivé (sans rien ajouter) de
pipeline/data/professions/professions-v46.json et de wiki/search-index.json (adresses de pages).
Compact : le jeu complet (2,2 Mo) contient des champs inutiles à l'interface. `--check` : compare au fichier validé.

Schéma (v1) :
  professions : [{id, f, e, u:{fr,en}}]       u = adresse de la page de recettes, relative à la racine du wiki
  materials   : {itemId: {f, e, p}}           f/e = nom FR/EN (null si illisible dans le client), p = index dans `matPages`
  matPages    : [{fr, en}]                    pages de matériaux (ancre #mat-<itemId>)
  kinds       : ['unknown','trainer','reputation','quest','drop','vendor','recipe-item']   (MM3 : recipe-item = objet « Recette » du client ; où l'obtenir : non indiqué)
  recipes     : [{i, p, f, e, s, k, sf?, se?, af, ae, r}]
     p index de métier, s compétence (null = non indiquée), k index de `kinds`, sf/se origine en clair (absent si inconnue),
     af/ae ancres des pages FR/EN, r = null (composants non indiqués) ou liste d'emplacements ; un emplacement est une liste
     d'options [[itemId, qté], …] : une seule option = composant obligatoire ; plusieurs = « A ou B » (jamais devinées)."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'pipeline/data/professions/professions-v46.json'
OUT = ROOT / 'wiki/crafting-data.json'
KINDS = ['unknown', 'trainer', 'reputation', 'quest', 'drop', 'vendor', 'recipe-item']
LINK = re.compile(r'\[([^\]]+)\]\([^)]+\)')
plain = lambda s: LINK.sub(r'\1', s).strip()


def source_text(a):
    s, z = a.get('source'), a.get('zone')
    if not s: return None
    out = {}
    for lang in ('fr', 'en'):
        t = plain(s[lang])
        if a['kind'] == 'drop' and z: t += ' — ' + plain(z[lang])
        out[lang] = t
    return out


def build():
    d = json.loads(SRC.read_text('utf-8'))
    idx = {e['id']: e['url'] for e in json.loads((ROOT / 'wiki/search-index.json').read_text('utf-8'))['entries']}
    profs = [{'id': p['id'], 'f': p['name']['fr'], 'e': p['name']['en'], 'u': idx[p['pageEntryId']]} for p in d['professions']]
    pages, pidx = [], {}
    for m in d['materials']:
        if m['pageEntryId'] not in pidx:
            pidx[m['pageEntryId']] = len(pages); pages.append(idx[m['pageEntryId']])
    mats = {str(m['itemId']): {'f': m['name']['fr'], 'e': m['name']['en'], 'p': pidx[m['pageEntryId']]} for m in d['materials']}
    pi = {p['id']: n for n, p in enumerate(d['professions'])}
    recs = []
    for r in d['recipes']:
        a = r['acquisition']; row = {'i': r['id'], 'p': pi[r['profession']], 'f': r['name']['fr'], 'e': r['name']['en'], 's': r['skill'], 'k': KINDS.index(a['kind'])}
        st = source_text(a)
        if st: row['sf'], row['se'] = st['fr'], st['en']
        row['af'], row['ae'] = r['anchor']['fr'], r['anchor']['en']
        row['r'] = None if r['reagents'] is None else [[[c['itemId'], c['qty']]] + [[x['itemId'], x['qty']] for x in c.get('or', [])] for c in r['reagents']]
        recs.append(row)
    return {'v': 1, 'kinds': KINDS, 'professions': profs, 'matPages': pages, 'materials': mats, 'recipes': recs}


if __name__ == '__main__':
    text = json.dumps(build(), ensure_ascii=False, separators=(',', ':')) + '\n'
    if '--check' in sys.argv:
        print('OK identique' if OUT.exists() and OUT.read_text('utf-8') == text else 'DIFFERENT'); sys.exit(0 if OUT.exists() and OUT.read_text('utf-8') == text else 1)
    OUT.write_text(text, 'utf-8'); print(OUT, len(text), 'octets')

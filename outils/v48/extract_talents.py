#!/usr/bin/env python3
"""V48 MM1 : extrait des fichiers du client Forever (1.60.1.70862) l'arbre des talents, sans rien transposer de Retail/Classic et sans rien inventer.
Entrées (hors dépôt, copies locales du CDN officiel via tact.py, lecture seule, sans identifiant) : Talent, TalentTab, ChrClasses, ChrSpecialization,
NumTalentsAtLevel (WK_TALENT_DB2, FR/EN) + Spell, SpellName, SpellMisc (WK_CLIENT_TOOLS/../cache/db2).
Sortie (dans le dépôt, relisible) : pipeline/data/talents/talents-v48.json. Les tests n'ont besoin d'aucun fichier hors dépôt.

Ce que le client contient : 9 classes, 27 arbres (TalentTab), 432 talents (rang, ligne, colonne, prérequis, sorts de rang), points de talent par niveau.
Ce que le client NE contient PAS : les sorts des rangs 2 et plus pour la plupart des talents (absents de Spell/SpellName), la règle « points requis par ligne »
(règle de jeu hors tables -> marquée « à confirmer »), les builds recommandés (aucune source -> « non indiqué »).
Options : --fetch (télécharge les 5 tables depuis le CDN officiel avec tact.py, lecture seule) ; --check (recalcule et compare au fichier validé)."""
import json, os, struct, sys, re, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'pipeline/data/talents/talents-v48.json'
RUNTIME = ROOT / 'wiki/talents-data.json'   # copie identique, lue par la page (même origine)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import spell_text
TOOLS = Path(os.environ.get('WK_CLIENT_TOOLS', '/workspace/wowkipedia-v21-elite/collections-v41/outils'))
DB2DIR = Path(os.environ.get('WK_TALENT_DB2', '/workspace/wowkipedia-v21-elite/v48-research/db2'))
FDID = {'Talent': 1369062, 'TalentTab': 2178102, 'NumTalentsAtLevel': 1953326, 'ChrClasses': 1361031, 'ChrSpecialization': 1343390,
        'SpellDuration': 1137828, 'SpellRadius': 1134584}
BUILD = '1.60.1.70862'
TREE_VERSION = 'forever-70862-2'   # -2 : descriptions de rang avec variables résolues (MM2)


def fetch():
    sys.path.insert(0, str(TOOLS)); cwd = os.getcwd(); os.chdir(TOOLS)
    try:
        import tact
        t = tact.open_70862(); t.load_encoding(); t.load_root()
        DB2DIR.mkdir(parents=True, exist_ok=True)
        for n, f in FDID.items():
            for loc, tag in ((0x2, 'enUS'), (0x10, 'frFR')):
                (DB2DIR / f'{n}.{tag}.db2').write_bytes(t.file(f, loc))
    finally:
        os.chdir(cwd)
    print('téléchargé :', ', '.join(FDID))


def extract():
    sys.path.insert(0, str(TOOLS)); cwd = os.getcwd(); os.chdir(TOOLS)
    try:
        import db2
        R = lambda n, l: db2.read(str(DB2DIR / f'{n}.{l}.db2'), n)
        tal, tab, tabf, cls, clsf = R('Talent', 'enUS'), R('TalentTab', 'enUS'), R('TalentTab', 'frFR'), R('ChrClasses', 'enUS'), R('ChrClasses', 'frFR')
        spec, nlv = R('ChrSpecialization', 'enUS'), R('NumTalentsAtLevel', 'enUS')
        C = '../cache/db2/'
        sn, snf = db2.read(C + 'SpellName.enUS.db2', 'SpellName'), db2.read(C + 'SpellName.frFR.db2', 'SpellName')
        sp, spf = db2.read(C + 'Spell.enUS.db2', 'Spell'), db2.read(C + 'Spell.frFR.db2', 'Spell')
        smisc = db2.read(C + 'SpellMisc.enUS.db2', 'SpellMisc')
        seff = db2.read(C + 'SpellEffect.enUS.db2', 'SpellEffect')
        sdur, srad = R('SpellDuration', 'enUS'), R('SpellRadius', 'enUS')
    finally:
        os.chdir(cwd)
    icon = {}
    for v in smisc.values():
        if v['SpellIconFileDataID']: icon.setdefault(v['SpellID'], v['SpellIconFileDataID'])
    fl = lambda v: struct.unpack('<f', struct.pack('<I', v))[0] if isinstance(v, int) and v > 1 << 20 else float(v)
    radius = {k: fl(v['Radius']) for k, v in srad.items()}
    dur = {k: v['Duration'] for k, v in sdur.items() if v['DifficultyID'] == 0} if 'DifficultyID' in next(iter(sdur.values())) else {k: v['Duration'] for k, v in sdur.items()}
    spell_dur = {}
    for v in smisc.values():
        if v['DifficultyID'] == 0 and v['DurationIndex'] in dur: spell_dur.setdefault(v['SpellID'], dur[v['DurationIndex']])
    effs = collections.defaultdict(dict)
    for v in seff.values():
        if v['DifficultyID'] == 0:
            effs[v['SpellID']][v['EffectIndex'] + 1] = {'points': v['EffectBasePointsF'], 'variance': v['Variance'], 'period': v['EffectAuraPeriod'],
                                                         'radius': radius.get(v['EffectRadiusIndex'][0], 0.0) or 0.0}
    ctx = spell_text.Ctx(effs.get, spell_dur.get)
    placeholders = collections.Counter()
    nz = lambda s: s if s else None
    classes = []
    for cid, c in sorted(cls.items()):
        f = clsf[cid]
        classes.append({'id': cid, 'key': c['Filename'], 'mask': 1 << (cid - 1), 'name': {'en': c['Name_lang'], 'fr': f['Name_lang']},
                        'color': [c['ClassColorR'], c['ClassColorG'], c['ClassColorB']], 'icon': c['IconFileDataID']})
    mask2cls = {k['mask']: k['id'] for k in classes}
    trees = []
    for tid, t in sorted(tab.items(), key=lambda kv: (mask2cls[kv[1]['ClassMask']], kv[1]['OrderIndex'])):
        trees.append({'id': tid, 'class': mask2cls[t['ClassMask']], 'order': t['OrderIndex'], 'key': t['BackgroundFile'],
                      'name': {'en': t['Name_lang'], 'fr': tabf[tid]['Name_lang']}, 'icon': t['SpellIconID'] or None})
    tdict = {t['id']: t for t in trees}
    talents = []
    for tid, t in sorted(tal.items(), key=lambda kv: (tdict[kv[1]['TabID']]['class'], tdict[kv[1]['TabID']]['order'], kv[1]['TierID'], kv[1]['ColumnIndex'])):
        spells = [s for s in t['SpellRank'] if s]
        pre = [(p, r) for p, r in zip(t['PrereqTalent'], t['PrereqRank']) if p]
        assert len(pre) <= 1
        name = {'en': None, 'fr': None}
        ranks = []
        for s in spells:
            d = {'spell': s, 'desc': None}
            if s in sp and sp[s]['Description_lang']:
                en, m1 = spell_text.resolve(sp[s]['Description_lang'], s, ctx, 'en')
                fr_raw = spf.get(s, {}).get('Description_lang')
                fr, m2 = spell_text.resolve(fr_raw, s, ctx, 'fr') if fr_raw else (None, 0)
                d['desc'] = {'en': en, 'fr': fr}; d['status'] = 'complete' if not (m1 or m2) else 'partial'; placeholders['en'] += m1; placeholders['fr'] += m2
            ranks.append(d)
            if s in sn and name['en'] is None:
                name = {'en': sn[s]['Name_lang'], 'fr': nz(snf.get(s, {}).get('Name_lang'))}
        if name['en'] is None: name = None
        talents.append({'id': tid, 'tree': t['TabID'], 'tier': t['TierID'], 'col': t['ColumnIndex'], 'name': name, 'icon': icon.get(spells[0]),
                        'max': len(spells), 'ranks': ranks,
                        'prereq': {'talent': pre[0][0], 'rank': pre[0][1] + 1} if pre else None,
                        'requires_spell': t['RequiredSpellID'] or None, 'flags': t['Flags']})
    pts = [nlv[k]['NumTalents'] for k in sorted(nlv)]
    assert sorted(nlv) == list(range(1, len(pts) + 1))
    n = len(talents)
    cov = {'classes': len(classes), 'trees': len(trees), 'talents': n,
           'talents_named': sum(1 for t in talents if t['name']), 'talents_named_fr': sum(1 for t in talents if t['name'] and t['name']['fr']),
           'talents_without_name': sum(1 for t in talents if not t['name']),
           'ranks_total': sum(t['max'] for t in talents), 'ranks_with_description': sum(1 for t in talents for r in t['ranks'] if r['desc']),
           'ranks_without_description': sum(1 for t in talents for r in t['ranks'] if not r['desc']),
           'talents_all_ranks_described': sum(1 for t in talents if all(r['desc'] for r in t['ranks'])),
           'talents_with_icon': sum(1 for t in talents if t['icon']),
           'descriptions_complete': sum(1 for t in talents for r in t['ranks'] if r['desc'] and r['status'] == 'complete'),
           'descriptions_partial': sum(1 for t in talents for r in t['ranks'] if r['desc'] and r['status'] == 'partial'),
           'placeholders_en': placeholders['en'], 'placeholders_fr': placeholders['fr'],
           'chr_specialization_rows': len(spec), 'recommended_builds': 0}
    return {
        'schema': 'wk-talents/1', 'tree_version': TREE_VERSION, 'client_build': BUILD,
        'source': 'Fichiers du client WoW Forever 1.60.1.70862 (Talent, TalentTab, ChrClasses, NumTalentsAtLevel, Spell, SpellName, SpellMisc), CDN officiel Blizzard, lecture seule. Aucune donnée Retail/Classic transposée.',
        'rules': {
            'points_by_level': pts, 'points_first_level': next(i + 1 for i, p in enumerate(pts) if p),
            'tier_points': {'value': 5, 'status': 'à confirmer', 'note': "Points à dépenser dans l'arbre par ligne (ligne n = 5×n points dans les lignes précédentes). Règle de jeu absente des tables du client."},
            'prereq': {'mode': 'max_rank', 'status': 'client', 'note': 'Dans le client, chaque prérequis (65 talents) vise exactement le dernier rang du talent requis.'},
            'level_cap': {'value': 60, 'status': 'à confirmer', 'note': 'Niveau maximal retenu par le générateur de leveling (déduit des donjons officiels, leveling-v47). Le tableau de points du client couvre les niveaux 1 à %d.' % len(pts)},
        },
        'classes': classes, 'trees': trees, 'talents': talents,
        'recommended_builds': {'status': 'non indiqué', 'note': "Aucune source officielle ou client de builds recommandés (leveling/PvE/PvP) : aucun build n'est fourni."},
        'coverage': cov,
        'gaps': ["Sorts des rangs 2+ absents du client pour %d rangs sur %d : description « non indiquée » pour ces rangs." % (cov['ranks_without_description'], cov['ranks_total']),
                 "%d talents sans nom dans le client (sort du rang 1 absent)." % cov['talents_without_name'],
                 "%d descriptions sur %d restent partielles : variables absentes du client, valeur nulle, conditions ($?s…), $h/$n/$u, durée infinie… (marqueur « non indiqué »)." % (cov['descriptions_partial'], cov['ranks_with_description']),
                 "ChrSpecialization ne contient que la ligne par classe (%d lignes) : la spécialisation d'un talent = son arbre (TalentTab)." % cov['chr_specialization_rows']],
    }


def dump(d): return json.dumps(d, ensure_ascii=False, separators=(',', ':'), sort_keys=False) + '\n'


if __name__ == '__main__':
    if '--fetch' in sys.argv: fetch()
    d = extract()
    if '--check' in sys.argv:
        ok = OUT.exists() and OUT.read_text('utf-8') == dump(d) and RUNTIME.exists() and RUNTIME.read_text('utf-8') == dump(d)
        print('OK identique' if ok else 'DIFFÉRENT'); sys.exit(0 if ok else 1)
    OUT.write_text(dump(d), 'utf-8'); RUNTIME.write_text(dump(d), 'utf-8')
    print(OUT.relative_to(ROOT), OUT.stat().st_size, 'octets'); print(json.dumps(d['coverage'], ensure_ascii=False, indent=1))

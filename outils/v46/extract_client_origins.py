#!/usr/bin/env python3
"""V46 MM3 : extrait des fichiers du client Forever (1.60.1.70862) ce qu'ils disent de l'ORIGINE des recettes, sans rien inventer.
Entrées (hors dépôt, copies locales du CDN officiel via tact.py) : SkillLineAbility, SpellName, SpellEffect, Item, ItemSparse, ItemEffect,
ItemXItemEffect, Faction (FR/EN) et SpellReagents. Sortie (dans le dépôt, petite et relisible) : pipeline/data/professions/client-origins-v46.json,
lue ensuite par build_professions.py (qui, lui, ne dépend d'aucun fichier hors dépôt).

Ce que le client contient :   - SkillLineAbility.AcquireMethod = 1 : recette apprise automatiquement avec le métier ;
                              - un objet de classe « Recette » dont l'effet enseigne le sort de la recette (nom, qualité, lien, prix d'achat, réputation requise).
Ce que le client NE contient PAS : le formateur, le vendeur, le monstre ou la quête qui donne l'objet (tables serveur) -> « non indiqué ».
`--check` : recalcule et compare au fichier validé."""
import json, os, re, sys, unicodedata, collections as C
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'pipeline/data/professions/client-origins-v46.json'
SRC = ROOT / 'pipeline/data/professions/professions-v46.json'
TOOLS = Path(os.environ.get('WK_CLIENT_TOOLS', '/workspace/wowkipedia-v21-elite/collections-v41/outils'))
SPELLREAGENTS = Path(os.environ.get('WK_SPELLREAGENTS', '/workspace/wowkipedia-v21-elite/v42-research/db2/SpellReagents.enUS.db2'))
MATERIALS = ROOT / 'pipeline/data/lots/v42-research/materials.json'
SKILL = {'first-aid': 129, 'blacksmithing': 164, 'leatherworking': 165, 'alchemy': 171, 'herbalism': 182, 'cooking': 185, 'mining': 186,
         'tailoring': 197, 'engineering': 202, 'enchanting': 333, 'fishing': 356, 'skinning': 393}
LINE2PROF = {v: k for k, v in SKILL.items()}
RANK = {0: 'Haï', 1: 'Hostile', 2: 'Inamical', 3: 'Neutre', 4: 'Amical', 5: 'Honoré', 6: 'Révéré', 7: 'Exalté'}
RANK_EN = {0: 'Hated', 1: 'Hostile', 2: 'Unfriendly', 3: 'Neutral', 4: 'Friendly', 5: 'Honored', 6: 'Revered', 7: 'Exalted'}


def norm(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', (s or '').lower())).strip()


def extract():
    sys.path.insert(0, str(TOOLS)); cwd = os.getcwd(); os.chdir(TOOLS)
    try:
        from load import T
        import db2
        sla, sn, snf, se = T('SkillLineAbility'), T('SpellName'), T('SpellName', 'frFR'), T('SpellEffect')
        item, sp, spf, ie, ixe = T('Item'), T('ItemSparse'), T('ItemSparse', 'frFR'), T('ItemEffect'), T('ItemXItemEffect')
        fac, facf = T('Faction'), T('Faction', 'frFR')
        sr = db2.read(str(SPELLREAGENTS), 'SpellReagents')
    finally:
        os.chdir(cwd)
    reag = {r['SpellID']: [(i, n) for i, n in zip(r['Reagent'], r['ReagentCount']) if i] for r in sr.values()}
    abil = C.defaultdict(list)
    for r in sla.values():
        if r['SkillLine'] in LINE2PROF: abil[r['Spell']].append(r)
    # objets « Recette » -> sorts enseignés (sort d'utilisation -> effet « apprendre » -> sort de la recette)
    learn = C.defaultdict(set)
    for v in se.values():
        if v['Effect'] == 36 and v['EffectTriggerSpell']: learn[v['SpellID']].add(v['EffectTriggerSpell'])
    ixe_by = C.defaultdict(list)
    for v in ixe.values(): ixe_by[v['ItemID']].append(v['ItemEffectID'])
    teach = C.defaultdict(set)
    for iid, x in item.items():
        if x['ClassID'] != 9: continue
        for e in ixe_by.get(iid, []):
            if e in ie:
                teach[ie[e]['SpellID']].add(iid)   # l'effet de l'objet est le sort de la recette lui-même…
                for rs in learn.get(ie[e]['SpellID'], ()): teach[rs].add(iid)   # … ou un sort « apprendre » qui l'enseigne
    def item_info(i):
        s, f = sp.get(i), spf.get(i)
        o = {'itemId': i, 'en': s['Display_lang'], 'fr': (f or s)['Display_lang'], 'quality': s['OverallQualityID'], 'bind': s['Bonding'], 'buy': s['BuyPrice'],
             'skill': s['RequiredSkillRank'] or None}
        if s['MinFactionID']:
            o['rep'] = {'factionId': s['MinFactionID'], 'rank': s['MinReputation'], 'en': fac[s['MinFactionID']]['Name_lang'], 'fr': facf[s['MinFactionID']]['Name_lang'],
                        'rankEn': RANK_EN.get(s['MinReputation']), 'rankFr': RANK.get(s['MinReputation'])}
        return o
    d = json.loads(SRC.read_text('utf-8'))
    byname = C.defaultdict(list)
    for s, rows in abil.items():
        if sn.get(s): byname[(LINE2PROF[rows[0]['SkillLine']], norm(sn[s]['Name_lang']))].append(s)
    def ds_options(r):  # tous les (objet, quantité) que la recette publiée peut contenir, alternatives « A ou B » comprises
        if r['reagents'] is None: return None
        return {(x['itemId'], x['qty']) for c in r['reagents'] for x in [c] + c.get('or', [])}
    recipes, used, ambiguous, merged = {}, set(), 0, 0
    for r in d['recipes']:
        cands = byname.get((r['profession'], norm(r['name']['en'])), [])
        if len(cands) > 1:
            # plusieurs sorts du client portent ce nom : on ne garde que ceux dont les composants sont tous couverts par la recette publiée
            ambiguous += 1; ds = ds_options(r)
            cands = [s for s in cands if ds is not None and reag.get(s) and set(reag[s]) <= ds]
            if len(cands) > 1: merged += 1
        if not cands: continue
        used.update(cands)
        am = sorted({a['AcquireMethod'] for s in cands for a in abil[s]})
        items = sorted({i for s in cands for i in teach.get(s, ()) if i in sp})
        recipes[r['id']] = {'spellIds': sorted(cands), 'autoLearn': am == [1], 'acquireMethod': am, 'items': [item_info(i) for i in items]}
    # réconciliation des compteurs de matériaux : recettes du client absentes des tableaux publiés / variantes homonymes
    pub_names = {(r['profession'], norm(r['name']['en'])) for r in d['recipes']}
    clientonly, variants = [], []
    for s, rows in abil.items():
        if not reag.get(s) or s in used: continue
        p = LINE2PROF[rows[0]['SkillLine']]; k = (p, norm(sn.get(s, {}).get('Name_lang')))
        row = {'spellId': s, 'profession': p, 'en': sn.get(s, {}).get('Name_lang'), 'fr': snf.get(s, {}).get('Name_lang'), 'skill': rows[0]['MinSkillLineRank'],
               'reagents': [[i, n] for i, n in reag[s]], 'items': [item_info(i) for i in sorted(teach.get(s, ())) if i in sp]}
        (variants if k in pub_names else clientonly).append(row)
    mats = json.loads(MATERIALS.read_text('utf-8'))
    pub_use = C.Counter(); co_use = C.Counter(); var_use = C.Counter(); spell_use = C.Counter()
    for m in d['materials']: pub_use[m['itemId']] = sum(m['usedBy'].values())
    for s in used:
        for i in {i for i, n in reag.get(s, [])}: spell_use[i] += 1
    for lst, cnt in ((clientonly, co_use), (variants, var_use)):
        for row in lst:
            for i, n in row['reagents']: cnt[i] += 1
    rec_rows = []; summary = C.Counter()
    for m in d['materials']:
        i = m['itemId']; card = mats[str(i)]['nrec']
        if card == pub_use[i]: continue
        res = card - spell_use[i] - co_use[i] - var_use[i]
        rec_rows.append({'itemId': i, 'cardCount': card, 'publishedRecipes': pub_use[i], 'clientSpellsOfPublishedRecipes': spell_use[i],
                         'clientOnlyRecipes': co_use[i], 'sameNameVariants': var_use[i], 'unexplained': res})
        summary['mismatch'] += 1; summary['explained' if res == 0 else 'unexplained'] += 1
    return {'clientBuild': '1.60.1.70862', 'recipes': recipes, 'clientOnlyRecipes': sorted(clientonly, key=lambda x: x['spellId']),
            'sameNameVariants': sorted(variants, key=lambda x: x['spellId']),
            'materialCountReconciliation': {'summary': dict(summary), 'materials': rec_rows},
            'stats': {'recipesJoined': len(recipes), 'ambiguousNames': ambiguous, 'mergedSeveralSpells': merged, 'clientOnly': len(clientonly), 'variants': len(variants)}}


if __name__ == '__main__':
    text = json.dumps(extract(), ensure_ascii=False, indent=0, sort_keys=True) + '\n'
    if '--check' in sys.argv:
        ok = OUT.exists() and OUT.read_text('utf-8') == text; print('OK identique' if ok else 'DIFFERENT'); sys.exit(0 if ok else 1)
    OUT.write_text(text, 'utf-8'); print(OUT, len(text), 'octets')

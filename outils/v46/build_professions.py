#!/usr/bin/env python3
"""V46 MM1 (t440u) — normalise les données de métiers DÉJÀ présentes dans le dépôt en un seul jeu structuré :
pipeline/data/professions/professions-v46.json. Aucune donnée inventée : chaque champ vient d'une source listée dans `sources`;
un champ absent reste null et est compté comme lacune dans `coverage`.
Entrées (toutes dans le dépôt) : pipeline/data/entries-runtime-v43e.json (V44 : tableaux de recettes FR/EN, aperçu des métiers),
wiki/ (HTML publié : ancres de recettes, composants, cartes des matériaux), pipeline/data/lots/v42-research/materials.json et npc-data.json.
Usage : python3 outils/v46/build_professions.py [--check]   (--check : échoue si le fichier commité diffère de la reconstruction)."""
import html, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'pipeline/data/professions/professions-v46.json'
RT = json.loads((ROOT / 'pipeline/data/entries-runtime-v43e.json').read_text('utf-8'))
BY = {e['id']: e for e in RT}
MATS = json.loads((ROOT / 'pipeline/data/lots/v42-research/materials.json').read_text('utf-8'))
NPCS = json.loads((ROOT / 'pipeline/data/lots/v42-research/npc-data.json').read_text('utf-8'))['npcs']
WIKI = ROOT / 'wiki'
CLIENT = json.loads((ROOT / 'pipeline/data/professions/client-origins-v46.json').read_text('utf-8'))   # V46 MM3 : extrait du client par extract_client_origins.py

# Identifiants stables : clé = fin du slug de l'entrée « forever-professions-recipes-<clé> » ; skillLine = identifiant du métier dans le client
# (outils/v42/data42.py, PROF). `kind` vient du tableau « Métiers de WoW: Forever » de la fiche forever-professions-overview.
PROF = {'alchemy': (171, 'primary-crafting'), 'blacksmithing': (164, 'primary-crafting'), 'enchanting': (333, 'primary-crafting'), 'engineering': (202, 'primary-crafting'),
        'leatherworking': (165, 'primary-crafting'), 'tailoring': (197, 'primary-crafting'), 'cooking': (185, 'secondary'), 'first-aid': (129, 'secondary'), 'fishing': (356, 'secondary'),
        'mining': (186, 'primary-gathering'), 'herbalism': (182, 'primary-gathering'), 'skinning': (393, 'primary-gathering')}
TEACH_EN = {'alchemy': 'Alchemy', 'blacksmithing': 'Blacksmithing', 'enchanting': 'Enchanting', 'engineering': 'Engineering', 'leatherworking': 'Leatherworking',
            'tailoring': 'Tailoring', 'cooking': 'Cook|Cooking', 'first-aid': 'First Aid', 'fishing': 'Fishing', 'mining': 'Mining', 'herbalism': 'Herbalism', 'skinning': 'Skinning'}
RANK = re.compile(r'^(Apprentice|Journeyman|Expert|Artisan|Master) (.+)$')
ACQ = {'inconnu': 'unknown', 'formateur': 'trainer', 'réputation': 'reputation', 'quête': 'quest', 'butin': 'drop', 'vendeur': 'vendor', 'objet recette': 'recipe-item'}
STATUS = {'données du jeu': 'game-data', 'données du jeu — obtention à confirmer': 'game-data-acquisition-unconfirmed', 'à confirmer': 'to-confirm'}
LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
ROW = re.compile(r'<tr id="(r-[^"]+)"><th scope="row">(.*?)</th>', re.S)
PLAIN = lambda s: LINK.sub(r'\1', s)   # les cellules du tableau portent parfois des liens Markdown automatiques : le nom est le texte du lien
T = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def money(c, lang):
    g, s_, k = c // 10000, c // 100 % 100, c % 100
    u = ('po', 'pa', 'pc') if lang == 'fr' else ('g', 's', 'c')
    return ' '.join(f'{v} {n}' if lang == 'fr' else f'{v}{n}' for v, n in ((g, u[0]), (s_, u[1]), (k, u[2])) if v) or ('0 pc' if lang == 'fr' else '0c')


def item_text(i, lang):
    """Texte d'un objet recette : nom, réputation exigée et prix d'achat, tels que le client les donne."""
    det = []
    if 'reputation' in i: det.append(f"{'réputation' if lang == 'fr' else 'reputation'} {i['reputation']['faction'][lang]} ({i['reputation']['standing'][lang]})")
    if i['buyPrice']: det.append(f"{'prix d’achat' if lang == 'fr' else 'purchase price'} {money(i['buyPrice'], lang)}")
    return f"« {i['name'][lang].replace(chr(160), ' ')} »" + (f" ({', '.join(det)})" if det else '')


def apply_client_origins(recipes):
    """V46 MM3 : rattache à chaque recette ce que le client dit de son origine (statut game-data, sans « à confirmer »). Le client ne dit PAS
    où s'obtient l'objet recette (formateur, vendeur, butin, quête : tables serveur) : ce champ reste « non indiqué »."""
    for r in recipes:
        c = CLIENT['recipes'].get(r['id'])
        if not c: continue
        items = [{'itemId': i['itemId'], 'name': {'fr': i['fr'], 'en': i['en']}, 'quality': i['quality'], 'bindOnPickup': i['bind'] == 1, 'buyPrice': i['buy'], 'requiredSkill': i['skill'],
                  **({'reputation': {'faction': {'fr': i['rep']['fr'], 'en': i['rep']['en']}, 'standing': {'fr': i['rep']['rankFr'], 'en': i['rep']['rankEn']}}} if i.get('rep') else {})}
                 for i in c['items']]
        r['client'] = {'spellIds': c['spellIds'], 'autoLearn': c['autoLearn'], 'learnedFromItems': items, 'status': 'game-data'}
        a = r['acquisition']
        if a['kind'] == 'recipe-item':
            a.setdefault('origin', 'client-recipe-item'); a.setdefault('itemSource', None)
            r['status'] = 'game-data'
            continue
        if a['kind'] != 'unknown':
            continue
        reps = {json.dumps(i['reputation'], sort_keys=True) for i in items if 'reputation' in i}
        if items and len(reps) == 1 and all('reputation' in i for i in items):
            rp = items[0]['reputation']
            a.update(kind='reputation', source={l: f"{rp['faction'][l]} ({rp['standing'][l]})" for l in ('fr', 'en')}, reputation=rp, origin='client-recipe-item')
        elif items:
            a.update(kind='recipe-item', origin='client-recipe-item', itemSource=None,
                     source={l: ' ; '.join(dict.fromkeys(item_text(i, l) for i in items)) + (' — où l’obtenir : non indiqué' if l == 'fr' else ' — where to get it: not stated') for l in ('fr', 'en')})
        elif c['autoLearn']:
            a.update(kind='trainer', autoLearned=True, origin='client-auto-learn', source={'fr': 'appris automatiquement avec le métier', 'en': 'learned automatically with the profession'})
        else:
            continue
        r['status'] = 'game-data'


def entry_path(eid, lang):
    # chemin de page de l'entrée : celui du search-index publié (même source que le moteur de recherche V45)
    idx = json.loads((WIKI / 'search-index.json').read_text('utf-8'))
    for e in idx['entries']:
        if e['id'] == eid:
            return WIKI / e['url'][lang] / 'index.html'
    raise KeyError(eid)


def load_html(eid, lang):
    return entry_path(eid, lang).read_text('utf-8')


def reagent_rows(h):
    """Tableau « Composants de chaque recette » : [(nom, [(item_id, quantité, nom)])] dans l'ordre de la page."""
    i = h.find('class="v42-vendor"')
    if i < 0:
        return []
    block = h[i:h.find('</details>', i)]
    rows = []
    for name, cell in re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td></tr>', block, re.S):
        comps, prev = [], 0
        for m in re.finditer(r'(\d+)× <a href="[^"]*#mat-(\d+)">(.*?)</a>', cell, re.S):
            # « A <em>ou</em> B » : B est une alternative à A pour le même emplacement de composant
            comps.append((int(m.group(2)), int(m.group(1)), T(m.group(3)), '<em>' in cell[prev:m.start()]))
            prev = m.end()
        rows.append((T(name), comps))
    return rows


def parse_zone_links(text):
    return [{'name': n, 'href': u} for n, u in LINK.findall(text)]


def build():
    idx = json.loads((WIKI / 'search-index.json').read_text('utf-8'))
    index_ids = {e['id'] for e in idx['entries']}
    profs, recipes, mat_used = [], [], defaultdict(Counter)
    for key, (skill_line, kind) in PROF.items():
        eid = f'forever-professions-recipes-{key}'
        assert eid in BY and eid in index_ids, eid
        art = BY[eid]['article']
        hfr, hen = load_html(eid, 'fr'), load_html(eid, 'en')
        afr, aen = ROW.findall(hfr), ROW.findall(hen)
        rfr, ren = reagent_rows(hfr), reagent_rows(hen)
        rows = []
        for s in art['sections']:
            for b in s['blocks']:
                if b['type'] == 'table' and [h['fr'] for h in b['head']][:2] == ['Recette', 'Compétence requise']:
                    for r in b['rows']:
                        rows.append((s['id'], r))
        assert len(rows) == len(afr) == len(aen), (key, len(rows), len(afr), len(aen))
        # le tableau des composants ne contient que les recettes dont le client donne des composants (pas les objets de campement) ; appariement par nom, dans l'ordre
        qf, qe = defaultdict(list), defaultdict(list)
        for row in rfr: qf[row[0]].append(row[1])
        for row in ren: qe[row[0]].append(row[1])
        matched = {}
        for n, (_, r) in enumerate(rows):
            nf, ne = PLAIN(r[0]['fr']), PLAIN(r[0]['en'])
            if qf[nf] and qe[ne]:
                cf, ce = qf[nf].pop(0), qe[ne].pop(0)
                assert [(c[0], c[1], c[3]) for c in cf] == [(c[0], c[1], c[3]) for c in ce], (key, n, r[0])
                matched[n] = cf
        assert not any(qf.values()) and not any(qe.values()), (key, 'composants non appariés')
        for n, (sid, r) in enumerate(rows):
            nm = {'fr': PLAIN(r[0]['fr']), 'en': PLAIN(r[0]['en'])}
            assert T(afr[n][1]) == nm['fr'] and T(aen[n][1]) == nm['en'], (key, n, nm, afr[n][1])
            skill = int(r[1]['fr']) if r[1]['fr'].isdigit() else None
            kind_acq = ACQ[r[2]['fr']]
            src, zone = r[3], r[4]
            acq = {'kind': kind_acq, 'autoLearned': src['fr'] == 'appris automatiquement avec le métier',
                   'source': None if src['fr'] == 'non indiqué' else src, 'zone': None if zone['fr'] == 'non indiqué' else zone}
            if kind_acq == 'reputation':
                mf, me = re.fullmatch(r'(.+) \((.+)\)', src['fr']), re.fullmatch(r'(.+) \((.+)\)', src['en'])
                if mf and me:
                    acq['reputation'] = {'faction': {'fr': mf.group(1), 'en': me.group(1)}, 'standing': {'fr': mf.group(2), 'en': me.group(2)}}
            if kind_acq == 'drop':
                acq['dropLinks'] = {'source': parse_zone_links(src['en']), 'zone': parse_zone_links(zone['en'])}
            rid = f'rcp:{key}:{aen[n][0][2:]}'
            comps = None
            if n in matched:
                comps = []
                for i, q, _, alt in matched[n]:
                    mat_used[i][key] += 1
                    if alt and comps: comps[-1].setdefault('or', []).append({'itemId': i, 'qty': q})
                    else: comps.append({'itemId': i, 'qty': q})
            recipes.append({'id': rid, 'profession': key, 'name': nm, 'skill': skill, 'skillBracket': sid, 'acquisition': acq, 'reagents': comps,
                            'status': STATUS[r[5]['fr']], 'anchor': {'fr': afr[n][0], 'en': aen[n][0]}})
        profs.append({'id': key, 'skillLineId': skill_line, 'kind': kind, 'name': BY[eid]['title'], 'pageEntryId': eid, 'recipeCount': len(rows)})
    ids = [r['id'] for r in recipes]
    assert len(ids) == len(set(ids)), [i for i, c in Counter(ids).items() if c > 1][:5]
    # matériaux (fiches « où le trouver », 10 pages)
    mats = {}
    for fam_entry in [k for k in BY if k.startswith('forever-professions-materials-') and k in index_ids]:
        for lang in ('fr', 'en'):
            h = load_html(fam_entry, lang)
            for mid, card in re.findall(r'<article class="v41-card v42-card[^>]*id="mat-(\d+)">(.*?)</article>', h, re.S):
                m = mats.setdefault(int(mid), {'where': {}, 'pageEntryId': fam_entry})
                w = re.search(r'<div class="v42-where"><dt>(?:Où le trouver|Where to find it)</dt><dd>(.*?)</dd></div>', card, re.S)
                lis = re.findall(r'<li>(.*?)</li>', w.group(1), re.S) if w else []
                m['where'][lang] = [{'text': T(li), 'status': 'to-confirm' if 'is-draft' in li else 'game-data' if 'is-game' in li else None, 'gap': 'v41-na' in li} for li in lis]
    def kind_of(e):
        t = e['text'].lower()
        if t.startswith('vendu par') or t.startswith('sold by') or ' autres vendeurs' in t or 'other vendors' in t: return 'vendor'
        if t.startswith('butin observé') or t.startswith('observed loot') or ' autres créatures' in t or 'other creatures' in t: return 'loot'
        if t.startswith('récompense de la quête') or t.startswith('reward from the quest'): return 'quest-reward'
        if t.startswith('pour une quête') or t.startswith('for a quest'): return 'quest-objective'
        if t.startswith('fabrication :') or t.startswith('crafted'): return 'crafted'
        if e['gap'] or 'non indiqué' in t or 'not given' in t or 'not stated' in t or 'not recorded' in t: return 'gap'
        return 'other'
    materials = []
    for mid in sorted(mats):
        meta = MATS[str(mid)]
        fr, en = mats[mid]['where'].get('fr', []), mats[mid]['where'].get('en', [])
        ent = []
        for n, e in enumerate(fr):
            ee = en[n] if len(en) == len(fr) else None
            ent.append({'kind': kind_of(e), 'text': {'fr': e['text'], 'en': ee['text'] if ee else None}, 'status': e['status']})
        positive = [e for e in ent if e['kind'] in ('vendor', 'loot', 'quest-reward', 'quest-objective')]
        materials.append({'id': f'mat:{mid}', 'itemId': mid, 'name': {'fr': meta['fr'], 'en': meta['en']}, 'nameKnown': bool(meta['fr'] and meta['en']), 'family': meta['fam'], 'quality': meta['q'], 'itemLevel': meta['ilvl'],
                          'pageEntryId': mats[mid]['pageEntryId'], 'anchor': f'mat-{mid}', 'usedBy': dict(sorted(mat_used.get(mid, {}).items())),
                          'where': ent, 'hasSource': bool(positive)})
    known = {m['itemId'] for m in materials}
    unlinked = sorted(i for i in mat_used if i not in known)
    # maîtres de métier : PNJ de la base Forever non officielle (sous-ensemble de recherche) qui enseignent « Apprenti … Artisan <métier> »
    trainers = []
    by_prof_recipe = defaultdict(dict)
    for r in recipes:
        by_prof_recipe[r['profession']].setdefault(r['name']['en'], []).append(r['id'])
    for npc in NPCS.values():
        teaches = npc.get('teaches') or []
        profs_taught = set()
        for t in teaches:
            m = RANK.match(t['n'])
            if m:
                for k, pat in TEACH_EN.items():
                    if re.fullmatch(pat, m.group(2)): profs_taught.add(k)
        for k in sorted(profs_taught):
            ranks, seen = [], set()
            for t in teaches:
                m = RANK.match(t['n'])
                if m and re.fullmatch(TEACH_EN[k], m.group(2)) and t['n'] not in seen:
                    seen.add(t['n']); ranks.append({'name': t['n'], 'req': t.get('req') or None, 'cost': t.get('cost')})
            matched, other = [], []
            for t in teaches:
                if RANK.match(t['n']): continue
                ids_ = by_prof_recipe[k].get(t['n'])
                if ids_:
                    matched.append({'recipeIds': ids_, 'name': t['n'], 'req': t.get('req') or None, 'cost': t.get('cost')})
                else:
                    other.append(t['n'])
            trainers.append({'id': f'trn:{npc["id"]}:{k}', 'npcId': npc['id'], 'profession': k, 'name': npc['name'], 'nameOnlyInGerman': bool(npc.get('german_only')),
                             'zone': npc['zone'], 'coord': (npc.get('coord') if npc.get('coord_zone') == npc['zone'] else None),
                             'ranksTaught': ranks, 'recipesTaught': matched, 'otherTeaches': other, 'status': 'to-confirm', 'source': 'forever-db-unofficial'})
    rid_trainers = defaultdict(list)
    for tr in trainers:
        for t in tr['recipesTaught']:
            for rid in t['recipeIds']: rid_trainers[rid].append(tr['id'])
    for r in recipes:
        r['acquisition']['trainerIds'] = sorted(rid_trainers.get(r['id'], []))
    apply_client_origins(recipes)
    recon = {m['itemId']: m for m in CLIENT['materialCountReconciliation']['materials']}
    for m in materials:
        x = recon.get(m['itemId'])
        if x: m['cardCountReconciliation'] = {'cardCount': x['cardCount'], 'publishedRecipes': x['publishedRecipes'], 'clientSpellsOfPublishedRecipes': x['clientSpellsOfPublishedRecipes'],
                                              'clientOnlyRecipes': x['clientOnlyRecipes'], 'sameNameVariants': x['sameNameVariants'], 'unexplained': x['unexplained'], 'status': 'game-data'}
    # couverture
    cov = []
    for p in profs:
        rs = [r for r in recipes if r['profession'] == p['id']]
        ac = Counter(r['acquisition']['kind'] for r in rs)
        tr = [t for t in trainers if t['profession'] == p['id']]
        mids = {x['itemId'] for r in rs for c in (r['reagents'] or []) for x in [c] + c.get('or', [])}
        cov.append({'profession': p['id'], 'recipes': len(rs), 'withSkill': sum(r['skill'] is not None for r in rs), 'withReagents': sum(r['reagents'] is not None for r in rs),
                    'distinctMaterials': len(mids), 'materialsWithSource': sum(1 for m in materials if m['itemId'] in mids and m['hasSource']),
                    'acquisition': dict(sorted(ac.items())), 'withTrainerNpc': sum(bool(r['acquisition']['trainerIds']) for r in rs), 'trainerNpcs': len(tr),
                    'trainerNpcsWithCoord': sum(t['coord'] is not None for t in tr)})
    tot = {'recipes': len(recipes), 'withSkill': sum(c['withSkill'] for c in cov), 'withReagents': sum(c['withReagents'] for c in cov),
           'materials': len(materials), 'materialsWithSource': sum(m['hasSource'] for m in materials), 'materialsWhereCardRecipeCountDiffers': sum(MATS[str(m['itemId'])]['nrec'] != sum(m['usedBy'].values()) for m in materials), 'materialsWithoutReadableName': sum(not m['nameKnown'] for m in materials), 'materialsNotUsedAsReagent': sum(not m['usedBy'] for m in materials), 'unlinkedMaterialIds': unlinked,
           'materialsCardCountReconciled': sum(1 for m in materials if m.get('cardCountReconciliation', {}).get('unexplained') == 0),
           'recipesWithClientRecipeItem': sum(bool(r.get('client', {}).get('learnedFromItems')) for r in recipes), 'recipesJoinedToClientSpell': sum('client' in r for r in recipes),
           'clientOnlyRecipes': len(CLIENT['clientOnlyRecipes']),
           'trainerNpcs': len(trainers), 'recipesWithTrainerNpc': sum(c['withTrainerNpc'] for c in cov),
           'acquisition': dict(sorted(sum((Counter(c['acquisition']) for c in cov), Counter()).items()))}
    return {
        'v': 1, 'game': 'WoW Forever', 'gameVersion': '1.60.1.70862',
        'note': ('V46 MM1 (t440u) + MM3 (t444u : origines issues du client). Jeu unique normalisé à partir de données déjà dans le dépôt ; aucune valeur inventée. null / listes vides = lacune réelle (voir coverage). '
                 'Recettes, compétences et composants : fichiers du client (statut game-data). Obtention « unknown » : le client ne la donne pas. Maîtres de métier et lieux des matériaux : '
                 'base Forever non officielle, statut to-confirm. Pas de classe, spécialisation ni niveau de personnage : ces champs n’existent dans aucune source.'),
        'sources': {'recipes': 'pipeline/data/entries-runtime-v43e.json (tableaux « Recette ») + wiki/ (ancres, composants)',
                    'materials': 'pipeline/data/lots/v42-research/materials.json + cartes wiki/fr|en/metiers/materiaux-*',
                    'trainers': 'pipeline/data/lots/v42-research/npc-data.json (501 PNJ de recherche, sous-ensemble)',
                    'kinds': 'forever-professions-overview (tableau Métiers de WoW: Forever)',
                    'clientOrigins': 'pipeline/data/professions/client-origins-v46.json (V46 MM3 ; client 1.60.1.70862 : SkillLineAbility, Item/ItemSparse « Recette », Faction ; outils/v46/extract_client_origins.py)'},
        'professions': profs, 'recipes': recipes, 'clientOnlyRecipes': [dict(x, status='game-data') for x in CLIENT['clientOnlyRecipes']], 'materials': materials, 'trainers': trainers, 'coverage': {'perProfession': cov, 'total': tot},
        'gaps': {'classSpecRecommendation': 'aucun champ classe/spécialisation/niveau de personnage dans les recettes ni les composants',
                 'levelingGuide': 'seuils de progression (orange/jaune/vert/gris) non repris : absents des tableaux publiés (client SkillLineAbility, hors dépôt)',
                 'trainerLocations': 'maîtres de métier nommés pour une minorité de recettes seulement (sous-ensemble de PNJ de recherche) ; « maître de métier (non nommé) » ailleurs',
                 'resourceLocations': 'lieux de cueillette, gisements et dépeçage : « non indiqué » dans les sources ; seules les sources d’obtention (vendeur, butin, quête) existent, sans carte ni zone structurée',
                 'output': 'objet fabriqué par recette non repris : absent des tableaux publiés',
                 'reagentCardCounts': 'V46 MM3 : réconcilié. Le nombre de recettes d’une fiche matériau (v42-research) compte les sorts du client ; usedBy ne compte que les recettes publiées. Pour les 252 matériaux concernés, l’écart est expliqué exactement par les sorts du client derrière les recettes publiées (59 recettes publiées regroupent 2 sorts ou plus) + les recettes du client absentes des tableaux publiés (clientOnlyRecipes) : voir materials[].cardCountReconciliation',
                 'clientOnlyRecipes': 'recettes présentes dans les fichiers du client (SkillLineAbility + composants) mais absentes des tableaux publiés : listées dans clientOnlyRecipes, NON ajoutées à recipes (pages inchangées)',
                 'recipeItemSource': 'le client dit quel objet « Recette » enseigne la recette (kind recipe-item) mais pas où s’obtient cet objet (formateur, vendeur, butin, quête : tables serveur absentes du client) : « non indiqué »',
                 'discovery': 'le client ne distingue pas les recettes à découverte : aucune recette n’est classée « discovery »',
                 'reagentSlotsWithAlternatives': "un composant peut avoir des alternatives (« A ou B ») : champ « or » sur l'emplacement ; le calculateur doit en tenir compte"},
    }


if __name__ == '__main__':
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + '\n'
    if '--check' in sys.argv:
        assert OUT.read_text('utf-8') == text, 'professions-v46.json diffère de la reconstruction'
        print('OK identique')
    else:
        OUT.write_text(text, 'utf-8')
        print(json.dumps(data['coverage']['total'], ensure_ascii=False))

#!/usr/bin/env python3
"""V46 MM4 (t444u) : met à jour les 24 pages de recettes (FR/EN) pour afficher les origines MM3
issues du client (objet recette : nom, prix d'achat, réputation exigée ; formateur automatique ;
sinon « non indiqué »). N'ajoute pas les 284 recettes clientOnlyRecipes. Aucune donnée inventée,
pas de « à confirmer » sur une donnée client, aucun nom de site tiers.

Met aussi à jour, uniquement parce que le texte d'origine y figure : l'instantané des 12 entrées
dans entries-runtime-v43e.json, et search-index.json (description + texte de recherche replié).
search-detail-fr/en.json n'indexe pas le texte d'origine des recettes : inchangé.
Idempotent : refuse si une page n'a plus l'ancien libellé attendu.
"""
from __future__ import annotations
import html, json, re, sys, unicodedata
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / 'pipeline/data/professions/professions-v46.json').read_text('utf-8'))
RT_PATH = ROOT / 'pipeline/data/entries-runtime-v43e.json'
IDX_PATH = ROOT / 'wiki/search-index.json'
KIND = {'recipe-item': {'fr': 'objet recette', 'en': 'recipe item'},
        'trainer': {'fr': 'formateur', 'en': 'trainer'},
        'reputation': {'fr': 'réputation', 'en': 'reputation'},
        'quest': {'fr': 'quête', 'en': 'quest'},
        'drop': {'fr': 'butin', 'en': 'drop'},
        'vendor': {'fr': 'vendeur', 'en': 'vendor'},
        'unknown': {'fr': 'inconnu', 'en': 'unknown'}}
STATUS = {'fr': 'données du jeu', 'en': 'game data'}
ORDER = [('trainer', 'formateur', 'trainer'), ('vendor', 'vendeur', 'vendor'),
         ('drop', 'butin', 'drop'), ('quest', 'quête', 'quest'),
         ('reputation', 'réputation', 'reputation'), ('recipe-item', 'objet recette', 'recipe item'),
         ('unknown', 'inconnu', 'unknown')]
# Variantes typographiques déjà présentes dans les pages (apostrophe U+2019, guillemets typographiques).
AP = '\u2019'  # '
FR_UNKNOWN_TO_CONFIRM = [
    f'L{AP}obtention indiquée \u00ab inconnu \u00bb reste \u00e0 confirmer. ',
    f'L{AP}obtention \u00ab inconnu \u00bb reste \u00e0 confirmer. ',
    f'l{AP}obtention \u00ab inconnu \u00bb reste \u00e0 confirmer.',
    f' ; l{AP}obtention \u00ab inconnu \u00bb reste \u00e0 confirmer.',
]
EN_UNKNOWN_TO_CONFIRM = [
    'An acquisition marked \u201cunknown\u201d remains to be confirmed. ',
    'acquisition marked \u201cunknown\u201d remains to be confirmed.',
    '; acquisition marked \u201cunknown\u201d remains to be confirmed.',
]
FR_NEW = (f'Quand le client nomme l{AP}objet qui enseigne la recette, l{AP}obtention est \u00ab objet recette \u00bb '
          f'(prix d{AP}achat et r\u00e9putation exig\u00e9e s{AP}ils figurent dans le client) ; o\u00f9 l{AP}obtenir reste \u00ab non indiqu\u00e9 \u00bb.')
EN_NEW = ('When the client names the item that teaches the recipe, acquisition is “recipe item” '
          '(purchase price and required reputation when the client gives them); where to get it stays “not recorded”.')
# Dans les descriptions, le « not recorded » de la page EN est le libellé déjà utilisé pour une cellule vide.
# Le fichier d'exécution du calculateur dit « not stated » : on le laisse tel quel dans la colonne Source (texte MM3).
FR_HORS = f'et l{AP}obtention indiquée (hors \u00ab inconnu \u00bb) viennent'
FR_HORS_NEW = f'et l{AP}obtention indiquée viennent'
EN_HORS = 'and given acquisition methods (other than \u201cunknown\u201d) come'
EN_HORS_NEW = 'and given acquisition methods come'
HIST_FR = ('29 novembre 2026 (V46 MM4, t444u) : obtention mise \u00e0 jour d’apr\u00e8s les fichiers du client (1.60.1.70862) : '
           f'\u00ab objet recette \u00bb (nom, prix d{AP}achat, r\u00e9putation exig\u00e9e si le client les donne) ; o\u00f9 l{AP}obtenir reste \u00ab non indiqu\u00e9 \u00bb. '
           'Les recettes absentes des tableaux publi\u00e9s ne sont pas ajout\u00e9es. Pas une mise en ligne.')
HIST_EN = ('29 November 2026 (V46 MM4, t444u): acquisition updated from the client files (1.60.1.70862): '
           '“recipe item” (name, purchase price, required reputation when the client gives them); where to get it stays “not recorded”. '
           'Recipes absent from the published tables are not added. Not a publication.')
LINK = re.compile(r'\[([^\]]+)\](\([^)]+\))')
PLAIN = lambda t: LINK.sub(r'\1', t)
ROW = re.compile(
    r'(<tr id="(r-[^"]+)"><th scope="row">.*?</th><td>.*?</td><td>)(.*?)(</td><td>)(.*?)(</td><td>.*?</td><td>)(.*?)(</td></tr>)',
    re.S)


def brk(ac, lang):
    parts = []
    for k, fr, en in ORDER:
        if ac.get(k):
            parts.append(f'{fr if lang == "fr" else en} {ac[k]}')
    return ', '.join(parts)


def old_ac(ac, prof):
    a = Counter(ac)
    if prof == 'mining' and a.get('trainer'):
        a['unknown'] = a.get('unknown', 0) + a.pop('trainer')
    a['unknown'] = a.get('unknown', 0) + a.pop('recipe-item', 0)
    return dict(a)


def update_prose(s, lang, old, new):
    if not s:
        return s
    s = s.replace(old, new)
    if lang == 'fr':
        s = s.replace(FR_HORS, FR_HORS_NEW)
        # phrases « reste à confirmer » liées à l'obtention inconnue (pas l'historique t359u)
        s = s.replace(FR_UNKNOWN_TO_CONFIRM[0], FR_NEW + ' ')
        s = s.replace(FR_UNKNOWN_TO_CONFIRM[1], FR_NEW + ' ')
        s = s.replace(FR_UNKNOWN_TO_CONFIRM[2], FR_NEW)
        s = s.replace(FR_UNKNOWN_TO_CONFIRM[3], ' ' + FR_NEW)
        # puce d'en-tête : « … 2026) ; l'obtention "inconnu" reste à confirmer. » déjà couverte ; variante sans point final avant cite
    else:
        s = s.replace(EN_HORS, EN_HORS_NEW)
        s = s.replace(EN_UNKNOWN_TO_CONFIRM[0], EN_NEW + ' ')
        s = s.replace(EN_UNKNOWN_TO_CONFIRM[1], EN_NEW)
        s = s.replace(EN_UNKNOWN_TO_CONFIRM[2], ' ' + EN_NEW)
    return s


def walk_strings(obj, fn):
    if isinstance(obj, str):
        return fn(obj)
    if isinstance(obj, list):
        return [walk_strings(x, fn) for x in obj]
    if isinstance(obj, dict):
        return {k: walk_strings(v, fn) if k in ('fr', 'en') or not isinstance(v, str) else v for k, v in obj.items()}
    return obj


def fold(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def compact_append(old, *texts):
    """Conserve les mots déjà indexés (ordre d'insertion) et ajoute les mots nouveaux du texte mis à jour."""
    seen, out = set(), []
    for w in fold(old).split():
        if w and w not in seen:
            seen.add(w); out.append(w)
    for t in texts:
        for w in fold(t).split():
            if w and w not in seen:
                seen.add(w); out.append(w)
    return ' '.join(out)


def sub_exact(text, old, new, label, min_n=1):
    n = text.count(old)
    if n < min_n:
        sys.exit(f'REFUS {label}: {n} occurrence(s) de {old!r} (min {min_n})')
    return text.replace(old, new), n


def main():
    by_prof = {}
    for r in DATA['recipes']:
        by_prof.setdefault(r['profession'], []).append(r)
    cov = {c['profession']: c['acquisition'] for c in DATA['coverage']['perProfession']}

    # 1) instantané runtime : 12 entrées de recettes seulement
    rt = json.loads(RT_PATH.read_text('utf-8'))
    changed = 0
    for entry in rt:
        if not entry['id'].startswith('forever-professions-recipes-'):
            continue
        key = entry['id'].rsplit('-', 1)[-1] if not entry['id'].endswith('first-aid') else 'first-aid'
        # id = forever-professions-recipes-first-aid / alchemy / ...
        key = entry['id'][len('forever-professions-recipes-'):]
        if key not in by_prof:
            continue
        ac, oac = cov[key], old_ac(cov[key], key)
        recs = {r['name']['en']: r for r in by_prof[key]}
        n_row = 0
        for sec in entry['article']['sections']:
            for b in sec.get('blocks') or []:
                if b.get('type') != 'table':
                    continue
                for row in b['rows']:
                    r = recs.get(PLAIN(row[0]['en']))
                    if not r:
                        sys.exit(f'REFUS runtime {entry["id"]} : recette inconnue {row[0]}')
                    a = r['acquisition']
                    if a.get('origin') == 'client-recipe-item' or a['kind'] == 'recipe-item':
                        row[2] = dict(KIND['recipe-item']); row[3] = dict(a['source']); row[5] = dict(STATUS); n_row += 1
                    elif a.get('origin') == 'client-auto-learn':
                        row[2] = dict(KIND['trainer']); row[3] = dict(a['source']); row[5] = dict(STATUS); n_row += 1
                    elif a['kind'] == 'unknown' and row[5]['fr'].startswith('données du jeu'):
                        row[5] = dict(STATUS); n_row += 1
        def both(s):
            s = update_prose(s, 'fr', brk(oac, 'fr'), brk(ac, 'fr'))
            s = update_prose(s, 'en', brk(oac, 'en'), brk(ac, 'en'))
            return s
        def upd(obj):
            return walk_strings(obj, both)
        entry['description'] = upd(entry['description'])
        art = entry['article']
        art['lead'] = upd(art['lead'])
        art['keyPoints'] = upd(art['keyPoints'])
        for sec in art['sections']:
            if sec['id'] == 'historique-des-corrections':
                items = sec['blocks'][0]['items']
                if not any('V46 MM4' in (it.get('fr') or '') for it in items):
                    items.append({'fr': HIST_FR, 'en': HIST_EN, 'src': ['client-fichiers'] if 'client-fichiers' in {s.get('key') for s in entry.get('sources', [])} or True else []})
            else:
                sec['blocks'] = upd(sec['blocks'])
        if 'pending' in art:
            art['pending'] = upd(art['pending'])
        entry['version'] = int(entry.get('version') or 0) + 1
        # pas de nouvelle entrée d'historique pipeline typée publish : note dans la section visible seulement
        changed += 1
        print(f'runtime {key}: {n_row} lignes, counts {brk(oac, "fr")} -> {brk(ac, "fr")}')
    if changed != 12:
        sys.exit(f'REFUS : {changed} entrées runtime touchées, 12 attendues')
    RT_PATH.write_text(json.dumps(rt, indent=2, ensure_ascii=False) + '\n', 'utf-8')

    # 2) 24 pages HTML
    idx = json.loads(IDX_PATH.read_text('utf-8'))
    by_id = {e['id']: e for e in idx['entries']}
    hist_li = {
        'fr': ('</ul></section><section class="article-section status-grid',
               f'<li>{html.escape(HIST_FR, False)} <span class="status-pill">Données du jeu (client 1.60.1.70862)</span></li></ul></section><section class="article-section status-grid'),
        'en': ('</ul></section><section class="article-section status-grid',
               f'<li>{html.escape(HIST_EN, False)} <span class="status-pill">Game data (client 1.60.1.70862)</span></li></ul></section><section class="article-section status-grid'),
    }
    pages = 0
    for p in DATA['professions']:
        eid = p['pageEntryId']; recs = by_prof[p['id']]; ac, oac = cov[p['id']], old_ac(cov[p['id']], p['id'])
        by_anchor = {r['anchor']['fr']: r for r in recs} | {r['anchor']['en']: r for r in recs}
        for lang in ('fr', 'en'):
            path = ROOT / 'wiki' / by_id[eid]['url'][lang] / 'index.html'
            h = path.read_text('utf-8')
            assert 'noindex' in h, path
            def repl(m):
                r = by_anchor.get(m.group(2))
                if not r:
                    return m.group(0)
                a = r['acquisition']
                kind, src, st = m.group(3), m.group(5), m.group(7)
                if a.get('origin') == 'client-recipe-item' or a['kind'] == 'recipe-item':
                    kind, src, st = KIND['recipe-item'][lang], html.escape(a['source'][lang], False), STATUS[lang]
                elif a.get('origin') == 'client-auto-learn':
                    kind, src, st = KIND['trainer'][lang], html.escape(a['source'][lang], False), STATUS[lang]
                elif a['kind'] == 'unknown' and ('à confirmer' in st or 'to be confirmed' in st):
                    st = STATUS[lang]
                return m.group(1) + kind + m.group(4) + src + m.group(6) + st + m.group(8)
            h2, n = ROW.subn(repl, h)
            if n != len(recs):
                sys.exit(f'REFUS {path}: {n} lignes remplacées, {len(recs)} recettes')
            h2, _ = sub_exact(h2, brk(oac, lang), brk(ac, lang), f'{path} counts')
            h2 = update_prose(h2, lang, brk(oac, lang), brk(ac, lang))  # leftover sentence forms
            if 'V46 MM4' not in h2:
                if hist_li[lang][0] not in h2:
                    sys.exit(f'REFUS {path}: ancre historique absente')
                # une seule fois : la section historique est suivie de status-grid
                h2 = h2.replace(hist_li[lang][0], hist_li[lang][1], 1)
            # filet de sécurité : plus de « obtention à confirmer » / « acquisition to be confirmed » dans les cellules
            if lang == 'fr' and 'obtention à confirmer' in h2:
                # autorisé seulement dans l'historique du 12/13 novembre
                body = re.sub(r'<li>1[23] novembre 2026.*?</li>', '', h2)
                body = re.sub(r'12 novembre 2026 \(brouillon.*?</li>', '', body)
                if 'obtention à confirmer' in body and 'données du jeu — obtention à confirmer' in body:
                    sys.exit(f'REFUS {path}: statut « à confirmer » encore dans un tableau')
            path.write_text(h2, 'utf-8')
            pages += 1
            print(path.relative_to(ROOT), 'OK')
    if pages != 24:
        sys.exit(f'REFUS : {pages} pages, 24 attendues')

    # 3) search-index : description (identique au runtime) + texte replié
    rt_by = {e['id']: e for e in json.loads(RT_PATH.read_text('utf-8'))}
    n_idx = 0
    for e in idx['entries']:
        if not e['id'].startswith('forever-professions-recipes-'):
            continue
        key = e['id'][len('forever-professions-recipes-'):]
        if key not in cov:
            continue
        src_e = rt_by[e['id']]
        e['description'] = dict(src_e['description'])
        ac, oac = cov[key], old_ac(cov[key], key)
        for lang in ('fr', 'en'):
            st = e['searchText'][lang]
            st = st.replace(fold(brk(oac, lang)), fold(brk(ac, lang)))
            st = update_prose(st, lang, fold(brk(oac, lang)), fold(brk(ac, lang)))
            # formes déjà repliées (accents retirés) des phrases « reste à confirmer »
            if lang == 'fr':
                st = st.replace('l’obtention indiquee (hors « inconnu ») viennent', 'l’obtention indiquee viennent')
                st = st.replace("l'obtention indiquee (hors « inconnu ») viennent", "l'obtention indiquee viennent")
                st = st.replace('obtention indiquee (hors « inconnu ») viennent', 'obtention indiquee viennent')
                st = re.sub(r"l.obtention(?: indiquee)? \« inconnu \» reste a confirmer\.?", fold(FR_NEW), st)
            else:
                st = st.replace('and given acquisition methods (other than “unknown”) come', 'and given acquisition methods come')
                st = st.replace('given acquisition methods (other than “unknown”) come', 'given acquisition methods come')
                st = re.sub(r'(?:an )?acquisition marked “unknown” remains to be confirmed\.?', fold(EN_NEW), st)
            e['searchText'][lang] = compact_append(st, brk(ac, lang), FR_NEW if lang == 'fr' else EN_NEW, HIST_FR if lang == 'fr' else HIST_EN,
                                                   *(r['acquisition']['source'][lang] for r in by_prof[key] if r['acquisition'].get('source')))
        n_idx += 1
    if n_idx != 12:
        sys.exit(f'REFUS index : {n_idx}')
    IDX_PATH.write_text(json.dumps(idx, ensure_ascii=False) + '\n', 'utf-8')
    # vérifier le format de l'index (indent 2 ?)
    print('index OK')
    print('MM4 appliqué : 24 pages, 12 entrées runtime, search-index')


if __name__ == '__main__':
    main()

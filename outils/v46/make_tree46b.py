#!/usr/bin/env python3
"""v46b (2026-11-29) : arbre v46b-test/tree = arbre v46 en ligne + SEULEMENT MM3/MM4.
Base = v46-test/tree (empreinte 72dfaf7b…, wiki en production, release 20261128T232110).
On n'écrase pas les pages ni les index de recherche du dépôt (en retard : correctifs du 25 novembre,
passe de célébration). Changements appliqués sur la copie v46 :
  - wiki/wk-header.js, wiki/wk-crafting.mjs, wiki/crafting-data.json (depuis le dépôt, MM3/MM4)
  - 24 pages de recettes : origines client MM4 (objet recette / prix / réputation) + ?v=46mm2 -> ?v=46mm3
  - search-index.json : descriptions et texte de recherche des 12 fiches de recettes seulement
CSP, Caddyfile, chemins, Raveforge, v2.css, ui-core.mjs, search-detail, pages d'ensemble,
community/app.py, correctifs du 25 novembre, passe de célébration : inchangés. Aucun déploiement."""
import hashlib, json, re, shutil, sys
from pathlib import Path

R = Path('/workspace/wowkipedia-v21-elite')
A = R / 'v46-test/tree'
T = R / 'v46b-test/tree'
W = T / 'wiki'
REPO = Path('/workspace/wow4ever-sync-v43d')
H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
V46 = '72dfaf7b9109f2cc2f7cb89927e14aad5274e8da3baf8b9a63c092b9503ca0f9'
assert json.loads((A / 'tests/wiki-baseline.json').read_text())['tarball_sha256'] == V46
assert H  # noqa

# réutilise les helpers MM4 (sans écrire dans le dépôt)
sys.path.insert(0, str(REPO / 'outils/v46'))
import apply_origins_mm4 as mm4

if T.exists():
    shutil.rmtree(T)
shutil.copytree(A, T, symlinks=True)
assert H(A / 'wiki/fr/index.html') == H(T / 'wiki/fr/index.html')

# 1) JS / données craft depuis le dépôt (MM3 + MM4)
for name in ('wk-header.js', 'wk-crafting.mjs', 'crafting-data.json'):
    (W / name).write_bytes((REPO / 'wiki' / name).read_bytes())
js = (W / 'wk-header.js').read_text()
assert 'wk-crafting.mjs?v=46mm3' in js and 'ui-core.mjs?v=45mm3' in js
data = json.loads((W / 'crafting-data.json').read_text())
assert data['v'] == 1 and 'recipe-item' in data['kinds'] and len(data['recipes']) == 2153

# 2) origines MM4 sur les 24 pages v46 en ligne, puis cache-buster
DATA = json.loads((REPO / 'pipeline/data/professions/professions-v46.json').read_text())
by_prof = {}
for r in DATA['recipes']:
    by_prof.setdefault(r['profession'], []).append(r)
cov = {c['profession']: c['acquisition'] for c in DATA['coverage']['perProfession']}
idx_live = json.loads((W / 'search-index.json').read_text())
by_id = {e['id']: e for e in idx_live['entries']}
hist_li = {
    'fr': ('</ul></section><section class="article-section status-grid',
           f'<li>{mm4.html.escape(mm4.HIST_FR, False)} <span class="status-pill">Données du jeu (client 1.60.1.70862)</span></li></ul></section><section class="article-section status-grid'),
    'en': ('</ul></section><section class="article-section status-grid',
           f'<li>{mm4.html.escape(mm4.HIST_EN, False)} <span class="status-pill">Game data (client 1.60.1.70862)</span></li></ul></section><section class="article-section status-grid'),
}
pages = 0
for p in DATA['professions']:
    recs = by_prof[p['id']]; ac, oac = cov[p['id']], mm4.old_ac(cov[p['id']], p['id'])
    by_anchor = {r['anchor']['fr']: r for r in recs} | {r['anchor']['en']: r for r in recs}
    for lang in ('fr', 'en'):
        path = W / by_id[p['pageEntryId']]['url'][lang] / 'index.html'
        h = path.read_text('utf-8')
        assert 'noindex' in h and h.count('wk-header.js?v=46mm2') == 2 and 'wk-header.js?v=42c' not in h, path

        def repl(m, lang=lang, by_anchor=by_anchor):
            r = by_anchor.get(m.group(2))
            if not r:
                return m.group(0)
            a = r['acquisition']
            kind, src, st = m.group(3), m.group(5), m.group(7)
            if a.get('origin') == 'client-recipe-item' or a['kind'] == 'recipe-item':
                kind, src, st = mm4.KIND['recipe-item'][lang], mm4.html.escape(a['source'][lang], False), mm4.STATUS[lang]
            elif a['kind'] == 'trainer' and kind in ('inconnu', 'unknown'):
                kind, src, st = mm4.KIND['trainer'][lang], mm4.html.escape(a['source'][lang], False), mm4.STATUS[lang]
            elif a['kind'] == 'unknown' and ('à confirmer' in st or 'to be confirmed' in st):
                st = mm4.STATUS[lang]
            return m.group(1) + kind + m.group(4) + src + m.group(6) + st + m.group(8)

        h2, n = mm4.ROW.subn(repl, h)
        assert n == len(recs), (path, n, len(recs))
        h2, _ = mm4.sub_exact(h2, mm4.brk(oac, lang), mm4.brk(ac, lang), f'{path} counts')
        h2 = mm4.update_prose(h2, lang, mm4.brk(oac, lang), mm4.brk(ac, lang))
        if 'V46 MM4' not in h2:
            assert hist_li[lang][0] in h2, path
            h2 = h2.replace(hist_li[lang][0], hist_li[lang][1], 1)
        assert not re.search(r'<td>données du jeu — obtention à confirmer</td>|<td>game data — acquisition to be confirmed</td>', h2)
        h2 = h2.replace('wk-header.js?v=46mm2', 'wk-header.js?v=46mm3')
        assert h2.count('wk-header.js?v=46mm3') == 2 and 'wk-header.js?v=46mm2' not in h2
        path.write_text(h2, 'utf-8')
        pages += 1
assert pages == 24

# 3) search-index : 12 fiches de recettes seulement (le reste, dont les correctifs du 25 novembre, reste celui de la v46)
# format v46 en ligne : separators compact, pas de saut de ligne final
n_idx = 0
for e in idx_live['entries']:
    if not e['id'].startswith('forever-professions-recipes-'):
        continue
    key = e['id'][len('forever-professions-recipes-'):]
    if key not in cov:
        continue
    ac, oac = cov[key], mm4.old_ac(cov[key], key)

    def both(s, ac=ac, oac=oac):
        s = mm4.update_prose(s, 'fr', mm4.brk(oac, 'fr'), mm4.brk(ac, 'fr'))
        s = mm4.update_prose(s, 'en', mm4.brk(oac, 'en'), mm4.brk(ac, 'en'))
        return s
    e['description'] = {l: both(e['description'][l]) for l in ('fr', 'en')}
    for lang in ('fr', 'en'):
        st = e['searchText'][lang]
        st = st.replace(mm4.fold(mm4.brk(oac, lang)), mm4.fold(mm4.brk(ac, lang)))
        st = mm4.update_prose(st, lang, mm4.fold(mm4.brk(oac, lang)), mm4.fold(mm4.brk(ac, lang)))
        if lang == 'fr':
            st = st.replace('obtention indiquee (hors « inconnu ») viennent', 'obtention indiquee viennent')
            st = re.sub(r"l.obtention(?: indiquee)? \« inconnu \» reste a confirmer\.?", mm4.fold(mm4.FR_NEW), st)
        else:
            st = st.replace('given acquisition methods (other than “unknown”) come', 'given acquisition methods come')
            st = re.sub(r'(?:an )?acquisition marked “unknown” remains to be confirmed\.?', mm4.fold(mm4.EN_NEW), st)
        e['searchText'][lang] = mm4.compact_append(
            st, mm4.brk(ac, lang), mm4.FR_NEW if lang == 'fr' else mm4.EN_NEW,
            mm4.HIST_FR if lang == 'fr' else mm4.HIST_EN,
            *(r['acquisition']['source'][lang] for r in by_prof[key] if r['acquisition'].get('source')))
    assert 'objet recette' in e['description']['fr'] or 'inconnu' in cov[key] or 'recipe-item' in cov[key]
    if cov[key].get('recipe-item'):
        assert 'objet recette' in e['description']['fr'] and 'recipe item' in e['description']['en']
    n_idx += 1
assert n_idx == 12
# la fiche Correctifs conserve le texte v46 (25 novembre)
hot = next(e for e in idx_live['entries'] if e['id'] == 'forever-news-hotfixes-nov5-6')
assert '25 novembre' in hot['description']['fr'] or '5 au 25' in json.dumps(hot['description'], ensure_ascii=False)
(W / 'search-index.json').write_text(json.dumps(idx_live, ensure_ascii=False, separators=(',', ':')), 'utf-8')

# 4) pages non visées identiques à la v46 en ligne
for rel in ('fr/actualites/correctifs-forever-5-et-6-novembre/index.html', 'en/news/forever-hotfixes-november-5-6/index.html',
            'fr/actualites/abonnement-et-acces-au-jeu/index.html', 'en/news/subscription-and-game-access/index.html',
            'fr/actualites/le-discord-officiel-wow-portal-room-accueille-les-joueurs-forever/index.html',
            'en/news/official-wow-portal-room-discord-welcomes-forever-players/index.html',
            'fr/index.html', 'en/index.html',
            'fr/metiers/metiers-principaux-secondaires/index.html', 'en/professions/professions-primary-secondary/index.html',
            'v2.css', 'ui-core.mjs', 'search-synonyms.json', 'search-relations.json',
            'search-detail-fr.json', 'search-detail-en.json', 'craft-core.mjs', 'wk-crafting.css'):
    assert H(A / 'wiki' / rel) == H(T / 'wiki' / rel), rel
assert H(A / 'community/app.py') == H(T / 'community/app.py')
det = json.loads((W / 'search-detail-fr.json').read_text())
hp = next(i for i, p in enumerate(det['pages']) if p[0] == 'fr/actualites/correctifs-forever-5-et-6-novembre/')
assert 'details-nov25' in [r[3] for r in det['r'] if r[2] == hp]

# 5) empreinte + tests
files = {str(p.relative_to(W)): H(p) for p in sorted(W.rglob('*')) if p.is_file()}
fp = hashlib.sha256(('\n'.join(f'{k}\t{files[k]}' for k in sorted(files)) + '\n').encode()).hexdigest()
b = json.loads((T / 'tests/wiki-baseline.json').read_text())
b['source'] = ('v46b (2026-11-29) : origines de recettes issues du client (V46 MM3–MM4, branche crafting/v46-mm4 6bebdfa) '
               'appliquées sur le wiki v46 en ligne (release 20261128T232110, empreinte 72dfaf7b…) : '
               'wk-header.js charge wk-crafting.mjs?v=46mm3 ; crafting-data.json et wk-crafting.mjs mis à jour ; '
               '24 pages de recettes (objet recette, cache-buster ?v=46mm3) ; search-index : 12 fiches de recettes. '
               '477 pages, 221 fiches. Correctifs du 25 novembre et passe de célébration conservés. Base v46 en ligne. Précédent : ' + b['source'])
b['tarball_sha256'] = fp
b['files'] = files
(T / 'tests/wiki-baseline.json').write_text(json.dumps(b, ensure_ascii=False, indent=1) + '\n')

t = (T / 'tests/test_community.py').read_text()
t, n = re.subn(r"self\.assertEqual\(baseline\['tarball_sha256'\],'[0-9a-f]{64}'\)",
               f"self.assertEqual(baseline['tarball_sha256'],'{fp}')  # v46b (2026-11-29) ; v46 = {V46}", t)
assert n == 1
t = t.replace("self.assertIn(\"wk-crafting.mjs?v=46mm2\",js)", "self.assertIn(\"wk-crafting.mjs?v=46mm3\",js)")
t = t.replace("self.assertEqual(self.get('/wk-header.js?v=46mm2').status_code,200)",
              "self.assertEqual(self.get('/wk-header.js?v=46mm3').status_code,200); self.assertEqual(self.get('/wk-header.js?v=46mm2').status_code,200)")
t = t.replace("self.assertIn('wk-header.js?v=46mm2',text); self.assertNotIn('wk-header.js?v=42c',text)",
              "self.assertIn('wk-header.js?v=46mm3',text); self.assertNotIn('wk-header.js?v=42c',text); self.assertNotIn('wk-header.js?v=46mm2',text)\n"
              "                if lang=='fr' or True:\n"
              "                    pass")
# cleaner replacement for the 24 pages loop — I made a mess. Fix below if needed.
t = t.replace('wk-header\\.js\\?v=(42c|46mm2)', 'wk-header\\.js\\?v=(42c|46mm2|46mm3)')
# add origin checks at end of test_v46_crafting_files, before test_v45
needle = "        self.assertIn('passe-celebration', ids('fr/actualites/abonnement-et-acces-au-jeu/'))\n"
add = (needle +
       "        self.assertIn('recipe-item', data['kinds'])\n"
       "        al=(WIKI_ROOT/'fr/metiers/recettes-alchimie/index.html').read_text()\n"
       "        self.assertIn('objet recette', al); self.assertIn('prix d’achat 5 pa', al)\n"
       "        en=(WIKI_ROOT/'en/professions/alchemy-recipes/index.html').read_text()\n"
       "        self.assertIn('recipe item', en); self.assertIn('purchase price 5s', en)\n")
assert t.count(needle) == 1
t = t.replace(needle, add)
# fix the messy 'if lang' I may have inserted
t = t.replace("                if lang=='fr' or True:\n                    pass\n", "")
(T / 'tests/test_community.py').write_text(t)

# liste des fichiers changés (pour l'archive)
changed = []
for p in sorted(T.rglob('*')):
    if not p.is_file():
        continue
    rel = p.relative_to(T).as_posix()
    old = A / rel
    if not old.exists() or H(old) != H(p):
        changed.append(rel)
print(json.dumps({'fingerprint': fp, 'files': len(files), 'changed': changed, 'nchanged': len(changed)}, ensure_ascii=False, indent=2))

#!/usr/bin/env python3
"""v45 (2026-11-28) : arbre v45-test/tree = arbre v43e en ligne + SEULEMENT les changements de recherche de la branche search/v45-mm3 (bba2d54).
Fichiers wiki changés : ui-core.mjs, wk-header.js, v2.css ; ajoutés : search-synonyms.json, search-relations.json. Tests et empreinte mis à jour.
Application : SEULE modification, la liste blanche de fichiers du wiki de community/app.py reçoit les 2 noms ajoutés (le test « tout fichier du wiki est servi » l'exige ;
en production Caddy sert déjà le wiki en statique). CSP, Caddyfile, pages HTML, index de recherche : inchangés. Aucun déploiement."""
import hashlib, json, re, shutil, subprocess
from pathlib import Path
R = Path('/workspace/wowkipedia-v21-elite'); A = R / 'v43e-test/tree'; T = R / 'v45-test/tree'; W = T / 'wiki'
REPO = '/workspace/wow4ever-sync-v43d'; SHA = 'bba2d54b4fc0fb357db92f71f247f6edb0c59ad2'
H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
V43E = '835af0fd99af661d9b81b93021bba231df4fe2f15e926e9e6fdfe893e2ae3a71'
assert json.loads((A / 'tests/wiki-baseline.json').read_text())['tarball_sha256'] == V43E
if T.exists(): shutil.rmtree(T)
shutil.copytree(A, T, symlinks=True)
SEARCH = ['wiki/ui-core.mjs', 'wiki/wk-header.js', 'wiki/v2.css', 'wiki/search-synonyms.json', 'wiki/search-relations.json']
for f in SEARCH:
    data = subprocess.run(['git', '-C', REPO, 'show', f'{SHA}:{f}'], check=True, capture_output=True).stdout
    (T / f).write_bytes(data)
app = (T / 'community/app.py').read_text()
OLD = "'search-index.json','search-detail-fr.json','search-detail-en.json','theme.js'"
assert app.count(OLD) == 1
(T / 'community/app.py').write_text(app.replace(OLD, "'search-index.json','search-detail-fr.json','search-detail-en.json','search-synonyms.json','search-relations.json','theme.js'"))
files = {str(p.relative_to(W)): H(p) for p in sorted(W.rglob('*')) if p.is_file()}
fp = hashlib.sha256(('\n'.join(f'{k}\t{files[k]}' for k in sorted(files)) + '\n').encode()).hexdigest()
b = json.loads((T / 'tests/wiki-baseline.json').read_text())
b['source'] = ('v45 (2026-11-28) : recherche intelligente (V45 MM1–MM3, branche search/v45-mm3 bba2d54) : fautes de frappe, classement par pertinence, synonymes FR/EN et abréviations, '
               'puces de catégorie, fiches liées issues des relations publiées. Seuls ui-core.mjs, wk-header.js, v2.css changent ; search-synonyms.json et search-relations.json sont ajoutés. '
               'Pages, index de recherche, application inchangés. 477 pages, 221 fiches. Base v43e en ligne. Précédent : ' + b['source'])
b['tarball_sha256'] = fp; b['files'] = files
(T / 'tests/wiki-baseline.json').write_text(json.dumps(b, ensure_ascii=False, indent=1) + '\n')
t = (T / 'tests/test_community.py').read_text()
t, n = re.subn(r"self\.assertEqual\(baseline\['tarball_sha256'\],'[0-9a-f]{64}'\)", f"self.assertEqual(baseline['tarball_sha256'],'{fp}')  # v45 (2026-11-28) ; v43e = {V43E}", t); assert n == 1
anchor = "    def test_v43e_hotfixes_nov25_celebration_pass(self):"
assert t.count(anchor) == 1
new = '''    def test_v45_smart_search_files(self):
        # v45 (2026-11-28, V45 MM1-MM3): smart search. Only ui-core.mjs, wk-header.js and v2.css changed; two same-origin JSON files were added
        # (served by Caddy file_server next to search-index.json; connect-src 'self' already allows them). No inline script or style.
        syn=json.loads((WIKI_ROOT/'search-synonyms.json').read_text()); rel=json.loads((WIKI_ROOT/'search-relations.json').read_text())
        index=json.loads((WIKI_ROOT/'search-index.json').read_text()); ids={e['id'] for e in index['entries']}
        self.assertEqual(syn['v'],1); self.assertEqual(len(syn['groups']),227)
        self.assertEqual(rel['v'],1); self.assertEqual(len(rel['relations']),208)
        self.assertEqual(sum(len(v) for v in rel['relations'].values()),974)
        for source,targets in rel['relations'].items():
            self.assertIn(source,ids); self.assertTrue(all(t in ids and t!=source for t in targets),source)  # published fiches only, no invented link
        self.assertEqual([o['to'] for o in rel['omitted']],['forever-news-beta'])  # draft target left out
        js=(WIKI_ROOT/'wk-header.js').read_text(); core=(WIKI_ROOT/'ui-core.mjs').read_text(); css=(WIKI_ROOT/'v2.css').read_text()
        self.assertIn("ui-core.mjs?v=45mm3",js); self.assertIn("search-relations.json",js); self.assertIn("search-synonyms.json",js)
        self.assertNotIn("ui-core.mjs?v=42c",js)  # same URL scheme as v42c, new version token
        for name in ('attachRelations','relatedSuggestions','prepareSynonyms','fuzzyTerms','foldSearch','editDistance'): self.assertIn(f'function {name}',core)
        for name in ('search-synonyms.json','search-relations.json'):  # served by the Flask allowlist too (Caddy file_server in production)
            response=self.get('/'+name); self.assertEqual(response.status_code,200); self.assertEqual(response.mimetype,'application/json')
            self.assertEqual(json.loads(response.data)['v'],1)
        self.assertEqual(self.get('/search-other.json').status_code,404)
        self.assertIn('.wk-related-chip',css); self.assertIn('.wk-dfilter[aria-pressed="true"]',css)
        self.assertNotIn('.innerHTML',js); self.assertNotIn('eval(',js); self.assertNotIn('document.write',js)  # DOM nodes and textContent only
        self.assertNotRegex(js+core,r'https?://(?!news\\.)[a-z0-9.-]+/')  # no third-party request: same-origin fetches only

'''
t = t.replace(anchor, new + anchor)
(T / 'tests/test_community.py').write_text(t)
print(json.dumps({'tree_fp': fp, 'files': len(files), 'search_sums': {f: H(T / f) for f in SEARCH}, 'app': H(T / 'community/app.py')}, indent=1))

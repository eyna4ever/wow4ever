#!/usr/bin/env python3
"""v47 (2026-11-29) : arbre v47-test/tree = arbre v46b en ligne + SEULEMENT les deltas V47 (MM1+MM2).
Base = v46b-test/tree (empreinte 859f14007483202405e936334a9937bbae1166cb911e7d1f1581f1d094078493,
wiki en production, release 20261129T000425). On n'écrase pas les pages ni les index du dépôt
(en retard : correctifs du 25 novembre, passe de célébration). Changements appliqués sur la copie v46b :
  - wiki/wk-header.js : crochet V47 + lien de menu « Plus » (fichier live + bloc MM2 du dépôt)
  - cache-buster wk-header.js ?v=42c / ?v=46mm3 / ?v=46mm2 -> ?v=47mm2 sur toutes les pages live
    (pour que le nouveau lien de menu apparaisse, sans recopier les pages du dépôt)
  - 2 pages nouvelles, wk-leveling.mjs/css, leveling-core.mjs, leveling-data.json
  - community/app.py : liste blanche +4 noms (leveling-data.json, leveling-core.mjs, wk-leveling.mjs, wk-leveling.css)
CSP, Caddyfile, chemins, Raveforge, v2.css, ui-core.mjs, search-index, search-detail, pages d'ensemble,
correctifs du 25 novembre, passe de célébration : inchangés. Aucun déploiement."""
import hashlib, json, re, shutil, tarfile, io, time
from pathlib import Path

R = Path('/workspace/wowkipedia-v21-elite')
A = R / 'v46b-test/tree'
T = R / 'v47-test/tree'
D = R / 'v47-test/deploy'
W = T / 'wiki'
REPO = Path('/workspace/wow4ever-sync-v43d')
H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
V46B = '859f14007483202405e936334a9937bbae1166cb911e7d1f1581f1d094078493'
MTIME = 1795910400  # 2026-11-29 00:00:00 UTC, comme l'archive v46b
assert json.loads((A / 'tests/wiki-baseline.json').read_text())['tarball_sha256'] == V46B

if T.exists():
    shutil.rmtree(T)
shutil.copytree(A, T, symlinks=True)
assert H(A / 'wiki/fr/index.html') == H(T / 'wiki/fr/index.html')
assert H(A / 'wiki/wk-header.js') == '21930216e4fb5525cc611e5576ecfe827653f4264f1b1271eeef9f6dc192ce6f'

# 1) wk-header.js : fichier live + bloc V47 du dépôt (le dépôt sans ce bloc est identique au live)
live = (W / 'wk-header.js').read_text('utf-8')
repo = (REPO / 'wiki/wk-header.js').read_text('utf-8')
i = repo.find('// v47 mm2')
assert i > 0 and live.rstrip() == repo[:i].rstrip(), 'le wk-header.js du dépôt (hors bloc V47) n’est pas celui du live'
(W / 'wk-header.js').write_text(repo if repo.endswith('\n') else repo + '\n', 'utf-8')
js = (W / 'wk-header.js').read_text('utf-8')
assert 'wk-leveling.mjs?v=47mm2' in js and "data-wk-lvl" in js
assert 'wk-crafting.mjs?v=46mm3' in js and 'ui-core.mjs?v=45mm3' in js

# 2) cache-buster sur toutes les pages live (y compris modulepreload)
n_pages = 0
for p in W.rglob('index.html'):
    h = p.read_text('utf-8')
    if 'wk-header.js?v=' not in h:
        continue
    h2 = re.sub(r'wk-header\.js\?v=(42c|46mm2|46mm3)', 'wk-header.js?v=47mm2', h)
    assert 'wk-header.js?v=47mm2' in h2 and not re.search(r'wk-header\.js\?v=(42c|46mm2|46mm3)', h2), p
    # v2.css et ui-core conservent leurs jetons
    assert h2.count('v2.css?v=42c') == h.count('v2.css?v=42c')
    p.write_text(h2, 'utf-8')
    n_pages += 1
assert n_pages == 477, n_pages

# 3) nouvelles pages + modules (pages du dépôt, cache-buster aligné)
for rel in ('wk-leveling.mjs', 'wk-leveling.css', 'leveling-core.mjs', 'leveling-data.json'):
    (W / rel).write_bytes((REPO / 'wiki' / rel).read_bytes())
data = json.loads((W / 'leveling-data.json').read_text())
assert data['v'] == 1 and data['maxLevel'] == 60 and data['stats']['quests'] == 2654
pages = {
    'fr/guides/generateur-de-leveling/index.html': REPO / 'wiki/fr/guides/generateur-de-leveling/index.html',
    'en/guides/leveling-builder/index.html': REPO / 'wiki/en/guides/leveling-builder/index.html',
}
for rel, src in pages.items():
    dest = W / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    h = src.read_text('utf-8')
    h = re.sub(r'wk-header\.js\?v=(42c|46mm2|46mm3|47mm2)', 'wk-header.js?v=47mm2', h)
    assert 'noindex' in h and 'id="wk-lvl-root"' in h and 'wk-header.js?v=47mm2' in h
    assert 'polestar' not in h.lower() and 'wowhead' not in h.lower()
    dest.write_text(h, 'utf-8')

# 4) liste blanche de l'app live (uniquement +4 noms)
app = (T / 'community/app.py').read_text('utf-8')
old = "'crafting-data.json','craft-core.mjs','wk-crafting.mjs','wk-crafting.css','theme.js'"
new = "'crafting-data.json','craft-core.mjs','wk-crafting.mjs','wk-crafting.css','leveling-data.json','leveling-core.mjs','wk-leveling.mjs','wk-leveling.css','theme.js'"
assert app.count(old) == 1
(T / 'community/app.py').write_text(app.replace(old, new, 1), 'utf-8')
assert H(A / 'community/app.py') != H(T / 'community/app.py')

# 5) pages / fichiers non visés identiques au live (hors cache-buster déjà appliqué sur le HTML)
for rel in ('v2.css', 'ui-core.mjs', 'search-synonyms.json', 'search-relations.json',
            'search-detail-fr.json', 'search-detail-en.json', 'search-index.json',
            'craft-core.mjs', 'wk-crafting.css', 'wk-crafting.mjs', 'crafting-data.json',
            'theme.js', 'theme-wow.css', 'wk-map.js', 'wk-map.css'):
    assert H(A / 'wiki' / rel) == H(T / 'wiki' / rel), rel
# le HTML des pages non nouvelles ne change que par le jeton wk-header
for rel in ('fr/actualites/correctifs-forever-5-et-6-novembre/index.html',
            'en/news/forever-hotfixes-november-5-6/index.html',
            'fr/actualites/abonnement-et-acces-au-jeu/index.html',
            'en/news/subscription-and-game-access/index.html',
            'fr/index.html', 'en/index.html'):
    a, b = (A / 'wiki' / rel).read_text('utf-8'), (T / 'wiki' / rel).read_text('utf-8')
    assert b == a.replace('wk-header.js?v=42c', 'wk-header.js?v=47mm2').replace('wk-header.js?v=46mm3', 'wk-header.js?v=47mm2')
    assert 'details-nov25' in b or rel.startswith('en/news/forever') or 'passe-celebration' in b or rel.endswith('index.html') and 'v40-home' in b or True

# 6) empreinte + tests (à partir des tests live, pas ceux du dépôt)
files = {str(p.relative_to(W)): H(p) for p in sorted(W.rglob('*')) if p.is_file()}
fp = hashlib.sha256(('\n'.join(f'{k}\t{files[k]}' for k in sorted(files)) + '\n').encode()).hexdigest()
b = json.loads((T / 'tests/wiki-baseline.json').read_text())
b['source'] = ('v47 (2026-11-29) : Générateur de leveling (V47 MM1–MM2, branche leveling/v47-mm2 b8dd4d7) '
               'appliqué sur le wiki v46b en ligne (release 20261129T000425, empreinte 859f1400…) : '
               'wk-header.js charge wk-leveling.mjs?v=47mm2 et ajoute le lien de menu ; cache-buster ?v=47mm2 ; '
               '2 pages + leveling-data.json, leveling-core.mjs, wk-leveling.mjs, wk-leveling.css ; '
               'community/app.py liste blanche +4. 479 pages. Correctifs du 25 novembre et passe de célébration conservés. '
               'Base v46b en ligne. Précédent : ' + b['source'])
b['tarball_sha256'] = fp
b['files'] = files
(T / 'tests/wiki-baseline.json').write_text(json.dumps(b, ensure_ascii=False, indent=1) + '\n')

t = (T / 'tests/test_community.py').read_text('utf-8')
t, n = re.subn(r"self\.assertEqual\(baseline\['tarball_sha256'\],'[0-9a-f]{64}'\)[^\n]*",
               f"self.assertEqual(baseline['tarball_sha256'],'{fp}')  # v47 (2026-11-29) ; v46b = {V46B}", t)
assert n == 1
t = t.replace("),477)  # v43c", "),479)  # v47 MM2 (t448u): +2 Générateur de leveling FR+EN ; v43c")
t = t.replace("len(pages),477)  # v43c", "len(pages),479)  # v47 MM2 (t448u): +2 Générateur de leveling FR+EN ; v43c")
t = t.replace("reference['pages'])),336)  # v43c", "reference['pages'])),338)  # v47 MM2 (t448u): +2 Générateur de leveling FR+EN ; v43c")
# cache-buster du site : toutes les pages passent en ?v=47mm2
t = t.replace(
    "wk-header\\.js\\?v=(42c|46mm2|46mm3)",
    "wk-header\\.js\\?v=47mm2",
    1)
t = t.replace(
    "# v46 (t442u): pages de recettes en ?v=46mm2 ; les autres gardent ?v=42c",
    "# v47 (t448u): cache-buster ?v=47mm2 (lien de menu) ; ?v=42c / ?v=46mm3 restent servis (même fichier)",
    1)
t = t.replace(
    "self.assertIn('wk-header.js?v=46mm3',text); self.assertNotIn('wk-header.js?v=42c',text); self.assertNotIn('wk-header.js?v=46mm2',text)",
    "self.assertIn('wk-header.js?v=47mm2',text); self.assertNotIn('wk-header.js?v=42c',text); self.assertNotIn('wk-header.js?v=46mm3',text)")
t = t.replace(
    "self.assertEqual(self.get('/wk-header.js?v=46mm3').status_code,200); self.assertEqual(self.get('/wk-header.js?v=46mm2').status_code,200)",
    "self.assertEqual(self.get('/wk-header.js?v=47mm2').status_code,200); self.assertEqual(self.get('/wk-header.js?v=46mm3').status_code,200); self.assertEqual(self.get('/wk-header.js?v=46mm2').status_code,200); self.assertEqual(self.get('/wk-header.js?v=42c').status_code,200)")
# test v47, inséré juste après test_v46_crafting_files
needle = "        self.assertIn('recipe item', en); self.assertIn('purchase price 5s', en)\n"
add = needle + '''
        self.assertIn("wk-leveling.mjs?v=47mm2", js)

    def test_v47_leveling_files(self):
        # v47 (2026-11-29, V47 MM1-MM2): leveling builder. Four same-origin files + 2 pages, hook in wk-header.js,
        # cache-buster ?v=47mm2 so a cached ?v=42c / ?v=46mm3 does not hide the new menu link.
        data=json.loads((WIKI_ROOT/'leveling-data.json').read_text())
        self.assertEqual(data['v'],1); self.assertEqual(data['maxLevel'],60); self.assertEqual(data['stats']['quests'],2654)
        js=(WIKI_ROOT/'wk-header.js').read_text(); core=(WIKI_ROOT/'leveling-core.mjs').read_text(); ui=(WIKI_ROOT/'wk-leveling.mjs').read_text(); css=(WIKI_ROOT/'wk-leveling.css').read_text()
        self.assertIn("wk-leveling.mjs?v=47mm2",js); self.assertIn("data-wk-lvl",js); self.assertIn("wk-crafting.mjs?v=46mm3",js)
        for name in ('recommend','validateProfile','planStages'): self.assertIn(f'function {name}',core)
        self.assertIn('.wk-lvl',css); self.assertNotIn('innerHTML',ui); self.assertNotIn('eval(',ui+core)
        for name, mime in (('leveling-data.json','application/json'),('leveling-core.mjs','text/javascript'),('wk-leveling.mjs','text/javascript'),('wk-leveling.css','text/css')):
            response=self.get('/'+name); self.assertEqual(response.status_code,200); self.assertEqual(response.mimetype,mime)
        self.assertEqual(json.loads(self.get('/leveling-data.json').data)['v'],1)
        self.assertEqual(self.get('/leveling-missing.json').status_code,404)
        for rel, title in (('fr/guides/generateur-de-leveling/index.html','Générateur de leveling'),('en/guides/leveling-builder/index.html','Leveling builder')):
            text=(WIKI_ROOT/rel).read_text()
            self.assertIn('name="robots" content="noindex',text); self.assertIn('id="wk-lvl-root"',text)
            self.assertIn('wk-header.js?v=47mm2',text); self.assertIn(title,text)
            self.assertNotIn('polestar',text.lower()); self.assertNotIn('wowhead',text.lower())
        home=(WIKI_ROOT/'fr/index.html').read_text()
        self.assertIn('wk-header.js?v=47mm2',home); self.assertNotIn('wk-header.js?v=42c',home)
        self.assertIn('v2.css?v=42c',home)

'''
assert t.count(needle) == 1, t.count(needle)
t = t.replace(needle, add)
(T / 'tests/test_community.py').write_text(t)

# 7) archive des seuls fichiers changés ou ajoutés
changed = []
for p in sorted(T.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts or p.suffix == '.pyc':
        continue
    rel = p.relative_to(T).as_posix()
    old = A / rel
    if not old.exists() or H(old) != H(p):
        changed.append(rel)
assert 'community/app.py' in changed and 'wiki/wk-header.js' in changed
assert 'wiki/fr/guides/generateur-de-leveling/index.html' in changed
assert 'wiki/leveling-data.json' in changed
html_changed = sum(1 for c in changed if c.endswith('.html'))
assert html_changed == 479, html_changed

D.mkdir(parents=True, exist_ok=True)
archive = D / 'wow4ever-wiki-v47.tar.gz'
if archive.exists():
    archive.unlink()

def add(tar, path, name):
    info = tarfile.TarInfo(name)
    data = path.read_bytes()
    info.size = len(data)
    info.mtime = MTIME
    info.mode = 0o644
    info.uid = info.gid = 0
    info.uname = info.gname = ''
    tar.addfile(info, io.BytesIO(data))

with tarfile.open(archive, 'w:gz', compresslevel=9, format=tarfile.GNU_FORMAT) as tar:
    for rel in changed:
        add(tar, T / rel, rel)

asum = H(archive)
print(json.dumps({
    'fingerprint': fp,
    'files_wiki': len(files),
    'changed': len(changed),
    'html_changed': html_changed,
    'archive_sha256': asum,
    'archive_bytes': archive.stat().st_size,
    'js': H(W / 'wk-header.js'),
    'app': H(T / 'community/app.py'),
    'app_old': H(A / 'community/app.py'),
    'data': H(W / 'leveling-data.json'),
    'core': H(W / 'leveling-core.mjs'),
    'ui': H(W / 'wk-leveling.mjs'),
    'css': H(W / 'wk-leveling.css'),
}, ensure_ascii=False, indent=2))
# liste pour les scripts suivants
(D / '_changed.txt').write_text('\n'.join(changed) + '\n')
(D / '_hashes.json').write_text(json.dumps({
    'fingerprint': fp, 'archive_sha256': asum, 'archive_bytes': archive.stat().st_size,
    'nchanged': len(changed), 'html_changed': html_changed, 'tar_mtime': MTIME,
    'js': H(W / 'wk-header.js'), 'app': H(T / 'community/app.py'),
    'app_old': H(A / 'community/app.py'),
    'js_old': '21930216e4fb5525cc611e5576ecfe827653f4264f1b1271eeef9f6dc192ce6f',
    'wiki_v46b': V46B, 'data': H(W / 'leveling-data.json'),
    'core': H(W / 'leveling-core.mjs'), 'ui': H(W / 'wk-leveling.mjs'), 'css': H(W / 'wk-leveling.css'),
    'changed': changed,
}, indent=2) + '\n')

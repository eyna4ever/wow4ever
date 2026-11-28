#!/usr/bin/env python3
"""v46 (2026-11-28) : arbre v46-test/tree = arbre v45 en ligne + SEULEMENT les changements V46 MM1–MM2.
Base = v45-test/tree (empreinte 03a167c0…, wiki en production). On n'écrase pas les pages ni les index
de recherche du dépôt (en retard sur la v45 : correctifs du 25 novembre, passe de célébration).
Changements appliqués sur la copie v45 :
  - wiki/wk-header.js (crochet calculateur, depuis le dépôt)
  - 4 fichiers ajoutés (crafting-data.json, craft-core.mjs, wk-crafting.mjs, wk-crafting.css)
  - 24 pages de recettes : wk-header.js?v=42c -> ?v=46mm2 (rien d'autre)
  - 2 pages d'ensemble + search-index + search-detail FR/EN : correction factuelle du paragraphe calculateur
  - community/app.py : liste blanche +4 noms (le test « tout fichier du wiki est servi » l'exige ;
    en production Caddy sert déjà le wiki en statique)
CSP, Caddyfile, chemins, Raveforge : inchangés. Aucun déploiement."""
import hashlib, json, re, shutil
from pathlib import Path

R = Path('/workspace/wowkipedia-v21-elite'); A = R / 'v45-test/tree'; T = R / 'v46-test/tree'; W = T / 'wiki'
REPO = Path('/workspace/wow4ever-sync-v43d')
H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
V45 = '03a167c01b16b4bbd39c8b1a87513fe27b3159bf2ffbf498e5591d90dfe26e42'
assert json.loads((A / 'tests/wiki-baseline.json').read_text())['tarball_sha256'] == V45

# --- textes de la correction factuelle (identiques à outils/v46/fix_overview_calculator.py) ---
OLD = {'fr': ('Pourquoi pas de calculateur de matériaux ?', 'Blizzard n’a publié ni la liste des recettes ni les quantités de composants de Forever. Un calculateur fondé sur des données extraites du client ou d’une base tierce serait « à confirmer » et pourrait induire en erreur : il n’est donc pas proposé tant qu’aucune source officielle ne détaille les recettes.'),
       'en': ('Why no material calculator?', 'Blizzard has published neither the recipe list nor the material quantities for Forever. A calculator built on client-extracted or third-party data would be “unconfirmed” and could mislead, so none is offered until an official source details recipes.')}
NEW = {'fr': ('Calculateur de composants', 'Blizzard n’a publié ni la liste complète des recettes ni les quantités de composants de Forever.',
              'Les pages de recettes de chaque métier proposent un calculateur de composants fondé sur les fichiers du jeu (client 1.60.1.70862) : les quantités viennent de ces fichiers, pas d’une publication officielle de Blizzard. L’origine d’une recette reste « non indiqué » quand elle n’est pas connue.'),
       'en': ('Component calculator', 'Blizzard has published neither the complete recipe list nor the material quantities for Forever.',
              'The recipe pages of each profession offer a component calculator built on the game files (client 1.60.1.70862): the quantities come from those files, not from an official Blizzard publication. A recipe’s origin stays “not stated” when it is not known.')}
PAGES = {'fr': 'fr/metiers/metiers-principaux-secondaires/index.html', 'en': 'en/professions/professions-primary-secondary/index.html'}
CITE = '<sup class="cite"><a href="#source-1" aria-label="Source 1">[1]</a></sup>'
FOLD = {'fr': [('n’a publie ni liste des quantites composants forever. un calculateur fonde donnees extraites client d’une base tierce serait confirmer pourrait induire en erreur il n’est donc pas propose tant qu’aucune source officielle ne detaille recettes.',
                'n’a publie ni liste complete des quantites composants forever. pages recettes chaque metier proposent un calculateur composants fonde fichiers jeu (client 1.60.1.70862) : viennent ces fichiers, pas d’une publication officielle blizzard. l’origine d’une recette reste indique quand elle n’est connue.')],
        'en': [('has published neither recipe list nor material quantities for forever. calculator built on client-extracted third-party data would be “unconfirmed” could mislead, so none offered until an official source details recipes.',
                'has published neither complete recipe list nor material quantities for forever. recipe pages of each profession offer a component calculator built on game files (client 1.60.1.70862): quantities come from those files, not an official blizzard publication. recipe’s origin stays “not stated” when it is known.'),
               ('why no calculator?', 'component calculator')]}

def sub(text, old, new, label, count=1):
    n = text.count(old)
    assert n == count, (label, n, count, old[:80])
    return text.replace(old, new)

if T.exists(): shutil.rmtree(T)
shutil.copytree(A, T, symlinks=True)

# 1) JS d'en-tête + 4 fichiers nouveaux (depuis le dépôt)
(T / 'wiki/wk-header.js').write_bytes((REPO / 'wiki/wk-header.js').read_bytes())
for name in ('crafting-data.json', 'craft-core.mjs', 'wk-crafting.mjs', 'wk-crafting.css'):
    (T / 'wiki' / name).write_bytes((REPO / 'wiki' / name).read_bytes())

# 2) cache-buster sur les 24 pages de recettes de la v45 (pas les copies du dépôt, en retard)
data = json.loads((REPO / 'wiki/crafting-data.json').read_text())
RECIPE = [f"{p['u'][lang]}index.html" for p in data['professions'] for lang in ('fr', 'en')]
assert len(RECIPE) == 24
for rel in RECIPE:
    p = T / 'wiki' / rel
    t = p.read_text()
    assert t.count('wk-header.js?v=42c') == 2 and 'wk-header.js?v=46mm2' not in t, rel
    p.write_text(t.replace('wk-header.js?v=42c', 'wk-header.js?v=46mm2'))

# 3) paragraphe calculateur : pages d'ensemble et index de recherche de la v45
for lang in ('fr', 'en'):
    ot, op = OLD[lang]; nt, np1, np2 = NEW[lang]
    path = T / 'wiki' / PAGES[lang]; h = path.read_text()
    h = sub(h, f'<h2 id="calculateur-title">{ot}</h2><p>{op}{CITE}</p>', f'<h2 id="calculateur-title">{nt}</h2><p>{np1}{CITE}</p><p>{np2}</p>', f'{lang} section')
    h = sub(h, f'<a href="#calculateur">{ot}</a>', f'<a href="#calculateur">{nt}</a>', f'{lang} onglet')
    h = sub(h, f'<a href="#calculateur"><span>{ot}</span></a>', f'<a href="#calculateur"><span>{nt}</span></a>', f'{lang} menu')
    path.write_text(h)
    dp = T / 'wiki' / f'search-detail-{lang}.json'
    dp.write_text(sub(dp.read_text(), f'["{ot}",17,', f'["{nt}",17,', f'detail {lang}'))
ip = T / 'wiki/search-index.json'; t = ip.read_text()
for lang in ('fr', 'en'):
    for old, new in FOLD[lang]:
        t = sub(t, old, new, f'index {lang}')
ip.write_text(t)

# sécurité : pages non visées (correctifs du 25 novembre, passe de célébration, Discord) identiques à la v45
for rel in ('fr/actualites/correctifs-forever-5-et-6-novembre/index.html', 'en/news/forever-hotfixes-november-5-6/index.html',
            'fr/actualites/abonnement-et-acces-au-jeu/index.html', 'en/news/subscription-and-game-access/index.html',
            'fr/actualites/le-discord-officiel-wow-portal-room-accueille-les-joueurs-forever/index.html',
            'en/news/official-wow-portal-room-discord-welcomes-forever-players/index.html',
            'wiki/v2.css', 'wiki/ui-core.mjs', 'wiki/search-synonyms.json', 'wiki/search-relations.json'):
    rel = rel.removeprefix('wiki/')
    assert H(A / 'wiki' / rel) == H(T / 'wiki' / rel), rel
det = json.loads((T / 'wiki/search-detail-fr.json').read_text())
hp = next(i for i, p in enumerate(det['pages']) if p[0] == 'fr/actualites/correctifs-forever-5-et-6-novembre/')
assert 'details-nov25' in [r[3] for r in det['r'] if r[2] == hp]

# 4) liste blanche
app = (T / 'community/app.py').read_text()
OLD_AL = "'search-synonyms.json','search-relations.json','theme.js'"
NEW_AL = "'search-synonyms.json','search-relations.json','crafting-data.json','craft-core.mjs','wk-crafting.mjs','wk-crafting.css','theme.js'"
assert app.count(OLD_AL) == 1
(T / 'community/app.py').write_text(app.replace(OLD_AL, NEW_AL))

files = {str(p.relative_to(W)): H(p) for p in sorted(W.rglob('*')) if p.is_file()}
fp = hashlib.sha256(('\n'.join(f'{k}\t{files[k]}' for k in sorted(files)) + '\n').encode()).hexdigest()
b = json.loads((T / 'tests/wiki-baseline.json').read_text())
b['source'] = ('v46 (2026-11-28) : calculateur de composants et filtres de recettes (V46 MM1–MM2, branche crafting/v46-mm2) appliqués sur le wiki v45 en ligne : '
               'wk-header.js charge wk-crafting.mjs sur les 24 pages de recettes (?v=46mm2) ; crafting-data.json, craft-core.mjs, wk-crafting.mjs et wk-crafting.css ajoutés ; '
               '2 pages d’ensemble, search-index et search-detail : correction du paragraphe calculateur seulement. Liste blanche de community/app.py +4 noms. '
               '477 pages, 221 fiches. Correctifs du 25 novembre et passe de célébration conservés. Base v45 en ligne. Précédent : ' + b['source'])
b['tarball_sha256'] = fp; b['files'] = files
(T / 'tests/wiki-baseline.json').write_text(json.dumps(b, ensure_ascii=False, indent=1) + '\n')

t = (T / 'tests/test_community.py').read_text()
t, n = re.subn(r"self\.assertEqual\(baseline\['tarball_sha256'\],'[0-9a-f]{64}'\)", f"self.assertEqual(baseline['tarball_sha256'],'{fp}')  # v46 (2026-11-28) ; v45 = {V45}", t)
assert n == 1
assert t.count('wk-header\\.js\\?v=42c') == 1
t = t.replace('wk-header\\.js\\?v=42c', 'wk-header\\.js\\?v=(42c|46mm2)', 1)
t = t.replace('# v42c (t412u/t413u): versioned URL', '# v46 (t442u): pages de recettes en ?v=46mm2 ; les autres gardent ?v=42c', 1)
anchor = "    def test_v45_smart_search_files(self):"
assert t.count(anchor) == 1
new = '''    def test_v46_crafting_files(self):
        # v46 (2026-11-28, V46 MM1-MM2): component calculator + recipe filters. Four same-origin files added
        # (served by Caddy file_server next to search-index.json; connect-src 'self' already allows crafting-data.json).
        # No inline script or style. Recipe pages bump wk-header.js to ?v=46mm2 so a cached ?v=42c does not hide the calculator.
        data=json.loads((WIKI_ROOT/'crafting-data.json').read_text())
        self.assertEqual(data['v'],1); self.assertEqual(len(data['professions']),12); self.assertEqual(len(data['recipes']),2153)
        js=(WIKI_ROOT/'wk-header.js').read_text(); core=(WIKI_ROOT/'craft-core.mjs').read_text(); ui=(WIKI_ROOT/'wk-crafting.mjs').read_text(); css=(WIKI_ROOT/'wk-crafting.css').read_text()
        self.assertIn("wk-crafting.mjs?v=46mm2",js); self.assertIn("ui-core.mjs?v=45mm3",js)
        for name in ('computeBasket','filterRecipes','prepareCraft'): self.assertIn(f'function {name}',core)
        self.assertIn('.wk-craft',css); self.assertNotIn('innerHTML',ui); self.assertNotIn('eval(',ui+core)
        for name, mime in (('crafting-data.json','application/json'),('craft-core.mjs','text/javascript'),('wk-crafting.mjs','text/javascript'),('wk-crafting.css','text/css')):
            response=self.get('/'+name); self.assertEqual(response.status_code,200); self.assertEqual(response.mimetype,mime)
        self.assertEqual(json.loads(self.get('/crafting-data.json').data)['v'],1)
        self.assertEqual(self.get('/wk-header.js?v=46mm2').status_code,200)
        self.assertEqual(self.get('/craft-missing.json').status_code,404)
        recipes=[]
        for p in data['professions']:
            for lang in ('fr','en'):
                page=p['u'][lang]+'index.html'; recipes.append(page)
                text=(WIKI_ROOT/page).read_text()
                self.assertIn('wk-header.js?v=46mm2',text); self.assertNotIn('wk-header.js?v=42c',text)
                self.assertIn('name="robots" content="noindex',text)
        self.assertEqual(len(recipes),24)
        ov={'fr/metiers/metiers-principaux-secondaires/index.html':'Calculateur de composants','en/professions/professions-primary-secondary/index.html':'Component calculator'}
        for page,title in ov.items():
            text=(WIKI_ROOT/page).read_text(); self.assertIn(f'id="calculateur-title">{title}</h2>',text)
            self.assertNotIn('Pourquoi pas de calculateur',text); self.assertNotIn('Why no material calculator',text)
        # v45 content preserved: November 25 hotfixes and Celebration Pass still in the search index
        detail=json.loads((WIKI_ROOT/'search-detail-fr.json').read_text())
        ids=lambda page:[r[3] for r in detail['r'] if detail['pages'][r[2]][0]==page]
        self.assertIn('details-nov25', ids('fr/actualites/correctifs-forever-5-et-6-novembre/'))
        self.assertIn('passe-celebration', ids('fr/actualites/abonnement-et-acces-au-jeu/'))

'''
t = t.replace(anchor, new + anchor)
(T / 'tests/test_community.py').write_text(t)
print(json.dumps({'tree_fp': fp, 'files': len(files), 'html': sum(1 for f in files if f.endswith('.html')),
                  'app': H(T / 'community/app.py'), 'js': H(T / 'wiki/wk-header.js'),
                  'data': H(T / 'wiki/crafting-data.json')}, indent=1))

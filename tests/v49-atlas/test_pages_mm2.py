"""V49 MM2 — contrôles statiques des pages Atlas FR/EN, du module et de la CSP (stdlib uniquement).
Lancer : python3 -m unittest tests/v49-atlas/test_pages_mm2.py
La fumée navigateur est outils/v49/browser49_mm2.py."""
import json, re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
W = ROOT / 'wiki'
PAGES = {'fr': W / 'fr/guides/atlas-mondial/index.html', 'en': W / 'en/guides/world-atlas/index.html'}
JS = (W / 'wk-atlas.mjs').read_text('utf-8')
CSS = (W / 'wk-atlas.css').read_text('utf-8')
HEADER = (W / 'wk-header.js').read_text('utf-8')
APP = (ROOT / 'community/app.py').read_text('utf-8')
D = json.loads((W / 'atlas-data.json').read_text('utf-8'))
PIPE = json.loads((ROOT / 'pipeline/data/atlas/atlas-v49.json').read_text('utf-8'))


class PagesMM2(unittest.TestCase):
    def test_publish_and_pages_are_reproducible(self):
        for script in ('outils/v49/publish_atlas.py', 'outils/v49/make_pages_mm2.py'):
            run = subprocess.run([sys.executable, str(ROOT / script), '--check'], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, script + '\n' + run.stdout + run.stderr[-400:])
        self.assertEqual(D['counts']['markers'], PIPE['counts']['markers'])
        self.assertEqual(D['coverage']['all'], PIPE['coverage']['all'])
        self.assertEqual(len(D['zones']), 50)
        self.assertEqual(len(D['categories']), 20)
        for z in D['zones']:
            self.assertTrue((W / z['chunk']).is_file(), z['chunk'])
            self.assertIn('tiles', z)
        self.assertTrue((W / D['search']).is_file())

    def test_pages_noindex_no_inline_and_hooks(self):
        for lang, path in PAGES.items():
            h = path.read_text('utf-8')
            self.assertIn(f'<html lang="{lang}"', h)
            self.assertNotIn('<meta name="robots" content="noindex,nofollow">', h)
            self.assertEqual(re.findall(r'<script(?![^>]*\bsrc=)[^>]*>', h), [], f'{lang}: script en ligne')
            self.assertNotRegex(h, r'<style\b')
            self.assertNotRegex(h, r'\sstyle="')
            self.assertNotRegex(h, r'\son[a-z]+="')
            self.assertEqual(h.count('id="wk-atlas-root"'), 1)
            self.assertIn('<noscript>', h)
            self.assertEqual(h.count('<h1'), 1)
            self.assertIn('wk-map.css', h)
            self.assertIn('wk-atlas.css?v=49mm2', h)
            self.assertNotIn('<img', h)
            ids = re.findall(r'\bid="([^"]+)"', h)
            self.assertEqual(len(ids), len(set(ids)), f'{lang}: id en double')
            for anchor in re.findall(r'href="#([^"]+)"', h):
                self.assertIn(anchor, ids, f'{lang}: ancre #{anchor}')

    def test_hreflang_reciprocity_and_links_resolve(self):
        alt = {}
        for lang, path in PAGES.items():
            h = path.read_text('utf-8')
            other = 'en' if lang == 'fr' else 'fr'
            alt[lang] = re.search(rf'<link rel="alternate" hreflang="{other}" href="([^"]+)"', h).group(1)
            self.assertEqual(h.count(alt[lang]), 2)
            for href in re.findall(r'href="([^"#][^"]*)"', h):
                if re.match(r'(https?:|/)', href):
                    continue
                self.assertTrue((path.parent / href.split('#')[0].split('?')[0]).resolve().exists(), f'{lang}: lien mort {href}')
        self.assertEqual((PAGES['fr'].parent / alt['fr'] / 'index.html').resolve(), PAGES['en'].resolve())
        self.assertEqual((PAGES['en'].parent / alt['en'] / 'index.html').resolve(), PAGES['fr'].resolve())

    def test_honest_wording_coverage_and_no_third_party_names(self):
        cov = D['coverage']['all']
        for lang, path in PAGES.items():
            text = re.sub(r'<[^>]+>', ' ', path.read_text('utf-8')).lower()
            for name in ('polestar', 'wowhead', 'forever-db', 'cmangos', 'retail', 'icy-veins'):
                self.assertNotIn(name, text, f'{lang}: {name}')
            self.assertIn('à confirmer' if lang == 'fr' else 'to be confirmed', text)
            self.assertIn('non indiqué' if lang == 'fr' else 'not specified', text)
            self.assertIn('non documenté' if lang == 'fr' else 'not documented', text)
            self.assertIn('1.60.1.70862', text)
            self.assertIn(str(cov['n']), text)
            self.assertIn(str(cov['confirmed']), text)
        blob = (JS + CSS).lower()
        for name in ('polestar', 'wowhead', 'forever-db', 'cmangos'):
            self.assertNotIn(name, blob, name)
        empty = [c['id'] for c in D['categories'] if D['counts']['by_category'].get(c['id'], 0) == 0]
        self.assertEqual(set(empty), {'quartermaster', 'fishing', 'skinnable', 'drop-component', 'event'})

    def test_module_is_csp_safe_and_reuses_map(self):
        code = re.sub(r'/\*.*?\*/|(?<!:)//[^\n]*', '', JS, flags=re.S)
        for bad in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'eval(', 'new Function', "setAttribute('style'", 'cssText', 'document.write', 'XMLHttpRequest', 'sendBeacon', 'WebSocket', 'cookie', 'Math.random'):
            self.assertNotIn(bad, code, bad)
        # CSSOM only for pin positions and zoom (same rule as wk-map.js) — no other .style. assignments
        styles = re.findall(r'(?:element\.)?(\w+)\.style\.(\w+)', code)
        allowed = {('b', 'left'), ('b', 'top'), ('stage', 'transform'), ('stage', 'transformOrigin')}
        self.assertTrue(set(styles) <= allowed, styles)
        self.assertIn("from './wk-map.js?v=491e07'", JS)
        self.assertIn("fetch(url, { credentials: 'same-origin' })", JS)
        self.assertIn("new URL(", JS)
        self.assertIn('caches.open', JS)
        self.assertNotRegex(code, r'(?<![.\w])(?:sessionStorage|localStorage|indexedDB)\b')
        self.assertNotRegex(CSS, r'@import|url\(|expression\(')

    def test_header_hook_menu_link_and_whitelist(self):
        self.assertIn("wk-atlas.mjs?v=491e07", HEADER)
        self.assertIn("document.getElementById('wk-atlas-root')", HEADER)
        self.assertIn('data-wk-atlas', HEADER)
        self.assertIn('wk-talents.mjs?v=48mm3', HEADER)  # V48 intact
        self.assertIn('data-wk-lvl', HEADER)
        for f in ('wk-atlas.mjs', 'wk-atlas.css', 'atlas-data.json'):
            self.assertIn(f"'{f}'", APP)
        self.assertIn('assets/atlas/', APP)
        self.assertIn("export { el, T, mainRole, setup }", (W / 'wk-map.js').read_text('utf-8'))

    def test_css_scope(self):
        sel = [s.strip() for blk in re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)) for s in blk.split(',') if not s.strip().startswith('@')]
        self.assertTrue(all('.wk-atlas' in s for s in sel if s), [s for s in sel if '.wk-atlas' not in s][:3])


if __name__ == '__main__':
    unittest.main()

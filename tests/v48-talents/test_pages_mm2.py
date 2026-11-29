"""V48 MM2 — contrôles statiques des deux pages du Simulateur de talents (FR + EN), du module et de la CSP (stdlib uniquement).
Lancer : python3 -m unittest tests/v48-talents/test_pages_mm2.py   (depuis la racine du dépôt). La fumée navigateur est outils/v48/browser48.py."""
import json, re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; W = ROOT / 'wiki'
PAGES = {'fr': W / 'fr/guides/simulateur-de-talents/index.html', 'en': W / 'en/guides/talent-builder/index.html'}
JS = (W / 'wk-talents.mjs').read_text('utf-8'); CSS = (W / 'wk-talents.css').read_text('utf-8'); HEADER = (W / 'wk-header.js').read_text('utf-8')
LVL = (W / 'wk-leveling.mjs').read_text('utf-8'); APP = (ROOT / 'community/app.py').read_text('utf-8')
D = json.loads((W / 'talents-data.json').read_text('utf-8'))


class PagesMM2(unittest.TestCase):
    def test_generator_is_reproducible_and_runtime_data_identical(self):
        run = subprocess.run([sys.executable, str(ROOT / 'outils/v48/make_pages_mm2.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr[-300:])
        self.assertEqual(D, json.loads((ROOT / 'pipeline/data/talents/talents-v48.json').read_text('utf-8')))

    def test_pages_noindex_no_inline_and_hooks(self):
        for lang, path in PAGES.items():
            h = path.read_text('utf-8')
            self.assertIn(f'<html lang="{lang}"', h); self.assertNotIn('<meta name="robots" content="noindex,nofollow">', h)
            self.assertEqual(re.findall(r'<script(?![^>]*\bsrc=)[^>]*>', h), [], f'{lang}: script en ligne')
            self.assertNotRegex(h, r'<style\b'); self.assertNotRegex(h, r'\sstyle="'); self.assertNotRegex(h, r'\son[a-z]+="')
            self.assertEqual(h.count('id="wk-tal-root"'), 1); self.assertIn('<noscript>', h); self.assertEqual(h.count('<h1'), 1)
            self.assertIn('wk-header.js?v=42c', h); self.assertNotIn('<img', h)
            ids = re.findall(r'\bid="([^"]+)"', h); self.assertEqual(len(ids), len(set(ids)), f'{lang}: id en double')
            for anchor in re.findall(r'href="#([^"]+)"', h): self.assertIn(anchor, ids, f'{lang}: ancre #{anchor}')

    def test_hreflang_reciprocity_and_links_resolve(self):
        alt = {}
        for lang, path in PAGES.items():
            h = path.read_text('utf-8'); other = 'en' if lang == 'fr' else 'fr'
            alt[lang] = re.search(rf'<link rel="alternate" hreflang="{other}" href="([^"]+)"', h).group(1)
            self.assertEqual(h.count(alt[lang]), 2)
            for href in re.findall(r'href="([^"#][^"]*)"', h):
                if re.match(r'(https?:|/)', href): continue
                self.assertTrue((path.parent / href.split('#')[0].split('?')[0]).resolve().exists(), f'{lang}: lien mort {href}')
        self.assertEqual((PAGES['fr'].parent / alt['fr'] / 'index.html').resolve(), PAGES['en'].resolve())
        self.assertEqual((PAGES['en'].parent / alt['en'] / 'index.html').resolve(), PAGES['fr'].resolve())

    def test_honest_wording_and_no_third_party_names(self):
        for lang, path in PAGES.items():
            text = re.sub(r'<[^>]+>', ' ', path.read_text('utf-8')).lower()
            for name in ('polestar', 'wowhead', 'forever-db', 'cmangos', 'retail'): self.assertNotIn(name, text, f'{lang}: {name}')
            self.assertIn('à confirmer' if lang == 'fr' else 'to be confirmed', text); self.assertIn('non indiqué' if lang == 'fr' else 'not specified', text)
            self.assertIn('1.60.1.70862', text)
        mod = re.sub(r'//[^\n]*', '', JS).lower()
        for name in ('polestar', 'wowhead', 'forever-db'): self.assertNotIn(name, mod)

    def test_module_is_csp_safe_and_dependency_free(self):
        code = re.sub(r'/\*.*?\*/|(?<!:)//[^\n]*', '', JS, flags=re.S)
        for bad in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'eval(', 'new Function', "setAttribute('style'", '.style.', 'cssText', 'document.write', 'XMLHttpRequest', 'sendBeacon', 'WebSocket', 'cookie', 'Math.random'):
            self.assertNotIn(bad, code, bad)
        self.assertEqual(sorted(set(re.findall(r"fetch\((new URL\([^)]*\))\)", code))), ["new URL('talents-data.json?v=48mm2', ROOT)"])
        self.assertEqual(re.findall(r"^import .* from '([^']+)'", code, flags=re.M), ['./talent-core.mjs?v=48mm3'])
        self.assertEqual(sorted(set(re.findall(r"localStorage\.(\w+)\(", code))), ['getItem', 'setItem']); self.assertEqual(code.count("'wk-tal-v1'"), 1)
        self.assertNotRegex(code, r'(?<![.\w])(?:sessionStorage|indexedDB)\b'); self.assertNotRegex(CSS, r'@import|url\(|expression\(')

    def test_header_hook_menu_link_and_whitelist(self):
        self.assertIn("wk-talents.mjs?v=48mm3", HEADER); self.assertIn("document.getElementById('wk-tal-root')", HEADER); self.assertIn('data-wk-tal', HEADER)
        self.assertIn('wk-crafting.mjs?v=46mm3', HEADER); self.assertIn('data-wk-lvl', HEADER)   # V46/V47 intacts
        for f in ('wk-talents.mjs', 'wk-talents.css', 'talent-core.mjs', 'talents-data.json'): self.assertIn(f"'{f}'", APP)

    def test_leveling_builder_links_to_talent_page(self):
        self.assertIn("'data-wk-tal-link': cls.id", LVL); self.assertIn('fr/guides/simulateur-de-talents', LVL); self.assertIn('en/guides/talent-builder', LVL)
        lv = json.loads((W / 'leveling-data.json').read_text('utf-8'))
        keys = {c['key'].lower() for c in D['classes']}
        self.assertEqual({c['id'] for c in lv['classes']}, keys)   # les ids du générateur = ?c= du simulateur

    def test_css_scope(self):
        sel = [s.strip() for blk in re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)) for s in blk.split(',') if not s.strip().startswith('@')]
        self.assertTrue(all('.wk-tal' in s for s in sel if s), [s for s in sel if '.wk-tal' not in s][:3])


if __name__ == '__main__':
    unittest.main()

"""V47 MM2 — contrôles statiques des deux pages du Générateur de leveling (FR + EN), du module et de la CSP (stdlib uniquement).
Lancer : python3 -m unittest tests/v47-leveling/test_pages_mm2.py   (depuis la racine du dépôt). La fumée navigateur est outils/v47/browser47.py."""
import json, re, subprocess, sys, unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]; W = ROOT / 'wiki'
PAGES = {'fr': W / 'fr/guides/generateur-de-leveling/index.html', 'en': W / 'en/guides/leveling-builder/index.html'}
JS = (W / 'wk-leveling.mjs').read_text('utf-8'); CSS = (W / 'wk-leveling.css').read_text('utf-8'); HEADER = (W / 'wk-header.js').read_text('utf-8')
APP = (ROOT / 'community/app.py').read_text('utf-8')
D = json.loads((W / 'leveling-data.json').read_text('utf-8'))


class PagesMM2(unittest.TestCase):
    def test_generator_is_reproducible(self):
        run = subprocess.run([sys.executable, str(ROOT / 'outils/v47/make_pages_mm2.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr[-300:])

    def test_pages_noindex_no_inline_and_hooks(self):
        for lang, path in PAGES.items():
            h = path.read_text('utf-8')
            self.assertIn(f'<html lang="{lang}"', h); self.assertNotIn('<meta name="robots" content="noindex,nofollow">', h)
            self.assertEqual(re.findall(r'<script(?![^>]*\bsrc=)[^>]*>', h), [], f'{lang}: script en ligne')
            self.assertNotRegex(h, r'<style\b'); self.assertNotRegex(h, r'\sstyle="'); self.assertNotRegex(h, r'\son[a-z]+="')
            self.assertEqual(h.count('id="wk-lvl-root"'), 1); self.assertIn('<noscript>', h)
            self.assertIn('class="article-section wk-lvl"', h); self.assertEqual(h.count('<h1'), 1)
            self.assertIn('wk-header.js?v=42c', h); self.assertNotIn('<img', h)
            ids = re.findall(r'\bid="([^"]+)"', h); self.assertEqual(len(ids), len(set(ids)), f'{lang}: id en double')
            for anchor in re.findall(r'href="#([^"]+)"', h): self.assertIn(anchor, ids, f'{lang}: ancre #{anchor}')

    def test_hreflang_reciprocity_and_links_resolve(self):
        alt = {}
        for lang, path in PAGES.items():
            h = path.read_text('utf-8'); other = 'en' if lang == 'fr' else 'fr'
            alt[lang] = re.search(rf'<link rel="alternate" hreflang="{other}" href="([^"]+)"', h).group(1)
            self.assertEqual(h.count(alt[lang]), 2, 'alternate + sélecteur de langue')
            for href in re.findall(r'href="([^"#][^"]*)"', h):
                if re.match(r'(https?:|/)', href): continue
                target = (path.parent / href.split('#')[0].split('?')[0]).resolve()
                self.assertTrue(target.exists(), f'{lang}: lien mort {href}')
        self.assertTrue((PAGES['fr'].parent / alt['fr'] / 'index.html').resolve() == PAGES['en'].resolve())
        self.assertTrue((PAGES['en'].parent / alt['en'] / 'index.html').resolve() == PAGES['fr'].resolve())

    def test_no_third_party_site_names_in_visible_text(self):
        for lang, path in PAGES.items():
            h = path.read_text('utf-8'); text = re.sub(r'<[^>]+>', ' ', h).lower()
            for name in ('polestar', 'wowhead', 'forever-db', 'cmangos', 'efficient games'): self.assertNotIn(name, text, f'{lang}: {name}')
            self.assertIn('sources-et-licences/' if lang == 'fr' else 'sources-and-licences/', h)
            self.assertIn('à confirmer' if lang == 'fr' else 'to be confirmed', h)
        mod = re.sub(r"//[^\n]*", '', JS).lower()
        for name in ('polestar', 'wowhead', 'forever-db'): self.assertNotIn(name, mod)

    def test_official_sources_listed(self):
        for lang, path in PAGES.items():
            h = path.read_text('utf-8')
            urls = re.findall(r'<li id="source-\d"><span class="source-number">\[\d\]</span> <span class="source-lines"><a href="([^"]+)"', h)
            self.assertEqual(len(urls), 2)
            for u in urls: self.assertEqual(urlparse(u).netloc, 'news.blizzard.com')
            self.assertTrue(all(('/fr-fr/' if lang == 'fr' else '/en-us/') in u for u in urls))

    def test_module_is_csp_safe_and_dependency_free(self):
        code = re.sub(r'/\*.*?\*/|//[^\n]*', '', JS, flags=re.S)
        for bad in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'eval(', 'new Function', "setAttribute('style'", '.style.', 'cssText', 'document.write', 'XMLHttpRequest', 'sendBeacon', 'WebSocket', 'cookie'):
            self.assertNotIn(bad, code, bad)
        self.assertEqual(sorted(set(re.findall(r"fetch\((new URL\([^)]*\))\)", code))), ["new URL('leveling-data.json?v=47mm2', import.meta.url)"])
        self.assertEqual(re.findall(r"^import .* from '([^']+)'", code, flags=re.M), ['./leveling-core.mjs?v=47mm2'])
        self.assertEqual(re.findall(r"localStorage\.(\w+)\(", code), ['getItem', 'setItem']); self.assertEqual(code.count("'wk-lvl-v1'"), 1)
        self.assertNotRegex(code, r'(?<![.\w])(?:sessionStorage|indexedDB)\b')
        self.assertNotRegex(CSS, r'@import|url\(|expression\(')

    def test_header_hook_and_whitelist(self):
        self.assertIn("wk-leveling.mjs?v=48mm2", HEADER); self.assertIn("document.getElementById('wk-lvl-root')", HEADER)
        self.assertIn('data-wk-lvl', HEADER); self.assertIn('wk-crafting.mjs?v=46mm3', HEADER)   # V46 intact
        for f in ('wk-leveling.mjs', 'wk-leveling.css', 'leveling-core.mjs', 'leveling-data.json'): self.assertIn(f"'{f}'", APP)

    def test_profession_links_target_real_pages(self):
        for x in D['professions']:
            for lang in ('fr', 'en'): self.assertTrue((W / x['u'][lang] / 'index.html').exists(), x['id'])
            self.assertIn('calculateur', (W / 'wk-crafting.mjs').read_text('utf-8'))

    def test_css_scope(self):
        sel = [s.strip() for blk in re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)) for s in blk.split(',') if not s.strip().startswith('@')]
        self.assertTrue(all('.wk-lvl' in s for s in sel if s), [s for s in sel if '.wk-lvl' not in s][:3])


if __name__ == '__main__':
    unittest.main()

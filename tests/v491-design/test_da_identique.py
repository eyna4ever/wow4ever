"""Étape 22, lots « identique » (t564u/t565u) : en-tête, bandeau et accueil de la maquette 00 (contrôles statiques)."""
import json, re, unittest
from pathlib import Path
W = Path(__file__).resolve().parents[2] / 'wiki'

class DaIdentique(unittest.TestCase):
    def test_bandeau_sur_chaque_page(self):
        missing = [p for p in W.rglob('*.html') if 'data-wk-header' in (t := p.read_text('utf-8')) and ('e22-band:debut' not in t or 'is-da" data-wk-header' not in t)]
        self.assertEqual(missing[:5], [])

    def test_accueil_maquette_00(self):
        for rel in ('fr/index.html', 'en/index.html', 'index.html'):
            t = (W / rel).read_text('utf-8')
            for cls in ('wk-da-band', 'wk-da-tools', 'wk-da-atlas', 'wk-da-fiche', 'wk-da-statsbar', 'wk-da-newsbox', 'wk-da-guidesbox'):
                self.assertIn(cls, t, (rel, cls))
            self.assertEqual(t.count('id="hero-title"'), 1, rel)
            self.assertNotIn(' style="', t[t.find('e22-da:debut'):t.find('e22-da:fin')], rel)

    def test_donnees_reelles(self):
        for lang in ('fr', 'en'):
            news = json.loads((W / f'data/da-actualites-{lang}.json').read_text('utf-8'))
            self.assertGreaterEqual(len(news), 3)
            for n in news:
                self.assertTrue((W / n['u'].strip('/') / 'index.html').exists(), n['u'])

    def test_lot3_pages_01_02_03_11(self):
        for rel in ('fr/encyclopedie', 'en/encyclopedia', 'fr/guides/atlas-mondial', 'en/guides/world-atlas', 'fr/wiki', 'en/wiki'):
            s = (W / rel / 'index.html').read_text('utf-8')
            blk = re.search(r'<!-- e22-page:debut -->(.*?)<!-- e22-page:fin -->', s, re.S)
            self.assertIsNotNone(blk, rel)
            self.assertNotIn(' style=', blk.group(1), rel)
            self.assertNotIn('<script', blk.group(1), rel)
            for i in set(re.findall(r' id="([^"]+)"', s)):
                self.assertEqual(s.count(f' id="{i}"'), 1, (rel, i))
        for rel in ('fr/guides/atlas-mondial', 'en/guides/world-atlas'):
            self.assertEqual((W / rel / 'index.html').read_text('utf-8').count('id="wk-atlas-root"'), 1)
        n = 0
        for f in W.glob('[fe][rn]/**/index.html'):
            s = f.read_text('utf-8')
            if 'v39-layout is-entry' in s:
                n += 1
                self.assertEqual(s.count('<!-- e22-side:debut -->'), 1, f)
                self.assertNotIn(' style=', s.split('<!-- e22-side:debut -->')[1].split('<!-- e22-side:fin -->')[0])
        self.assertGreater(n, 6000)
        home = (W / 'fr/index.html').read_text('utf-8')
        self.assertIn('Grande griffe de gnoll', home)  # butin officiel réel de Lardeur (PNJ 448)

    def test_lot4_pages_05_06_12_13_14_16(self):
        for rel in ('fr/creatures/bestiaire', 'en/creatures/bestiary', 'fr/actualites', 'en/news', 'fr/guides', 'en/guides'):
            s = (W / rel / 'index.html').read_text('utf-8')
            blk = re.search(r'<!-- e22-page:debut -->(.*?)<!-- e22-page:fin -->', s, re.S)
            self.assertIsNotNone(blk, rel)
            self.assertNotIn(' style=', blk.group(1), rel)
            self.assertNotIn('<script', blk.group(1), rel)
        self.assertIn('data-wk-da-bestiary', (W / 'fr/creatures/bestiaire/index.html').read_text('utf-8'))
        self.assertIn('>Guides</p>', (W / 'fr/guides/index.html').read_text('utf-8'))
        art = (W / 'fr/actualites/calendrier-forever/index.html').read_text('utf-8')
        self.assertIn('wk-da-art', art)
        self.assertIn('data-wk-da-section="article"', art)
        css = (Path(__file__).resolve().parents[2] / 'outils/etape22/da-identique.css').read_text('utf-8')
        for sel in ('.wk-panel-loot .wk-loot-table thead th', 'body.wk-da-art', 'body.community .wk-forum-empty'):
            self.assertIn(sel, css)
        tpl = Path(__file__).resolve().parents[2] / 'community/templates'
        forum = (tpl / 'forum.html').read_text('utf-8')
        base = (tpl / 'base.html').read_text('utf-8')
        for hook in ('wk-da-layout is-2col is-forum', 'f-banniere', 'f-bulles', '{% block band_qid %}forum-q{% endblock %}', 'id="forum-category"', 'wk-forum-table', 'Charte du jeu de rôle'):
            self.assertIn(hook, forum + base, hook)
        self.assertIn('<!-- e22-band:debut -->', base)
        for t in (forum, base):
            self.assertNotRegex(t, r'\sstyle="|<style|<script(?![^>]*\bsrc=")')

    def test_visuels_maquettes_seulement(self):
        css = (Path(__file__).resolve().parents[2] / 'outils/etape22/da-identique.css').read_text('utf-8')
        for u in re.findall(r'url\("([^"]+)"\)', css):
            if not u.startswith('data:'):
                self.assertTrue(u.startswith('assets/da-maquettes/') or u == 'assets/marcellus-latin.woff2', u)
                self.assertTrue((W / u).exists(), u)

if __name__ == '__main__':
    unittest.main()

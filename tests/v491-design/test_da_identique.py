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

    def test_visuels_maquettes_seulement(self):
        css = (Path(__file__).resolve().parents[2] / 'outils/etape22/da-identique.css').read_text('utf-8')
        for u in re.findall(r'url\("([^"]+)"\)', css):
            if not u.startswith('data:'):
                self.assertTrue(u.startswith('assets/da-maquettes/') or u == 'assets/marcellus-latin.woff2', u)
                self.assertTrue((W / u).exists(), u)

if __name__ == '__main__':
    unittest.main()

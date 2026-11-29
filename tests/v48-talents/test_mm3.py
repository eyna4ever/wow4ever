"""V48 MM3 — comparateur et césure des noms de talents (stdlib uniquement).
Lancer : python3 -m unittest tests/v48-talents/test_mm3.py   (depuis la racine du dépôt)."""
import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; W = ROOT / 'wiki'
JS = (W / 'wk-talents.mjs').read_text('utf-8'); CSS = (W / 'wk-talents.css').read_text('utf-8')
CORE = (W / 'talent-core.mjs').read_text('utf-8')


class Mm3(unittest.TestCase):
    def test_tile_names_do_not_break_mid_word_without_hyphen(self):
        m = re.search(r'\.wk-tal-node \.wk-tal-nm\{([^}]+)\}', CSS)
        self.assertIsNotNone(m); body = m.group(1)
        self.assertIn('hyphens:auto', body); self.assertIn('-webkit-hyphens:auto', body)
        self.assertIn('overflow-wrap:normal', body); self.assertIn('word-break:normal', body)
        self.assertNotIn('overflow-wrap:break-word', body); self.assertNotIn('overflow-wrap:anywhere', body)
        self.assertNotIn('word-break:break-all', body)
        self.assertIn("{class: 'wk-tal-nm', lang,", JS)
        self.assertIn("rootEl.setAttribute('lang', lang)", JS)

    def test_comparator_uses_core_and_is_csp_safe(self):
        self.assertIn('function renderCmp()', JS); self.assertIn('C.compare(', JS); self.assertIn("export function compare(", CORE)
        self.assertIn('wk-tal-cmp-t', JS); self.assertIn('data-cmp-out', JS)
        self.assertIn('cmpNeed', JS); self.assertIn('cmpClass', JS); self.assertIn('cmpSame', JS)
        self.assertIn('parseShare', JS)
        # sources : configuration, build actuel, lien ou code
        self.assertIn('cmpCurrent', JS); self.assertIn('cmpPaste', JS)
        code = re.sub(r'/\*.*?\*/|(?<!:)//[^\n]*', '', JS, flags=re.S)
        for bad in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'eval(', 'new Function', "setAttribute('style'", '.style.', 'cssText'):
            self.assertNotIn(bad, code, bad)

    def test_css_comparator_is_scoped_and_stacked_on_mobile(self):
        self.assertIn('.wk-tal-cmp-sides{display:flex;flex-direction:column', CSS)
        self.assertIn('.wk-tal-cmp-sides{flex-direction:row}', CSS)  # à partir de 700px
        sel = [s.strip() for blk in re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)) for s in blk.split(',') if not s.strip().startswith('@')]
        self.assertTrue(all('.wk-tal' in s for s in sel if s), [s for s in sel if '.wk-tal' not in s][:3])
        self.assertNotRegex(CSS, r'@import|url\(|expression\(')

    def test_cache_buster_mm3(self):
        self.assertIn('wk-talents.css?v=48mm3', JS)
        self.assertIn("from './talent-core.mjs?v=48mm3'", JS)
        self.assertIn('wk-talents.mjs?v=48mm3', (W / 'wk-header.js').read_text('utf-8'))


if __name__ == '__main__':
    unittest.main()

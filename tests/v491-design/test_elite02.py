"""elite-02: sidebar counts from catalog + loot sheets, contrast AA stays at 0 failures."""
import json
import unittest
from pathlib import Path

from contrast_audit import run

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e07"

class Elite02Chrome(unittest.TestCase):
    def test_sidebar_uses_real_creature_and_item_counts(self):
        html = (WIKI / "fr/objets/cursed-felblade-14145/index.html").read_text(encoding="utf-8")
        self.assertIn('wk-design.css?v=491e07', html)
        # catalog 14 + 1018 loot creatures; catalog 9 + 1890 loot items (no overlap)
        self.assertIn('<span class="wk-label">Créatures</span><span class="wk-count">1032</span>', html)
        self.assertIn('<span class="wk-label">Objets</span><span class="wk-count">1899</span>', html)
        ency = (WIKI / "fr/encyclopedie/index.html").read_text(encoding="utf-8")
        self.assertIn("1032", ency)
        self.assertIn("1899", ency)
        self.assertNotIn('<span class="wk-label">Créatures</span><span class="wk-count">14</span>', html)
        self.assertNotIn('<span class="wk-label">Objets</span><span class="wk-count">9</span>', html)

    def test_home_header_counts_and_no_side(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn("no-side", home)
        self.assertNotIn('id="v39-side"', home)
        self.assertIn("1032", home)
        self.assertIn("1899", home)
        self.assertIn("491e07", home)

    def test_onyxia_loot_inject_preserved(self):
        html = (WIKI / "fr/creatures/onyxia/index.html").read_text(encoding="utf-8")
        self.assertIn('data-loot-source="creature:10184"', html)
        self.assertIn("491e07", html)

class Elite02Contrast(unittest.TestCase):
    def test_representative_pages_meet_wcag_aa(self):
        data = run()
        fails = data.get("failures") or []
        sample = "\n".join(
            f"{f['ratio']}:1 {f['fg']} on {f['bg']} {f['viewport']} {f['page']} “{f.get('text','')[:60]}”"
            for f in sorted(fails, key=lambda x: x["ratio"])[:12]
        )
        self.assertEqual(data["count"], 0, msg=f"{data['count']} contrast failures\n{sample}")

if __name__ == "__main__":
    unittest.main()

"""Etape 05b — couleurs kit et affichage de l'index d'actualités."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FR = ROOT / "wiki/fr/actualites/index.html"
EN = ROOT / "wiki/en/news/index.html"
NEWS_CSS = (ROOT / "wiki/wk-news.css").read_text(encoding="utf-8")
DASH_CSS = (ROOT / "wiki/wk-dashboard.css").read_text(encoding="utf-8")


class RefonteEtape05bColorsLayout(unittest.TestCase):
    def test_news_css_uses_elite_tokens_not_historical_bg(self):
        self.assertIn("--wk-elite-bg", NEWS_CSS)
        self.assertIn("#07131f", NEWS_CSS)
        self.assertIn("#0b1c2a", NEWS_CSS)
        self.assertIn("--wk-elite-border", NEWS_CSS)
        self.assertIn("--wk-elite-text", NEWS_CSS)
        self.assertIn("--wk-elite-blue", NEWS_CSS)
        self.assertIn("is-community", NEWS_CSS)
        self.assertIn("is-guide", NEWS_CSS)
        self.assertNotIn("#0D1117", NEWS_CSS)
        self.assertNotIn("#0d1117", NEWS_CSS)

    def test_dashboard_css_harmonized_without_changing_historical_tokens(self):
        self.assertIn("body.is-home", DASH_CSS)
        self.assertIn("--wk-elite-bg", DASH_CSS)
        self.assertIn("--wk-elite-border", DASH_CSS)
        design = (ROOT / "wiki/wk-design.css").read_text(encoding="utf-8")
        # historical token left intact
        self.assertRegex(design, r"--wk-bg:\s*#0[Dd]1117")

    def test_rail_is_sibling_of_main_column(self):
        for path in (FR, EN):
            html = path.read_text(encoding="utf-8")
            self.assertIn('wk-site.css?v=491e38', html)  # étape 22 : feuille unique (section 16 = actualités)
            self.assertRegex(html, r'</div>\s*<nav class="v39-side')
            start = html.find('<div class="v39-main">')
            side = html.find('<nav class="v39-side')
            self.assertGreater(start, 0)
            self.assertGreater(side, start)
            depth = 0
            pos = start
            close = None
            while pos < side:
                if html.startswith("<div", pos):
                    depth += 1
                    pos = html.find(">", pos) + 1
                    continue
                if html.startswith("</div>", pos):
                    depth -= 1
                    if depth == 0:
                        close = pos
                        break
                    pos += 6
                    continue
                pos += 1
            self.assertIsNotNone(close)
            self.assertLess(close, side)

    def test_real_category_classes_only(self):
        fr = FR.read_text(encoding="utf-8")
        self.assertIn('wk-ds-cat is-news', fr)
        self.assertIn('wk-ds-cat is-guide', fr)
        self.assertIn('wk-ds-cat is-community', fr)
        self.assertIn(">Communauté<", fr)
        self.assertIn(">Bien débuter<", fr)
        self.assertIn(">Actualités<", fr)
        # no invented mockup labels
        self.assertNotIn(">MISE À JOUR<", fr)
        self.assertNotIn(">CORRECTIFS<", fr)

    def test_homes_use_bumped_dashboard_css(self):
        for rel in ("wiki/fr/index.html", "wiki/en/index.html", "wiki/index.html"):
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("wk-site.css?v=491e38", html)
            self.assertIn("wk-dashboard.js?v=491e37", html)

    def test_fr_toggle_is_in_french(self):
        fr = FR.read_text(encoding="utf-8")
        self.assertIn("</svg><span>Encyclopédie</span></button>", fr)
        en = EN.read_text(encoding="utf-8")
        self.assertIn("</svg><span>Encyclopedia</span></button>", en)


if __name__ == "__main__":
    unittest.main()

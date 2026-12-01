"""Étape 14 : sommaire fidèle, bandeau et rail, fiches harmonisées, jeton 491e28."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
NAV = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")
CSS = (WIKI / "wk-nav-v13.css").read_text(encoding="utf-8")
APP = (ROOT / "community" / "app.py").read_text(encoding="utf-8")


class RefonteEtape14(unittest.TestCase):
    def test_token_491e30(self):
        self.assertIn("import('./wk-nav-v13.js?v=491e30')", HEADER)
        self.assertIn("const VER = '491e30'", NAV)
        self.assertIn("wk-nav-v13.css?v=", NAV)
        self.assertIn("wk-header.js?v=491e33", (WIKI / "fr/index.html").read_text(encoding="utf-8"))
        self.assertIn("wk-header.js?v=491e33", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))
        self.assertIn("wk-header.js?v=491e33", (WIKI / "en/zones/durotar/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("wk-header.js?v=491e27", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))
        # historical tokens that must stay
        self.assertIn("SEARCH_V = '491e08'", HEADER)
        self.assertIn("HEADER_V = '491e08'", HEADER)
        self.assertIn('wk-design.css?v=491e33', (WIKI / "fr/index.html").read_text(encoding="utf-8"))

    def test_sommaire_layout_shared_only(self):
        self.assertIn("function arrangeZoneSommaire", NAV)
        self.assertIn("wk-v13-aside-pano", NAV)
        self.assertIn("is-copy-only", NAV)
        self.assertIn("min-width: 1100px", NAV)
        self.assertIn("wk-v13-fiche-hero.is-copy-only", CSS)
        self.assertIn("wk-v13-aside-pano", CSS)
        # Type and levels stay sourced: no invented « Zone extérieure » or 1–15
        self.assertNotIn("Zone extérieure", NAV)
        self.assertNotIn("1-15", NAV)
        self.assertNotIn("1 – 15", NAV)

    def test_fact_card_icons_and_sheets(self):
        self.assertIn("ICONS.continent", NAV)
        self.assertIn("ICONS.faction", NAV)
        self.assertIn("ICONS.niveau", NAV)
        self.assertIn("ICONS.capitale", NAV)
        self.assertIn("ICONS.type", NAV)
        self.assertIn("function enhanceSheets", NAV)
        self.assertIn("wk-v13-sheet", NAV)
        self.assertIn("wk-v13-sheet", CSS)
        self.assertIn("wk-key-icon", CSS)

    def test_banner_and_rail_finalized(self):
        self.assertIn("localStorage", NAV)
        self.assertIn("wk-rail", NAV)
        self.assertIn("forum.href = '/community/'", NAV)
        self.assertIn("ICONS.forum", NAV)
        self.assertIn("content: none", CSS)
        self.assertIn("justify-content: center !important", CSS)
        self.assertIn("Navigation latérale", NAV)
        self.assertNotIn("gamepad", CSS.lower())
        self.assertNotIn("gamepad", NAV.lower())
        self.assertNotIn("Outreterre", NAV)
        self.assertNotIn("Outland", NAV)

    def test_maps_footer_csp_untouched(self):
        duro = (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8")
        self.assertIn("id=\"carte-interactive\"", duro)
        self.assertIn("Site indépendant et non officiel de Blizzard Entertainment", (WIKI / "fr/index.html").read_text(encoding="utf-8"))
        self.assertIn("'wk-nav-v13.js'", APP)
        self.assertIn("'wk-nav-v13.css'", APP)
        self.assertFalse((ROOT / "Caddyfile").exists())
        self.assertIn("midFromIndexId", HEADER)
        self.assertIn("retargetToAtlas", HEADER)
        armory = (WIKI / "fr/guides/armurerie/index.html").read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex,nofollow"', armory)

    def test_forum_redirects_and_nav_point_to_community(self):
        self.assertIn("forum.href = '/community/'", NAV)
        fr = (WIKI / "fr/forum/index.html").read_text(encoding="utf-8")
        en = (WIKI / "en/forum/index.html").read_text(encoding="utf-8")
        self.assertIn('url=/community/', fr)
        self.assertIn('url=/community/', en)
        self.assertIn('noindex,nofollow', fr)
        self.assertIn('noindex,nofollow', en)
        sm = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn("/fr/forum/", sm)
        self.assertNotIn("/en/forum/", sm)
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/community/"', home)
        self.assertNotIn('href="/fr/forum/"', home)

    def test_lazy_images_helper(self):
        self.assertIn("function enhanceLazyImages", NAV)
        self.assertIn("img.loading = 'lazy'", NAV)



if __name__ == "__main__":
    unittest.main()

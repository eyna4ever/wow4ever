"""Étape 13 : chrome de navigation partagé, sans donnée inventée, CSP/SEO inchangés."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
NAV = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")
CSS = (WIKI / "wk-nav-v13.css").read_text(encoding="utf-8")
APP = (ROOT / "community/app.py").read_text(encoding="utf-8")


class RefonteEtape13(unittest.TestCase):
    def test_shared_module_is_versioned_and_loaded(self):
        self.assertIn("import('./wk-nav-v13.js?v=491e24')", HEADER)
        self.assertIn("const VER = '491e24'", NAV)
        self.assertIn("wk-nav-v13.css?v=", NAV)
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-header.js?v=491e24", home)
        self.assertIn("wk-header.js?v=491e24", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))

    def test_rail_pref_and_keyboard(self):
        self.assertIn("localStorage", NAV)
        self.assertIn("wk-rail", NAV)
        self.assertIn("ArrowDown", NAV)
        self.assertIn("Escape", NAV)
        self.assertIn("min-height: 44px", CSS)
        self.assertIn("@media (max-width: 899px)", CSS)
        self.assertIn("@media (min-width: 2560px)", CSS)
        self.assertNotIn("gamepad", CSS.lower())
        self.assertNotIn("gamepad", NAV.lower())

    def test_no_outland_invented_and_no_fake_levels(self):
        self.assertNotIn("Outreterre", NAV)
        self.assertNotIn("Outland", NAV)
        self.assertNotIn("1-15", NAV)
        self.assertNotIn("1 – 15", NAV)
        self.assertIn("eastern-kingdoms", NAV)
        self.assertIn("kalimdor", NAV)
        self.assertIn("atlas-data.json", NAV)

    def test_armory_stays_disabled(self):
        self.assertIn("Armurerie (préparation)", NAV)
        self.assertIn("btn.disabled = true", NAV)
        sm = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn("/fr/guides/armurerie/", sm)
        self.assertIn('name="robots" content="noindex,nofollow"', (WIKI / "fr/guides/armurerie/index.html").read_text(encoding="utf-8"))

    def test_csp_and_community_allowlist(self):
        self.assertFalse((ROOT / "Caddyfile").exists())
        self.assertIn("'wk-nav-v13.js'", APP)
        self.assertIn("'wk-nav-v13.css'", APP)
        self.assertIn("midFromIndexId", HEADER)
        self.assertIn("retargetToAtlas", HEADER)
        self.assertIn("SEARCH_V = '491e08'", HEADER)
        self.assertNotIn("<style", HEADER)

    def test_footer_independence_untouched(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn("Site indépendant et non officiel de Blizzard Entertainment", home)
        duro = (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8")
        # existing Durotar content must remain
        self.assertIn("id=\"carte-interactive\"", duro)
        self.assertIn("id=\"page-title\"", duro)

    def test_etape13b_density_and_honest_card(self):
        self.assertIn("function relocateDensity", NAV)
        self.assertIn("wk-v13-density-slot", NAV)
        self.assertIn("wanted = /^(Continent|Type|Localisation|Continent|Type|Location)$/i", NAV)
        self.assertNotIn("Niveau conseillé", NAV)
        self.assertNotIn("Faction principale", NAV)
        self.assertIn("overflow-x: hidden", CSS)
        self.assertNotIn("gamepad", CSS.lower())
        self.assertNotIn("Outreterre", NAV)

    def test_etape13c_vestiges_poster_and_centered_nav(self):
        self.assertIn("function compactMapFilters", NAV)
        self.assertIn("wk-v13-map-legend", NAV)
        self.assertIn("wk-v13-map-legend", CSS)
        self.assertIn(".wk-v13-flyout[hidden]", CSS)
        self.assertIn("justify-content: center !important", CSS)
        self.assertIn("border-radius: 14px", CSS)
        self.assertNotIn("Outreterre", NAV)
        self.assertNotIn("gamepad", NAV.lower())

if __name__ == "__main__":
    unittest.main()

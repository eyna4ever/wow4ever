"""Étape 09 — thème élite des outils existants (leveling, talents, métiers, cartes). Rien n’est inventé."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"

TOOLS = [
    WIKI / "fr/guides/generateur-de-leveling/index.html",
    WIKI / "en/guides/leveling-builder/index.html",
    WIKI / "fr/guides/simulateur-de-talents/index.html",
    WIKI / "en/guides/talent-builder/index.html",
    WIKI / "fr/guides/atlas-mondial/index.html",
    WIKI / "en/guides/world-atlas/index.html",
]


class Elite09Tools(unittest.TestCase):
    def test_tool_pages_have_shell_density_and_shared_css(self):
        for path in TOOLS:
            with self.subTest(path=str(path.relative_to(WIKI))):
                t = path.read_text(encoding="utf-8")
                self.assertIn('class="wk-ds-shell"', t)
                self.assertIn('data-wk-density="confort"', t)
                self.assertIn("data-wk-density-value=\"ultra\"", t)
                self.assertIn("data-wk-density-value=\"compact\"", t)
                self.assertIn("data-wk-density-value=\"confort\"", t)
                self.assertIn("data-wk-density-value=\"tv\"", t)
                self.assertIn("wk-site.css?v=491e38", t)  # étape 22 : feuille unique (section 14 = outils)
                self.assertIn("wk-density.js?v=491e10", t)
                self.assertIn("wk-site.css?v=491e38", t)
                self.assertIn("wk-header.js?v=491e38", t)
                # SEO hooks preserved
                self.assertIn('rel="canonical"', t)
                self.assertIn('hreflang', t)

    def test_existing_roots_and_modules_unchanged_in_purpose(self):
        fr_lvl = (WIKI / "fr/guides/generateur-de-leveling/index.html").read_text(encoding="utf-8")
        self.assertIn('id="wk-lvl-root"', fr_lvl)
        self.assertIn("wk-leveling.mjs?v=491e37", Path(WIKI / "wk-header.js").read_text(encoding="utf-8"))
        fr_tal = (WIKI / "fr/guides/simulateur-de-talents/index.html").read_text(encoding="utf-8")
        self.assertIn('id="wk-tal-root"', fr_tal)
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("wk-talents.mjs?v=491e37", header)
        self.assertIn("wk-crafting.mjs?v=491e37", header)
        self.assertIn("recettes-(?!et-plans-avances)", header)

    def test_shared_css_uses_elite_tokens_and_is_mobile_friendly(self):
        css = (WIKI / "wk-tools.css").read_text(encoding="utf-8")
        for tok in ("--wk-elite-bg", "--wk-elite-panel", "--wk-elite-gold", "--wk-elite-text", "--wk-elite-min-tap"):
            self.assertIn(tok, css)
        self.assertIn(".wk-lvl", css)
        self.assertIn(".wk-tal", css)
        self.assertIn(".wk-craft", css)
        self.assertIn(".wk-map-card", css)
        self.assertIn("--wk-atlas-zoom", css)  # compat positions, inerte sans is-focus
        self.assertNotIn("@import", css)
        self.assertNotIn("http://", css)

    def test_modules_load_shared_theme(self):
        for name in ("wk-leveling.mjs", "wk-talents.mjs", "wk-crafting.mjs", "wk-map.js"):
            t = (WIKI / name).read_text(encoding="utf-8")
            # étape 22 : la page charge wk-site.css ; le module n'injecte son ancienne feuille qu'en repli
            self.assertIn('link[href*="wk-site.css"]', t, name)
            self.assertRegex(t, r"wk-(leveling|talents|crafting|tools)\.css\?v=[0-9a-z]+")
        self.assertIn("wk-elite-shell.js", (WIKI / "wk-crafting.mjs").read_text(encoding="utf-8"))
        self.assertIn("wk-map.js?v=491e37", (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8"))

    def test_no_invented_tool_features(self):
        # No new generator fields, no armory, no fake popular guides
        for name in ("wk-leveling.mjs", "wk-talents.mjs", "wk-crafting.mjs"):
            t = (WIKI / name).read_text(encoding="utf-8")
            self.assertNotIn("Créer un guide", t)
            self.assertNotIn("Discussions populaires", t)
        # atlas module still honest about missing pins
        atlas = (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8")
        self.assertIn("showFocusFallback", atlas)
        self.assertIn("Aucun pion n’est inventé", atlas)

    def test_map_token_bumped_where_referenced(self):
        leftovers = list((WIKI).rglob("*"))
        bad = [p for p in leftovers if p.suffix in {".html", ".mjs", ".js"} and "wk-map.js?v=491e07" in p.read_text(encoding="utf-8", errors="ignore")]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()

"""Etape 04b — ergonomie mobile de l'accueil, sans changer le desktop."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSS = (ROOT / "wiki/wk-dashboard.css").read_text(encoding="utf-8")
JS = (ROOT / "wiki/wk-dashboard.js").read_text(encoding="utf-8")
FR = (ROOT / "wiki/fr/index.html").read_text(encoding="utf-8")


class RefonteEtape04Mobile(unittest.TestCase):
    def test_mobile_rules_are_gated(self):
        self.assertIn("@media (max-width: 800px)", CSS)
        # Search 16px / 44px appear only inside a max-width block (spot-check by being after the 800px marker).
        mobile = CSS.split("@media (max-width: 800px)")[1]
        self.assertIn("font-size: 16px", mobile)
        self.assertIn("min-height: var(--wk-dash-tap)", mobile)
        self.assertIn("env(safe-area-inset-left)", mobile)
        self.assertIn("repeat(2, minmax(0, 1fr))", mobile)
        self.assertIn("Haut de page", JS)
        self.assertIn("max-width: 800px", JS)

    def test_short_counter_labels_present(self):
        self.assertIn('data-short="Fiches"', FR)
        self.assertIn("Fiches publiées", FR)
        self.assertIn("Catalogue de recherche", FR)
        self.assertIn("1\u00a0032", FR)

    def test_seo_and_search_mount_still_present(self):
        self.assertIn("<title>Le wiki communautaire de World of Warcraft: Forever — Wowkipedia</title>", FR)
        self.assertIn('rel="canonical" href="https://wowkipedia.com/fr/"', FR)
        self.assertIn('id="wk-home-search"', FR)
        self.assertIn("data-wk-search-mount", FR)
        self.assertIn('id="hero-title"', FR)

    def test_no_desktop_override_outside_mobile_query_for_tap(self):
        """Rules that would change 1648/1440 must not sit at the root of the file."""
        # Strip comments and mobile/min-width 801 blocks, then ensure --wk-dash-tap is gone.
        # Drop comments and every @media block (brace-depth, no catastrophic regex).
        stripped = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
        out, i, n = [], 0, len(stripped)
        while i < n:
            j = stripped.find("@media", i)
            if j < 0:
                out.append(stripped[i:])
                break
            out.append(stripped[i:j])
            k = stripped.find("{", j)
            if k < 0:
                break
            depth = 1
            k += 1
            while k < n and depth:
                if stripped[k] == "{":
                    depth += 1
                elif stripped[k] == "}":
                    depth -= 1
                k += 1
            i = k
        stripped = "".join(out)
        self.assertNotIn("--wk-dash-tap", stripped)
        self.assertNotIn("display: contents", stripped)
        self.assertNotIn("wk-dash-top", stripped)

    def test_csp_and_design_file_untouched_by_this_pass(self):
        design = (ROOT / "wiki/wk-design.css").read_text(encoding="utf-8")
        self.assertNotIn("étape 04b", design)
        self.assertNotIn("ergonomie téléphone", design)


if __name__ == "__main__":
    unittest.main()

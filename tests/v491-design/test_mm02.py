# V49.1 MM02 — bandeau nain / tauren, titre central unique.
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
SUB_FR = "L'encyclopédie de World of Warcraft : Forever"
SUB_EN = "The encyclopedia of World of Warcraft: Forever"


class HeaderMM02Test(unittest.TestCase):
    def test_header_art_exports_exist(self):
        for name in (
            "header-dwarf-80.webp",
            "header-tauren-80.webp",
            "header-dwarf-480.webp",
            "header-tauren-480.webp",
            "header-dwarf-800.webp",
            "header-tauren-800.webp",
            "header-dwarf-480.avif",
            "header-tauren-480.avif",
            "header-dwarf-800.avif",
            "header-tauren-800.avif",
        ):
            path = WIKI / "assets" / name
            self.assertTrue(path.is_file(), name)
            self.assertLess(path.stat().st_size, 120_000, name)

    def test_pages_have_central_title_and_no_medallion(self):
        pages = list(WIKI.rglob("index.html"))
        self.assertGreaterEqual(len(pages), 6301)  # étape 22 : 6316 pages (lot 5 compris)
        for file in pages:
            text = file.read_text(encoding="utf-8")
            if "data-wk-header" not in text:
                continue
            head = text.split("</header>", 1)[0]
            self.assertIn('class="wk-wordmark">Wowkipedia</span>', head)
            self.assertIn('class="wk-subtitle">', head)
            self.assertIn('class="wk-heroes"', head)
            self.assertIn("header-dwarf-480.avif", head)
            self.assertIn("header-tauren-480.avif", head)
            self.assertIn('media="(min-width:700px)"', head)
            self.assertNotIn("wk-emblem", head)
            self.assertNotIn("Bienvenue", head)
            self.assertNotIn("v2-tagline", head)
            rel = file.relative_to(WIKI).as_posix()
            expected = SUB_EN if rel.startswith("en/") else SUB_FR
            self.assertIn(expected, head)

    def test_forum_template_untouched(self):
        fh = (ROOT / "community/templates/_v2_header.html").read_text(encoding="utf-8")
        self.assertIn('<span class="wk-wordmark">Wowkipedia</span>', fh)
        self.assertNotIn("wk-heroes", fh)
        self.assertNotIn("wk-subtitle", fh)
        self.assertNotIn("Bienvenue", fh)

    def test_css_hides_art_on_narrow_screens(self):
        css = (WIKI / "wk-design.css").read_text(encoding="utf-8")
        self.assertIn(".wk-heroes", css)
        self.assertIn("@media(min-width:700px)", css)
        self.assertIn("display:none", css)
        self.assertIn("overflow-x:clip", css)
        self.assertIn("29/11/2026", css)


if __name__ == "__main__":
    unittest.main()

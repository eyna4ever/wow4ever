# V49.1 MM01 — design tokens and wiki stylesheet hook.
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
CSS = (WIKI / "wk-design.css").read_text(encoding="utf-8")
FORBIDDEN_CSS = re.compile(r"(?i)@import|https?:|url\(\s*['\"]?//|expression\(")


class DesignSystemMM01Test(unittest.TestCase):
    def test_tokens_and_components(self):
        for token in (
            "--wk-bg:#0D1117",
            "--wk-panel:#161B22",
            "--wk-border:#6E7681",
            "--wk-gold:#D4AF67",
            "--wk-blue:#8CB8FF",
            "--wk-title:#F5F1E8",
            "--wk-text:#E2E8F0",
            "--wk-muted:#A8B3C5",
            "--wk-link:#8CB8FF",
            "--wk-display",
        ):
            self.assertIn(token, CSS)
        for cls in (".wk-ds-panel", ".wk-ds-btn", ".wk-ds-chip", ".wk-ds-ico", ".wk-ds-input"):
            self.assertIn(cls, CSS)
        self.assertIn("html[data-theme=wow] body.v2", CSS)
        self.assertIn("overflow-x:clip", CSS)

    def test_no_external_or_mockup_background(self):
        self.assertIsNone(FORBIDDEN_CSS.search(CSS))
        for banned in (
            "Wowkipedia_Durotar_Reference",
            "accueil-valide",
            "prototype-desktop",
            "Communauté active",
            "il y a 3 j",
            "panorama.svg",
        ):
            self.assertNotIn(banned, CSS)

    def test_scoped_to_wiki_not_forum(self):
        self.assertNotIn(".community", CSS)
        self.assertIn("body.v2", CSS)

    def test_whitelist_and_pages(self):
        app = (ROOT / "community/app.py").read_text(encoding="utf-8")
        self.assertIn("'wk-design.css'", app)
        pages = list(WIKI.rglob("index.html"))
        self.assertEqual(len(pages), 485)
        hook = re.compile(r"^(?:\./|(?:\.\./)+)wk-design\.css\?v=491mm9b$")
        for file in pages:
            text = file.read_text(encoding="utf-8")
            links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', text)
            self.assertTrue(any(hook.match(href) for href in links), file)
            i = next(n for n, href in enumerate(links) if "theme-wow.css" in href)
            self.assertRegex(links[i + 1], r"wk-design\.css\?v=491mm9b$")


if __name__ == "__main__":
    unittest.main()

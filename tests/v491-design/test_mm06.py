"""V49.1 MM06 — validation et performance du pilote Durotar + bandeau partagé."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
FR = WIKI / "fr/zones/durotar/index.html"
EN = WIKI / "en/zones/durotar/index.html"
ELWYNN = WIKI / "fr/zones/foret-d-elwynn/index.html"
CSS = WIKI / "wk-design.css"


class MM06Validation(unittest.TestCase):
    def test_viewport_fit_and_token(self):
        hook = re.compile(r"^(?:\./|(?:\.\./)+)wk-site\.css\?v=491e38$")
        pages = list(WIKI.rglob("index.html"))
        self.assertGreaterEqual(len(pages), 6301)  # étape 22 : 6316 pages (lot 5 compris)
        for file in pages:
            text = file.read_text(encoding="utf-8")
            links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', text)
            if 'http-equiv="refresh"' in text:
                continue  # redirections forum vers /community/ : pas de feuille ni de viewport-fit (page jamais affichée)
            self.assertIn('content="width=device-width,initial-scale=1,viewport-fit=cover"', text)
            self.assertTrue(any(hook.match(href) for href in links), file)
            if file.relative_to(WIKI).as_posix() != "design-system/index.html":  # vitrine du design system : pas d'en-tête
                self.assertRegex(text, r'wk-header\.js\?v=491e38')

    def test_css_ios_and_a11y_hooks(self):
        css = CSS.read_text(encoding="utf-8")
        self.assertIn("env(safe-area-inset-top", css)
        self.assertIn("env(safe-area-inset-bottom", css)
        self.assertIn("viewport-fit", (ROOT / "pipeline/lib/v2/render.mjs").read_text(encoding="utf-8"))
        self.assertIn("100dvh", css)
        self.assertIn("-webkit-backdrop-filter", css)
        self.assertIn("-webkit-mask-image", css)
        self.assertIn("mask-image", css)
        self.assertIn("-webkit-tap-highlight-color", css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn(":focus-visible", css)
        self.assertRegex(css, r"body\.v39 input[^}]*font-size:16px")
        self.assertIn("width:44px", css)
        self.assertIn("min-height:44px", css)

    def test_durotar_images(self):
        for path in (FR, EN):
            html = path.read_text(encoding="utf-8")
            self.assertIn("durotar-panorama-640.webp", html)
            self.assertIn("durotar-panorama-640.avif", html)
            self.assertIn('fetchpriority="high"', html)
            self.assertIn('loading="lazy"', html)  # non-hero images
            imgs = re.findall(r"<img\b[^>]*>", html)
            self.assertGreater(len(imgs), 2)
            for im in imgs:
                self.assertIn("width=", im, im)
                self.assertIn("height=", im, im)
                self.assertTrue(
                    'alt="' in im or "alt='" in im,
                    im,
                )

    def test_durotar_drawers_aria(self):
        html = FR.read_text(encoding="utf-8")
        self.assertIn('aria-controls="v39-side"', html)
        self.assertIn('aria-controls="wk-rail"', html)
        self.assertIn('aria-controls="wk-nav"', html)
        self.assertIn('aria-expanded="false"', html)
        self.assertIn("wk-pilot-panels", html)

    def test_news_unchanged_layout(self):
        html = (WIKI / "fr/actualites/calendrier-forever/index.html").read_text(encoding="utf-8")
        self.assertNotIn("wk-pilot-panels", html)
        self.assertNotIn("durotar-panorama", html)
        self.assertIn("viewport-fit=cover", html)
        self.assertIn("491e07", html)


if __name__ == "__main__":
    unittest.main()

"""Étape 22 — une seule feuille de site (wk-site.css) par page, DA des maquettes."""
from __future__ import annotations

import re
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
LINK = re.compile(r'<link rel="stylesheet" href="([^"]+)"')
REGISTRY = {"fr/wiki/index.html", "en/wiki/index.html"}


def stylesheet_for(rel):
    atlas = {"fr/guides/atlas-mondial/index.html", "en/guides/world-atlas/index.html"}
    version = "atlas-zone-v1" if rel in atlas else "fiche01-resultats-v1" if rel in REGISTRY else "491e37"
    return f"wk-site.css?v={version}"


CHROME = "/home/box/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"


class SingleSheetStatic(unittest.TestCase):
    def test_every_page_links_only_wk_site(self):
        bad = []
        for p in WIKI.rglob("*.html"):
            links = LINK.findall(p.read_text(encoding="utf-8"))
            if p.parts[-2] == "forum" and not links:
                continue  # redirections vers /community/
            route = p.relative_to(WIKI).as_posix()
            if len(links) != 1 or not links[0].endswith(stylesheet_for(route)):
                bad.append((route, links))
        self.assertEqual(bad[:5], [])

    def test_forum_template(self):
        base = (ROOT / "community/templates/base.html").read_text(encoding="utf-8")
        self.assertEqual(LINK.findall(base), ["/wk-site.css?v=491e37"])
        self.assertIn("wk-header.js?v=491e37", base)
        app = (ROOT / "community/app.py").read_text(encoding="utf-8")
        self.assertIn("'wk-site.css'", app)

    def test_js_css_loaders_step_aside(self):
        guard = 'link[href*="wk-site.css"]'
        for name in ["wk-header.js", "wk-nav-v13.js", "wk-zone-bestiaire.js", "wk-map.js", "wk-elite-shell.js",
                     "wk-crafting.mjs", "wk-talents.mjs", "wk-leveling.mjs"]:
            self.assertIn(guard, (WIKI / name).read_text(encoding="utf-8"), name)

    def test_491e36_fixes_kept(self):
        css = (WIKI / "wk-site.css").read_text(encoding="utf-8")
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("--wk-art-min", css)
        self.assertIn("settleResidualScroll", header)
        self.assertIn("position:sticky", css.replace(" ", ""))

    def test_no_inline_style_or_script_on_home(self):
        for rel in ["fr/index.html", "en/index.html", "index.html"]:
            t = (WIKI / rel).read_text(encoding="utf-8")
            self.assertNotRegex(t, r"\sstyle=\"")
            self.assertNotRegex(t, r"<script>(?!\s*location\.replace)")
            self.assertIn("e22-da:debut", t)

    def test_da_assets_provenance(self):
        d = WIKI / "assets/da-maquettes"
        self.assertTrue((d / "PROVENANCE.md").exists())
        for n in ["panorama-alliance", "panorama-horde", "logo-w", "ico-atlas"]:
            self.assertTrue((d / f"{n}.webp").exists() and (d / f"{n}.png").exists(), n)

    def test_home_stats_are_real_counts(self):
        t = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        n = sum(1 for x in (WIKI / "fr/objets").iterdir() if (x / "index.html").exists())
        self.assertIn(f"{n:,}".replace(",", "\u202f"), t)


def _free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close(); return port


@unittest.skipUnless(Path(CHROME).exists(), "Chrome Playwright absent")
class SingleSheetBrowser(unittest.TestCase):
    def test_one_stylesheet_loaded_per_page(self):
        sys.path.insert(0, "/workspace/venv-v10/lib/python3.13/site-packages")
        from playwright.sync_api import sync_playwright
        port = _free_port()
        srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "-d", str(WIKI)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            time.sleep(0.8)
            pages = ["/fr/", "/en/", "/fr/wiki/", "/en/wiki/", "/fr/objets/", "/fr/objets/arcanite-reaper-12784/", "/fr/creatures/edwin-vancleef-639/",
                     "/fr/zones/durotar/", "/fr/guides/atlas-mondial/", "/fr/guides/simulateur-de-talents/", "/fr/actualites/calendrier-forever/"]
            with sync_playwright() as p:
                b = p.chromium.launch(executable_path=CHROME)
                for vw in (360, 1440):
                    pg = b.new_page(viewport={"width": vw, "height": 800})
                    for path in pages:
                        pg.goto(f"http://127.0.0.1:{port}{path}", wait_until="networkidle")
                        pg.wait_for_timeout(300)
                        sheets = pg.evaluate("[...document.styleSheets].map(s => s.href || 'inline')")
                        self.assertEqual(len(sheets), 1, (vw, path, sheets))
                        self.assertIn(stylesheet_for(path.lstrip("/") + "index.html"), sheets[0])
                        sw = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                        self.assertLessEqual(sw, 0, (vw, path))
                    pg.close()
                b.close()
        finally:
            srv.terminate()


if __name__ == "__main__":
    unittest.main()

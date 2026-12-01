"""Étape 18 — contraste AA global + article Ion Hazzikostas (jeton 491e32)."""
from __future__ import annotations

import json
import socket
import subprocess
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
CSS = (WIKI / "wk-design.css").read_text(encoding="utf-8")

CONTRAST_PAGES = [
    "/fr/",
    "/en/",
    "/design-system/",
    "/fr/actualites/",
    "/en/news/",
    "/fr/actualites/ion-hazzikostas-producteur-executif-de-wow/",
    "/en/news/ion-hazzikostas-wow-executive-producer/",
    "/fr/actualites/correctifs-forever-5-et-6-novembre/",
    "/en/news/global-launch-on-november-4-what-to-know/",
    "/fr/guides/atlas-mondial/",
    "/en/guides/world-atlas/",
    "/fr/guides/simulateur-de-talents/",
    "/fr/guides/generateur-de-leveling/",
    "/fr/metiers/recettes-herboristerie/",
    "/fr/objets/montures/",
    "/fr/objets/cursed-felblade-14145/",
    "/fr/creatures/hogger-448/",
    "/fr/zones/durotar/",
]


def _rel_lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def f(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a: str, b: str) -> float:
    L1, L2 = _rel_lum(a), _rel_lum(b)
    return (max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)


class RefonteEtape18(unittest.TestCase):
    def test_cache_token_491e32(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        ion = (WIKI / "fr/actualites/ion-hazzikostas-producteur-executif-de-wow/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-design.css?v=491e32", home)
        self.assertIn("wk-header.js?v=491e32", home)
        self.assertIn("wk-design.css?v=491e32", ion)
        self.assertIn("wk-header.js?v=491e32", ion)
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("wk-nav-v13.js?v=491e32", header)
        self.assertIn("const VER = '491e32'", (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8"))
        self.assertIn("wk-crafting.css?v=491e32", (WIKI / "wk-crafting.mjs").read_text(encoding="utf-8"))
        self.assertIn("wk-talents.css?v=491e32", (WIKI / "wk-talents.mjs").read_text(encoding="utf-8"))
        self.assertIn("wk-leveling.css?v=491e32", (WIKI / "wk-leveling.mjs").read_text(encoding="utf-8"))
        atlas = (WIKI / "fr/guides/atlas-mondial/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-atlas.css?v=491e32", atlas)

    def test_shared_css_etape18_rules(self):
        self.assertIn("elite-refonte étape 18", CSS)
        self.assertIn("a.wk-ds-action.is-primary", CSS)
        self.assertIn(".v39-infobox .v16-tag", CSS)
        block = CSS[CSS.index("elite-refonte étape 18") :]
        self.assertIn("color:var(--wk-elite-ink", block)
        self.assertIn("background:var(--wk-elite-gold", block)
        self.assertIn("background:var(--wk-elite-raised", block)
        craft = (WIKI / "wk-crafting.css").read_text(encoding="utf-8")
        tal = (WIKI / "wk-talents.css").read_text(encoding="utf-8")
        lvl = (WIKI / "wk-leveling.css").read_text(encoding="utf-8")
        atlas = (WIKI / "wk-atlas.css").read_text(encoding="utf-8")
        nav = (WIKI / "wk-nav-v13.css").read_text(encoding="utf-8")
        for name, sheet in (("craft", craft), ("tal", tal), ("lvl", lvl)):
            self.assertIn("--ink:var(--wk-elite-text", sheet, name)
            self.assertNotIn("--ink:#2a1c0e", sheet, name)
            self.assertNotIn("background:#fbf3df", sheet, name)
        self.assertIn("color:var(--wk-elite-ink,#07131f)", tal)
        self.assertIn("background:var(--wk-elite-panel,#0b1c2a)", atlas)
        self.assertIn("wk-v13-armory-label", nav)
        self.assertIn("color: var(--wk-v13-text", nav)

    def test_token_ratios_aa(self):
        panel, raised, gold, ink, text, muted = "#0B1C2A", "#142B3C", "#E9BD42", "#07131F", "#EEEAE2", "#B8C5D0"
        self.assertGreaterEqual(contrast(text, panel), 4.5)
        self.assertGreaterEqual(contrast(muted, panel), 4.5)
        self.assertGreaterEqual(contrast(text, raised), 4.5)
        self.assertGreaterEqual(contrast(ink, gold), 4.5)
        # paires documentées comme défaillantes avant correction
        self.assertLess(contrast("#8CB8FF", gold), 2.0)
        self.assertLess(contrast("#2A1C0E", panel), 2.0)
        self.assertLess(contrast("#E2E8F0", "#F3E8CC"), 2.0)
        self.assertLess(contrast("#E2E8F0", "#E1D6B8"), 2.0)
        self.assertLess(contrast(text, "#FBF3DF"), 2.0)
        self.assertLess(contrast(ink, "#866F3C"), 4.5)

    def test_ion_article_pages_indexes_and_sitemap(self):
        fr = WIKI / "fr/actualites/ion-hazzikostas-producteur-executif-de-wow/index.html"
        en = WIKI / "en/news/ion-hazzikostas-wow-executive-producer/index.html"
        src = ROOT / "veille/articles/2026-12-01-ion-hazzikostas-producteur-executif-de-wow.md"
        self.assertTrue(fr.is_file())
        self.assertTrue(en.is_file())
        self.assertTrue(src.is_file())
        fr_html, en_html = fr.read_text(encoding="utf-8"), en.read_text(encoding="utf-8")
        self.assertIn("https://news.blizzard.com/fr-fr/article/24315284/", fr_html)
        self.assertIn("https://news.blizzard.com/en-us/article/24315284/", en_html)
        self.assertIn("lancement-mondial-le-4-novembre", fr_html)
        self.assertIn("global-launch-on-november-4", en_html)
        sm = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("ion-hazzikostas-producteur-executif-de-wow", sm)
        self.assertIn("ion-hazzikostas-wow-executive-producer", sm)
        news_fr = (WIKI / "fr/actualites/index.html").read_text(encoding="utf-8")
        news_en = (WIKI / "en/news/index.html").read_text(encoding="utf-8")
        self.assertIn("ion-hazzikostas-producteur-executif-de-wow", news_fr)
        self.assertIn("ion-hazzikostas-wow-executive-producer", news_en)
        idx = json.loads((WIKI / "search-index.json").read_text(encoding="utf-8"))
        blob = json.dumps(idx)
        self.assertIn("ion-hazzikostas", blob)

    def test_playwright_contrast_aa_sample(self):
        import sys

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from contrast_audit import AUDIT_JS, _sync_playwright

        chrome = "/home/box/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        proc = subprocess.Popen(
            ["python3", "-m", "http.server", str(port), "--bind", "127.0.0.1"],
            cwd=str(WIKI),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        failures = []
        try:
            time.sleep(0.35)
            base = f"http://127.0.0.1:{port}"
            pw = _sync_playwright()
            with pw() as p:
                browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox", "--disable-gpu"])
                for path in CONTRAST_PAGES:
                    for w, h, name in ((360, 800, "360"), (1648, 1100, "1648")):
                        ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme="dark")
                        page = ctx.new_page()
                        page.goto(base + path, wait_until="domcontentloaded", timeout=30000)
                        try:
                            page.wait_for_selector(
                                ".wk-craft, .wk-tal, .wk-lvl, .wk-atlas-xy, a.wk-ds-action.is-primary, main",
                                timeout=2500,
                            )
                        except Exception:
                            pass
                        page.wait_for_timeout(500)
                        if path in ("/fr/", "/en/", "/design-system/"):
                            loc = page.locator("a.wk-ds-action.is-primary").first
                            if loc.count():
                                try:
                                    loc.scroll_into_view_if_needed(timeout=2000)
                                    loc.hover(timeout=3000)
                                    page.wait_for_timeout(80)
                                except Exception:
                                    pass
                        fails = page.evaluate(AUDIT_JS) or []
                        for f in fails:
                            failures.append({**f, "page": path, "viewport": name})
                        ctx.close()
                browser.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
        if failures:
            print(
                "\n".join(
                    f"  {f['ratio']:.2f}:{f['needed']} {f['fg']} on {f['bg']} [{f['viewport']} {f['page']}] {f['selector'][:80]} «{(f.get('text') or '')[:40]}»"
                    for f in sorted(failures, key=lambda x: x["ratio"])[:20]
                )
            )
        self.assertEqual(failures, [], f"{len(failures)} paires sous AA")


if __name__ == "__main__":
    unittest.main()

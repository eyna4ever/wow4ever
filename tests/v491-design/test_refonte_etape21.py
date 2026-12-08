"""Étape 21 — rafraîchissement : ne plus voir le contenu sous l’en-tête (491e36)."""
from __future__ import annotations

import socket
import subprocess
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
DESIGN = (WIKI / "wk-design.css").read_text(encoding="utf-8")

CHROME = "/home/box/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

GEO_JS = """() => {
  const header = document.querySelector('[data-wk-header]');
  const bar = header ? header.querySelector('.wk-bar') : null;
  const main = document.querySelector('main, .v39-layout, .wk-dash, [data-wk-widget]');
  const first = document.querySelector('main, .v39-layout, .wk-dash, [data-wk-widget], .wk-ds-box');
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { y: Math.round(r.top), h: Math.round(r.height), bottom: Math.round(r.bottom) };
  };
  const hb = box(header) || { y: null, h: 0, bottom: 0 };
  const mb = box(main);
  const fb = box(first);
  const headerBottom = hb.bottom;
  const firstY = fb ? fb.y : null;
  const mainY = mb ? mb.y : null;
  const peek = firstY != null && firstY < headerBottom - 1;
  return {
    headerY: hb.y, headerH: hb.h, headerBottom,
    mainY, firstY, peek,
    underHeader: Boolean(peek),
    gap: (firstY != null) ? (firstY - headerBottom) : null,
    scrollY: Math.round(window.scrollY || 0),
    artMin: header ? getComputedStyle(header).getPropertyValue('--wk-art-min').trim() : '',
    bg: header ? getComputedStyle(header).backgroundColor : '',
    bgImg: header ? getComputedStyle(header).backgroundImage : '',
    barDisplay: bar ? getComputedStyle(bar).display : '',
    barH: bar ? Math.round(bar.getBoundingClientRect().height) : 0,
    elite: Boolean(header && header.classList.contains('is-elite-art')),
    enhanced: Boolean(header && header.classList.contains('is-enhanced')),
  };
}"""


def _start_server():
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
    time.sleep(0.35)
    return proc, f"http://127.0.0.1:{port}"


def _playwright():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from contrast_audit import _sync_playwright
    return _sync_playwright()


class Etape21Tokens(unittest.TestCase):
    def test_cache_token_491e36(self):
        home = (WIKI / "fr" / "index.html").read_text(encoding="utf-8")
        atlas = (WIKI / "fr" / "guides" / "atlas-mondial" / "index.html").read_text(encoding="utf-8")
        self.assertIn("wk-site.css?v=491e38", home)
        self.assertIn("wk-header.js?v=491e38", home)
        self.assertIn("wk-site.css?v=491e38", atlas)
        self.assertIn("wk-header.js?v=491e38", atlas)
        self.assertIn("wk-site.css?v=491e38", atlas)
        self.assertIn("wk-nav-v13.js?v=491e37", HEADER)
        self.assertIn("étape 21", DESIGN)
        self.assertIn("--wk-art-min:72px", DESIGN)
        self.assertIn("settleResidualScroll", HEADER)
        self.assertIn("scheduleResidualScrollSettle", HEADER)
        self.assertIn("window.scrollY < limit", HEADER)


class Etape21Refresh(unittest.TestCase):
    def test_header_reserved_without_js_and_reload_does_not_peek(self):
        proc, base = _start_server()
        p = None
        browser = None
        try:
            pw = _playwright()
            p = pw().start()
            browser = p.chromium.launch(
                executable_path=CHROME,
                args=["--no-sandbox", "--disable-gpu"],
            )
            # Sans JS : le CSS étape 21 doit déjà réserver un en-tête opaque assez haut.
            ctx = browser.new_context(
                viewport={"width": 360, "height": 800},
                is_mobile=True,
                has_touch=True,
                java_script_enabled=False,
            )
            page = ctx.new_page()
            page.goto(base + "/fr/", wait_until="domcontentloaded", timeout=30000)
            geo = page.evaluate(GEO_JS)
            ctx.close()
            # Sans JS le menu reste visible (media scripting:none) : on vérifie
            # seulement la réserve de barre (72 px) et le fond opaque.
            # Étape 22 (DA) : .wk-bar est en display:contents ; la réserve est portée par
            # l'en-tête lui-même (227 px à 360 px sans JS, menu visible). Fond : dégradé opaque.
            reserved = geo["headerH"] if geo.get("barDisplay") == "contents" else geo["barH"]
            self.assertGreaterEqual(reserved, 72, geo)
            self.assertEqual(geo["headerY"], 0, geo)
            self.assertEqual(geo["artMin"], "72px", geo)
            solid = bool(geo["bg"]) and "0, 0, 0, 0" not in geo["bg"] and geo["bg"] != "transparent"
            gradient = "gradient(" in (geo.get("bgImg") or "") and "rgba(0, 0, 0, 0)" not in (geo.get("bgImg") or "")
            self.assertTrue(solid or gradient, geo)

            # Avec JS : rafraîchir et retour arrière ne laissent pas un micro-scroll.
            ctx = browser.new_context(
                viewport={"width": 360, "height": 800},
                is_mobile=True,
                has_touch=True,
            )
            page = ctx.new_page()
            page.goto(base + "/fr/", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(80)
            geo = page.evaluate(GEO_JS)
            self.assertEqual(geo["headerY"], 0, geo)
            self.assertGreaterEqual(geo["headerH"], 72, geo)
            self.assertFalse(geo["underHeader"], geo)
            self.assertEqual(geo["scrollY"], 0, geo)

            page.reload(wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(16)
            geo = page.evaluate(GEO_JS)
            self.assertEqual(geo["headerY"], 0, geo)
            self.assertGreaterEqual(geo["headerH"], 72, geo)
            self.assertLess(geo["scrollY"], 24, geo)
            self.assertFalse(geo["underHeader"], f"reload peek {geo}")

            page.goto(base + "/fr/objets/", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(80)
            page.go_back(wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(16)
            geo = page.evaluate(GEO_JS)
            self.assertEqual(geo["headerY"], 0, geo)
            self.assertLess(geo["scrollY"], 24, geo)
            self.assertFalse(geo["underHeader"], f"back peek {geo}")
            ctx.close()

            # Un vrai scroll plus bas doit survivre au rechargement.
            ctx = browser.new_context(
                viewport={"width": 360, "height": 800},
                is_mobile=True,
                has_touch=True,
            )
            page = ctx.new_page()
            page.goto(base + "/fr/objets/", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(80)
            page.evaluate("document.documentElement.style.scrollBehavior='auto'; window.scrollTo(0, 800)")
            page.wait_for_timeout(30)
            self.assertGreaterEqual(page.evaluate("window.scrollY"), 400)
            page.reload(wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(200)
            self.assertGreaterEqual(page.evaluate("window.scrollY"), 200, "scroll restoration broken")
            ctx.close()

            # PC : en-tête en place après chargement et rechargement.
            ctx = browser.new_context(viewport={"width": 1648, "height": 928})
            page = ctx.new_page()
            page.goto(base + "/fr/", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(80)
            geo = page.evaluate(GEO_JS)
            self.assertEqual(geo["headerY"], 0, geo)
            self.assertFalse(geo["underHeader"], geo)
            page.reload(wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(16)
            geo = page.evaluate(GEO_JS)
            self.assertEqual(geo["headerY"], 0, geo)
            self.assertFalse(geo["underHeader"], f"pc reload peek {geo}")
            self.assertLess(geo["scrollY"], 24, geo)
            ctx.close()
        finally:
            if browser is not None:
                browser.close()
            if p is not None:
                p.stop()
            proc.kill()
            proc.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()

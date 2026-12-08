"""Étape 19 — recherche (overlay sur toutes les pages), noms horizontaux, langue choisie (491e34)."""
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
CATALOG = (WIKI / "wk-search-catalog.mjs").read_text(encoding="utf-8")
NAV_CSS = (WIKI / "wk-nav-v13.css").read_text(encoding="utf-8")

SEARCH_PAGES = [
    "/fr/",
    "/en/",
    "/fr/objets/",
    "/en/items/",
    "/fr/objets/cursed-felblade-14145/",
    "/fr/creatures/hogger-448/",
    "/en/creatures/hogger-448/",
    "/fr/zones/durotar/",
    "/fr/guides/",
    "/fr/guides/atlas-mondial/",
    "/fr/metiers/",
    "/fr/classes/mage/",
    "/fr/races/",
    "/fr/encyclopedie/",
    "/fr/glossaire/",
    "/fr/actualites/",
    "/fr/wiki/",
    "/en/wiki/",
    "/fr/guides/simulateur-de-talents/",
]


class RefonteEtape19(unittest.TestCase):
    def test_cache_token_491e34(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        deep = (WIKI / "fr/objets/cursed-felblade-14145/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-site.css?v=491e38", home)
        self.assertIn("wk-header.js?v=491e38", home)
        self.assertIn("wk-site.css?v=491e38", deep)
        self.assertIn("wk-header.js?v=491e38", deep)
        self.assertIn("wk-nav-v13.js?v=491e37", HEADER)
        self.assertIn("const VER = '491e37'", (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8"))
        self.assertIn("wk-search-catalog.mjs?v=491e38", HEADER)
        self.assertIn("wk-fiche.css?v=491e34", HEADER)

    def test_search_setpanel_is_null_safe(self):
        self.assertIn("if (!button || !button.isConnected) return", HEADER)
        self.assertIn("if (panel) panel.hidden = !open", HEADER)
        self.assertIn("burger?.addEventListener", HEADER)

    def test_catalog_uses_chosen_language_only(self):
        self.assertIn("function nameOf(row, lang)", CATALOG)
        self.assertIn("function zoneOf(row, lang)", CATALOG)
        # plus de score via l'autre langue (alt)
        self.assertNotIn("const alt = foldSearch", CATALOG)
        self.assertNotIn("alt === term", CATALOG)
        self.assertIn("nameOf(row, lang)", CATALOG)

    def test_horizontal_name_css(self):
        self.assertIn("étape 19 — noms horizontaux", DESIGN)
        self.assertIn("overflow-wrap:normal", DESIGN)
        self.assertIn(":not(.wk-loot) th:nth-child(2)", NAV_CSS)
        self.assertIn("min-width: min-content", NAV_CSS)
        fiche = (WIKI / "wk-fiche.css").read_text(encoding="utf-8")
        self.assertIn("width: max-content", fiche)
        self.assertIn("min-width: 100%", fiche)


    def test_elite_header_art_not_suppressed(self):
        """Le panorama et les écussons ÉLITE ne doivent plus être masqués par v13."""
        nav_js = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")
        self.assertIn(".wk-header-panorama", NAV_CSS)
        self.assertIn("display: block !important", NAV_CSS)
        # plus de masquage global panorama + écussons
        self.assertNotIn("html.wk-v13 .wk-header-panorama,\nhtml.wk-v13 .wk-crest", NAV_CSS)
        self.assertNotRegex(NAV_CSS, r"html\.wk-v13 \.wk-header-panorama\s*,\s*\nhtml\.wk-v13 \.wk-crest")
        self.assertNotIn("el.style.display = 'contents'", nav_js)
        self.assertNotIn("bar.append(tools)", nav_js)
        dash = (WIKI / "wk-dashboard.css").read_text(encoding="utf-8")
        self.assertNotIn("--wk-art-min: 56px", dash)

    def test_playwright_header_and_panorama_visible(self):
        """Échoue si l'en-tête global ou le panorama ÉLITE est invisible."""
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from contrast_audit import _sync_playwright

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
        pages = [
            "/fr/", "/en/", "/fr/objets/", "/fr/objets/cursed-felblade-14145/",
            "/fr/zones/durotar/", "/fr/guides/atlas-mondial/", "/fr/actualites/",
            "/fr/guides/simulateur-de-talents/", "/fr/glossaire/",
            "/fr/encyclopedie/", "/fr/donjons-raids/",
        ]
        viewports = [(360, 800, "360"), (768, 1024, "768"), (1648, 928, "1648"), (3840, 2160, "4k")]
        failures = []
        try:
            time.sleep(0.35)
            base = f"http://127.0.0.1:{port}"
            pw = _sync_playwright()
            with pw() as p:
                browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox", "--disable-gpu"])
                for path in pages:
                    vps = viewports if path in ("/fr/", "/fr/objets/", "/fr/guides/atlas-mondial/") else [(360, 800, "360"), (1648, 928, "1648")]
                    for w, h, name in vps:
                        ctx = browser.new_context(viewport={"width": w, "height": h})
                        page = ctx.new_page()
                        page.goto(base + path, wait_until="domcontentloaded", timeout=30000)
                        page.wait_for_timeout(900)
                        meas = page.evaluate(
                            """() => {
                              const box = (el) => {
                                if (!el) return null;
                                const r = el.getBoundingClientRect();
                                const s = getComputedStyle(el);
                                return {display:s.display, vis:s.visibility, op:s.opacity,
                                        w:r.width, h:r.height, inView: r.width>2 && r.height>2
                                        && r.bottom>0 && r.top<innerHeight};
                              };
                              const h = document.querySelector('[data-wk-header]');
                              const pano = h && h.querySelector('.wk-header-panorama');
                              const brand = h && h.querySelector('.wk-brand, .v24-brand');
                              const crest = h && h.querySelector('.wk-crest');
                              // Étape 22 (DA, t564u) : panorama et blasons passent dans le bandeau titre
                              // (.wk-da-band, fonds bandeau-gauche/droite) ; le logo DA est dans la barre.
                              const band = document.querySelector('.wk-da-band');
                              const bandBg = band ? getComputedStyle(band).backgroundImage : '';
                              const daLogo = h && h.querySelector('.wk-da-logo');
                              return {has:!!h, elite:!!(h&&h.classList.contains('is-elite-art')),
                                      header:box(h), pano:box(pano), brand:box(brand), crest:box(crest),
                                      band:box(band), bandBg, daLogo:box(daLogo)};
                            }"""
                        )
                        hdr, pano, brand, crest = meas.get("header"), meas.get("pano"), meas.get("brand"), meas.get("crest")
                        if not meas.get("has") or not hdr or not hdr["inView"] or hdr["h"] < 50:
                            failures.append(f"{name} {path}: en-tête invisible ou trop bas ({hdr})")
                        band = meas.get("band")
                        band_bg = meas.get("bandBg") or ""
                        da_band = bool(band) and "bandeau-gauche" in band_bg and "bandeau-droite" in band_bg
                        if da_band:
                            if band["display"] == "none" or not band["inView"] or band["h"] < 70:
                                failures.append(f"{name} {path}: bandeau DA (panorama) invisible ({band})")
                        elif not pano or pano["display"] == "none" or not pano["inView"] or pano["h"] < 70:
                            failures.append(f"{name} {path}: panorama invisible ({pano})")
                        if not brand or not brand["inView"]:
                            failures.append(f"{name} {path}: wordmark/brand invisible")
                        da_logo = meas.get("daLogo")
                        if da_band:
                            if not da_logo or not da_logo["inView"]:
                                failures.append(f"{name} {path}: logo DA invisible ({da_logo})")
                        elif not crest or not crest["inView"]:
                            failures.append(f"{name} {path}: écusson invisible ({crest})")
                        ctx.close()
                browser.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
        self.assertEqual(failures, [], "\n".join(failures))

    def test_playwright_search_and_horizontal_headers(self):
        import sys

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from contrast_audit import _sync_playwright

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
                for path in SEARCH_PAGES:
                    w, h, name = (1648, 928, "1648") if path not in ("/fr/creatures/hogger-448/", "/fr/objets/") else (360, 800, "360")
                    # test both viewports only on two pages to keep the run short
                    viewports = [(360, 800, "360"), (1648, 928, "1648")] if path in ("/fr/objets/", "/fr/creatures/hogger-448/", "/en/items/") else [(1648, 928, "1648")]
                    for w, h, name in viewports:
                        ctx = browser.new_context(viewport={"width": w, "height": h})
                        page = ctx.new_page()
                        errors = []
                        page.on("pageerror", lambda e: errors.append(str(e)))
                        page.goto(base + path, wait_until="domcontentloaded", timeout=30000)
                        page.wait_for_timeout(800)
                        inline = page.locator(".wk-search-inline #wk-search-input").count() > 0
                        if not inline:
                            opener = page.locator("[data-wk-search-open]").first
                            if opener.count() == 0:
                                failures.append(f"{name} {path}: pas de bouton recherche")
                                ctx.close()
                                continue
                            opener.click(timeout=5000)
                            page.wait_for_timeout(250)
                        inp = page.locator("#wk-search-input")
                        if inp.count() == 0 or not inp.first.is_visible():
                            failures.append(f"{name} {path}: champ recherche invisible ({errors})")
                            ctx.close()
                            continue
                        q = "Hogger" if "/en/" in path or path.startswith("/en/") else "Hogger"
                        inp.first.fill(q)
                        page.wait_for_timeout(800)
                        n = page.locator("a.wk-result").count()
                        if n < 1:
                            failures.append(f"{name} {path}: 0 résultat pour {q} ({errors})")
                        if errors:
                            failures.append(f"{name} {path}: pageerror {errors}")
                        if path.endswith("/hogger-448/") and name == "360":
                            page.keyboard.press("Escape")
                            page.wait_for_timeout(200)
                            page.evaluate("document.querySelector('.wk-loot,#butin')?.scrollIntoView({block:'start'})")
                            page.wait_for_timeout(200)
                            metrics = page.evaluate(
                                """() => [...document.querySelectorAll('.wk-loot th')].map(th => {
                                  const r = th.getBoundingClientRect();
                                  return {t: (th.innerText||'').trim(), w: r.width, h: r.height, sw: th.scrollWidth};
                                })"""
                            )
                            for m in metrics:
                                if m["h"] > 50 and m["w"] < (m.get("sw") or 40) * 0.7:
                                    failures.append(f"en-tête vertical {m}")
                                if m["t"] and len(m["t"]) >= 3 and m["w"] + 1 < m["sw"] and m["h"] > 48:
                                    failures.append(f"en-tête encore compressé {m}")
                        ctx.close()
                browser.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
        self.assertEqual(failures, [], "\n".join(failures))


if __name__ == "__main__":
    unittest.main()

"""Étape 20 — navigation (affichage au changement de page) et carte après clic recherche (491e35)."""
from __future__ import annotations

import io
import socket
import subprocess
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
ATLAS_JS = (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8")
ATLAS_CSS = (WIKI / "wk-atlas.css").read_text(encoding="utf-8")
NAV_CSS = (WIKI / "wk-nav-v13.css").read_text(encoding="utf-8")
NAV_JS = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")

CHROME = "/home/box/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

SEARCH_STARTS = [
    "/fr/",
    "/fr/objets/",
    "/fr/zones/durotar/",
    "/fr/classes/mage/",
    "/en/",
    "/en/items/",
    "/fr/guides/atlas-mondial/",
]

NAV_PATHS = [
    "/fr/",
    "/fr/objets/",
    "/fr/creatures/hogger-448/",
    "/fr/zones/durotar/",
    "/fr/guides/atlas-mondial/",
    "/fr/actualites/",
    "/fr/classes/mage/",
    "/fr/encyclopedie/",
    "/fr/glossaire/",
    "/fr/donjons-raids/",
    "/fr/metiers/",
    "/fr/races/",
    "/en/",
    "/en/guides/world-atlas/",
]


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


MAP_STATE_JS = r"""() => {
  const header = document.querySelector('[data-wk-header]');
  const overlay = document.getElementById('wk-search');
  const frame = document.querySelector('.wk-atlas .wk-map-frame, #wk-atlas-root .wk-map-frame');
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return {
      w: Math.round(r.width), h: Math.round(r.height),
      y: Math.round(r.top), x: Math.round(r.left),
      display: s.display, vis: s.visibility, hidden: !!el.hidden,
      inView: r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && r.right > 0
    };
  };
  const tiles = frame ? [...frame.querySelectorAll('img')] : [];
  const loaded = tiles.filter(i => i.complete && i.naturalWidth > 0);
  const visibleTile = loaded.some(i => {
    const r = i.getBoundingClientRect();
    const f = frame.getBoundingClientRect();
    const iw = Math.max(0, Math.min(r.right, f.right) - Math.max(r.left, f.left));
    const ih = Math.max(0, Math.min(r.bottom, f.bottom) - Math.max(r.top, f.top));
    return iw > 20 && ih > 20;
  });
  const fr = frame ? frame.getBoundingClientRect() : null;
  return {
    url: location.href,
    searchOpen: document.documentElement.classList.contains('wk-search-open'),
    overlayHidden: !overlay || overlay.hidden || getComputedStyle(overlay).display === 'none',
    header: box(header),
    headerCount: document.querySelectorAll('[data-wk-header]').length,
    atlasRoot: !!document.getElementById('wk-atlas-root'),
    frame: box(frame),
    aspect: fr && fr.height ? fr.width / fr.height : 0,
    tileCount: tiles.length,
    tileLoaded: loaded.length,
    visibleTile,
    scrollY: Math.round(window.scrollY || document.documentElement.scrollTop || 0),
  };
}"""


def _frame_is_mostly_blank(png_bytes, threshold=0.88):
    """True if the map screenshot is almost entirely very dark (empty / off-tile)."""
    from PIL import Image
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    w, h = im.size
    if w < 40 or h < 40:
        return True, 1.0, (w, h)
    # sample a grid, skip chrome buttons at the corners a little
    dark = 0
    total = 0
    step_x = max(1, w // 40)
    step_y = max(1, h // 40)
    px = im.load()
    for y in range(4, h - 4, step_y):
        for x in range(4, w - 4, step_x):
            r, g, b = px[x, y]
            total += 1
            # parchment or terrain is clearly brighter than the elite panel (~#0b1c2a)
            if r < 28 and g < 32 and b < 42:
                dark += 1
    ratio = dark / total if total else 1.0
    return ratio >= threshold, ratio, (w, h)


class RefonteEtape20(unittest.TestCase):
    def test_cache_token_491e35(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        atlas = (WIKI / "fr/guides/atlas-mondial/index.html").read_text(encoding="utf-8")
        en_atlas = (WIKI / "en/guides/world-atlas/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-header.js?v=491e37", home)
        self.assertIn("wk-header.js?v=491e37", atlas)
        self.assertIn("wk-site.css?v=491e37", atlas)
        self.assertIn("wk-site.css?v=491e37", en_atlas)
        self.assertIn("wk-atlas.mjs?v=491e37", HEADER)
        self.assertIn("wk-nav-v13.js?v=491e37", HEADER)
        self.assertIn("const VER = '491e37'", NAV_JS)

    def test_atlas_aspect_and_eager_tiles(self):
        self.assertIn("Étape 20 (491e35)", ATLAS_CSS)
        self.assertIn("aspect-ratio:1002/668", ATLAS_CSS)
        self.assertIn("min-height:0", ATLAS_CSS)
        self.assertIn("scroll-margin-top", ATLAS_CSS)
        self.assertIn("loading: 'eager'", ATLAS_JS)
        self.assertNotIn("loading: 'lazy'", ATLAS_JS)
        self.assertIn("ResizeObserver", ATLAS_JS)
        self.assertIn("pageshow", ATLAS_JS)
        self.assertIn("block: 'nearest'", ATLAS_JS)
        self.assertIn("function refitMap", ATLAS_JS)

    def test_sticky_overflow_clip_and_pageshow(self):
        self.assertIn("overflow-x: clip", NAV_CSS)
        self.assertNotRegex(
            NAV_CSS,
            r"html\.wk-v13(?:\.wk-v13-mobile)?,\s*\n\s*html\.wk-v13(?:\.wk-v13-mobile)? body \{ overflow-x: hidden",
        )
        self.assertIn("pageshow", HEADER)
        self.assertIn("ev.persisted", HEADER)
        self.assertIn("closeSearch()", HEADER)
        self.assertIn("pageshow", NAV_JS)
        self.assertIn("fitZoneMap()", NAV_JS)

    def test_playwright_search_click_map_and_nav(self):
        """Échoue si la carte est vide / de taille nulle, si l'overlay reste ouvert, ou si l'en-tête disparaît."""
        proc, base = _start_server()
        failures = []
        try:
            pw = _playwright()
            with pw() as p:
                browser = p.chromium.launch(
                    executable_path=CHROME,
                    args=["--no-sandbox", "--disable-gpu"],
                )
                viewports = [(360, 800, "360"), (768, 1024, "768"), (1648, 928, "1648")]
                # --- search → click → atlas map ---
                starts = SEARCH_STARTS
                for path in starts:
                    vps = viewports if path in ("/fr/", "/fr/objets/", "/en/", "/fr/guides/atlas-mondial/") else [(360, 800, "360"), (1648, 928, "1648")]
                    for w, h, name in vps:
                        ctx = browser.new_context(viewport={"width": w, "height": h})
                        page = ctx.new_page()
                        errors = []
                        page.on("pageerror", lambda e: errors.append(str(e)))
                        page.goto(base + path, wait_until="domcontentloaded", timeout=30000)
                        page.wait_for_timeout(700)
                        inline = page.locator(".wk-search-inline #wk-search-input").count() > 0
                        if not inline:
                            opener = page.locator("[data-wk-search-open]").first
                            if opener.count() == 0:
                                failures.append(f"{name} {path}: pas de bouton recherche")
                                ctx.close()
                                continue
                            opener.click(timeout=6000)
                            page.wait_for_timeout(200)
                        inp = page.locator("#wk-search-input")
                        if inp.count() == 0:
                            failures.append(f"{name} {path}: champ recherche absent")
                            ctx.close()
                            continue
                        inp.first.fill("Hogger")
                        page.wait_for_timeout(900)
                        # prefer an atlas result
                        href = page.evaluate(
                            """() => {
                              const links = [...document.querySelectorAll('#wk-search a.wk-result, a.wk-result')];
                              const atlas = links.find(a => /atlas-mondial|world-atlas/.test(a.getAttribute('href')||''));
                              return (atlas || links[0] || {}).href || '';
                            }"""
                        )
                        if not href:
                            failures.append(f"{name} {path}: aucun résultat Hogger")
                            ctx.close()
                            continue
                        page.locator("a.wk-result").first.click(timeout=6000)
                        page.wait_for_timeout(1800)
                        st = page.evaluate(MAP_STATE_JS)
                        tag = f"{name} {path} → {st.get('url','')}"
                        if st.get("searchOpen") or not st.get("overlayHidden"):
                            failures.append(f"{tag}: overlay recherche encore ouvert")
                        hdr = st.get("header") or {}
                        if st.get("headerCount", 0) != 1:
                            failures.append(f"{tag}: en-tête dupliqué ou absent ({st.get('headerCount')})")
                        if not hdr or not hdr.get("inView") or hdr.get("h", 0) < 50 or hdr.get("y", -999) < -8:
                            failures.append(f"{tag}: en-tête hors vue {hdr}")
                        if "/atlas-mondial" in st.get("url", "") or "/world-atlas" in st.get("url", ""):
                            fr = st.get("frame") or {}
                            if not fr or fr.get("w", 0) < 80 or fr.get("h", 0) < 80:
                                failures.append(f"{tag}: carte taille nulle ou trop petite {fr}")
                            expected = 1002 / 668
                            if fr and fr.get("h"):
                                ratio = fr["w"] / fr["h"]
                                if abs(ratio - expected) > 0.18 and abs(ratio - 1.0) > 0.18:
                                    failures.append(f"{tag}: ratio cadre {ratio:.3f} (attendu ~{expected:.3f} ou 1)")
                            if st.get("tileLoaded", 0) < 1:
                                failures.append(f"{tag}: aucune tuile chargée ({st.get('tileCount')} img)")
                            if not st.get("visibleTile"):
                                failures.append(f"{tag}: tuiles hors du cadre visible")
                            loc = page.locator(".wk-atlas .wk-map-frame, #wk-atlas-root .wk-map-frame").first
                            if loc.count():
                                try:
                                    png = loc.screenshot()
                                    blank, dark_ratio, size = _frame_is_mostly_blank(png)
                                    if blank:
                                        failures.append(f"{tag}: carte vide/noire (dark={dark_ratio:.2f}, {size})")
                                except Exception as exc:
                                    failures.append(f"{tag}: screenshot cadre impossible ({exc})")
                        if errors:
                            failures.append(f"{tag}: pageerror {errors}")
                        ctx.close()

                # --- sequential navigation by real clicks + back ---
                for w, h, name in ((360, 800, "360"), (1648, 928, "1648")):
                    ctx = browser.new_context(viewport={"width": w, "height": h})
                    page = ctx.new_page()
                    page.goto(base + "/fr/", wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_timeout(600)
                    for dest in NAV_PATHS[1:]:
                        # click a visible in-page / nav link to dest when possible, else goto
                        clicked = page.evaluate(
                            """(dest) => {
                              const links = [...document.querySelectorAll('a[href]')];
                              const hit = links.find(a => {
                                const href = a.getAttribute('href') || '';
                                let path = href;
                                try { path = new URL(href, location.href).pathname; } catch (e) {}
                                if (path !== dest) return false;
                                const r = a.getBoundingClientRect();
                                const s = getComputedStyle(a);
                                return r.width > 2 && r.height > 2 && s.visibility !== 'hidden'
                                  && s.display !== 'none' && r.bottom > 0 && r.top < innerHeight;
                              });
                              if (!hit) return false;
                              hit.click();
                              return true;
                            }""",
                            dest,
                        )
                        if not clicked:
                            page.goto(base + dest, wait_until="domcontentloaded", timeout=30000)
                        else:
                            page.wait_for_load_state("domcontentloaded", timeout=30000)
                        page.wait_for_timeout(500)
                        st = page.evaluate(MAP_STATE_JS)
                        tag = f"nav {name} {dest}"
                        if st.get("searchOpen") or not st.get("overlayHidden"):
                            failures.append(f"{tag}: overlay resté ouvert")
                        hdr = st.get("header") or {}
                        if st.get("headerCount", 0) != 1:
                            failures.append(f"{tag}: en-tête count={st.get('headerCount')}")
                        if not hdr or not hdr.get("inView") or hdr.get("h", 0) < 50:
                            failures.append(f"{tag}: en-tête invisible {hdr}")
                    # back twice
                    page.go_back()
                    page.wait_for_timeout(400)
                    page.go_back()
                    page.wait_for_timeout(500)
                    st = page.evaluate(MAP_STATE_JS)
                    if st.get("searchOpen") or not st.get("overlayHidden"):
                        failures.append(f"back {name}: overlay resté ouvert")
                    hdr = st.get("header") or {}
                    if not hdr or not hdr.get("inView"):
                        failures.append(f"back {name}: en-tête invisible {hdr}")
                    ctx.close()

                # --- category menu click (visible items only) ---
                ctx = browser.new_context(viewport={"width": 1648, "height": 928})
                page = ctx.new_page()
                page.goto(base + "/fr/", wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(700)
                try:
                    # Catégorie = bouton .wk-top ; le lien « Objets » est dans le panneau.
                    # Étape 22 (DA) : les onglets sont Accueil, Encyclopédie, Atlas, Outils, Guides,
                    # Forum ; « Objets » est dans le panneau Encyclopédie (wk-panel-da-ency).
                    cat = page.locator("button.wk-top").filter(has_text="Objets")
                    if cat.count() == 0:
                        cat = page.locator('button.wk-top[aria-controls="wk-panel-da-ency"]')
                    cat.first.click(timeout=6000)
                    page.wait_for_timeout(250)
                    page.locator("#wk-panel-da-ency a[href*='/objets/'], #wk-panel-objets a[href*='/objets/'], .wk-panel a[href*='/objets/']").first.click(timeout=6000)
                    page.wait_for_load_state("domcontentloaded", timeout=30000)
                    page.wait_for_timeout(500)
                    st = page.evaluate(MAP_STATE_JS)
                    if "/objets" not in st.get("url", ""):
                        failures.append(f"menu Objets: URL inattendue {st.get('url')}")
                    if st.get("searchOpen") or not st.get("overlayHidden"):
                        failures.append("menu Objets: overlay resté ouvert")
                    hdr = st.get("header") or {}
                    if not hdr or not hdr.get("inView"):
                        failures.append(f"menu Objets: en-tête invisible {hdr}")
                except Exception as exc:
                    failures.append(f"menu Objets: clic impossible ({exc})")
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

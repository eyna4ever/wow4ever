"""Étape 17 — contraste AA des fiches / cartes objets (jeton 491e31)."""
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
    "/fr/objets/",
    "/fr/objets/montures/",
    "/en/items/mounts/",
    "/fr/objets/mascottes/",
    "/fr/objets/jouets/",
    "/fr/objets/cursed-felblade-14145/",
    "/en/items/cursed-felblade-14145/",
    "/fr/objets/baelog-s-shortbow-9400/",
    "/fr/metiers/materiaux-herbes/",
    "/fr/quetes/recompenses-heritage/",
    "/fr/zones/durotar/",
    "/fr/creatures/hogger-448/",
    "/fr/guides/guide-debutant-equipement-sacs-et-metiers/",
    "/fr/metiers/",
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


class RefonteEtape17(unittest.TestCase):
    def test_cache_token_491e31(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        item = (WIKI / "fr/objets/montures/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-design.css?v=491e31", home)
        self.assertIn("wk-header.js?v=491e31", home)
        self.assertIn("wk-design.css?v=491e31", item)
        self.assertIn("wk-header.js?v=491e31", item)

    def test_elite_quality_tokens_and_v41_rules(self):
        compact = CSS.replace(" ", "")
        self.assertIn("--wk-elite-q-0:#9d9d9d", compact)
        self.assertIn("--wk-elite-q-2:var(--wk-elite-green", compact)
        self.assertIn("elite-refonte étape 17", CSS)
        self.assertIn("body.v39 .v41-card", CSS)
        start = CSS.index("elite-refonte étape 17")
        # ignorer le commentaire d'en-tête (il cite l'ancienne couleur)
        block = CSS[start:]
        rules = block.split("*/", 1)[-1]
        self.assertNotIn("#f6ecd2", rules.lower())
        self.assertIn("var(--wk-elite-panel", rules)
        self.assertIn("h3.v41-name", block)
        self.assertIn(".v41-facts dd", block)
        self.assertIn("a.v2-btn.is-gold-outline", block)

    def test_quality_and_body_text_aa_on_elite_panel(self):
        panel = "#0B1C2A"
        self.assertGreaterEqual(contrast("#EEEAE2", panel), 4.5)
        self.assertGreaterEqual(contrast("#B8C5D0", panel), 4.5)
        for q in ("#9D9D9D", "#F5F5F5", "#65D27C", "#69B9EF", "#C09AF4", "#FF9A2F", "#E6CC80", "#00CCFF"):
            self.assertGreaterEqual(contrast(q, panel), 4.5, q)
        self.assertGreaterEqual(contrast("#07131F", "#D4AF67"), 4.5)
        self.assertGreaterEqual(contrast("#DBE7FB", "#163C7A"), 4.5)
        self.assertGreaterEqual(contrast("#FDE4DF", "#7A1A12"), 4.5)
        # régression documentée : l'ancienne paire échoue largement
        self.assertLess(contrast("#E2E8F0", "#F6ECD2"), 2.0)

    def test_playwright_contrast_aa_on_object_sheets_and_sample(self):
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
                        page.wait_for_timeout(500)
                        loc = page.locator(".v41-card, .v42-chip, a.v2-btn.is-gold-outline")
                        if loc.count():
                            try:
                                loc.first.scroll_into_view_if_needed(timeout=2000)
                                page.wait_for_timeout(150)
                            except Exception:
                                pass
                        fails = page.evaluate(AUDIT_JS)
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
            print("\n".join(
                f"  {f['ratio']:.2f}:{f['needed']} {f['fg']} on {f['bg']} [{f['viewport']} {f['page']}] {f['selector'][:80]} «{f['text'][:40]}»"
                for f in sorted(failures, key=lambda x: x["ratio"])[:20]
            ))
        self.assertEqual(failures, [], f"{len(failures)} paires sous AA")


if __name__ == "__main__":
    unittest.main()

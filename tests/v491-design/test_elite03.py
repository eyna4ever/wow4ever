"""Étape 03 — en-tête ÉLITE : assets fournis, pas de planche, pas de collision .wk-panel,
injection opt-in hors forum."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "wiki/assets/header"
CSS = (ROOT / "wiki/wk-design.css").read_text()
JS = (ROOT / "wiki/wk-header.js").read_text()


def test_provided_assets_present_planche_excluded():
    for name in (
        "panorama-alliance-horde.webp",
        "panorama-alliance-horde.png",
        "logo-w.png",
        "logo-w.webp",
        "ecusson-alliance.png",
        "ecusson-alliance.webp",
        "ecusson-horde.png",
        "ecusson-horde.webp",
    ):
        assert (ASSETS / name).is_file(), name
    assert not (ASSETS / "planche-reference.jpg").exists()
    assert not (ROOT / "wiki/assets/planche-reference.jpg").exists()


def test_js_injects_art_and_skips_forum():
    assert "enhanceEliteHeader" in JS
    assert "community" in JS
    assert "is-elite-art" in JS
    assert "491e08" in JS
    assert "panorama-alliance-horde.webp" in JS
    assert "ecusson-alliance" in JS
    assert "logo-w" in JS


def test_css_scoped_and_no_wk_panel_rule():
    start = CSS.find("elite-refonte étape 03")
    assert start > 0
    stripped = re.sub(r"/\*.*?\*/", "", "/*" + CSS[start:], flags=re.S)
    assert ".wk-panel" not in stripped
    assert ":not(.community)" in CSS[start:]
    assert ".is-elite-art" in CSS
    assert ".wk-header-panorama" in CSS
    # pas de reset global ajouté
    assert re.search(r"\*\s*\{[^}]*margin\s*:\s*0", CSS[start:]) is None


def test_historic_tokens_still_intact():
    block = re.search(r":root\s*\{([^{}]+)\}", CSS).group(1)
    assert re.search(r"--wk-bg\s*:\s*#0D1117", block)
    assert re.search(r"--wk-gold\s*:\s*#D4AF67", block)

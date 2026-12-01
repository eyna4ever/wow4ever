"""Étape 02 — design system ÉLITE : jetons historiques intacts, pas de collision
.wk-panel, contrastes AA des nouveaux jetons, page de test opt-in."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSS = (ROOT / "wiki/wk-design.css").read_text()
PAGE = ROOT / "wiki/design-system/index.html"
DENSITY = ROOT / "wiki/wk-density.js"

# Jetons historiques (première déclaration) — ne pas casser.
HISTORIC = {
    "--wk-bg": "#0D1117",
    "--wk-panel": "#161B22",
    "--wk-border": "#6E7681",
    "--wk-gold": "#D4AF67",
    "--wk-text": "#E2E8F0",
    "--wk-muted": "#A8B3C5",
    "--wk-blue": "#8CB8FF",
    "--wk-gap": "16px",
    "--wk-radius": "8px",
}


def _first_root_block(text: str) -> str:
    m = re.search(r":root\s*\{([^{}]+)\}", text)
    assert m, "premier bloc :root introuvable"
    return m.group(1)


def _rel_lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def f(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a: str, b: str) -> float:
    L1, L2 = _rel_lum(a), _rel_lum(b)
    return (max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)


def test_historic_tokens_unchanged():
    block = _first_root_block(CSS)
    for name, value in HISTORIC.items():
        m = re.search(re.escape(name) + r"\s*:\s*([^;}]+)", block)
        assert m, f"{name} absent du premier :root"
        got = m.group(1).strip()
        assert got.lower() == value.lower(), f"{name} cassé : {got} != {value}"


def test_elite_tokens_are_new_names():
    assert "--wk-elite-bg:#07131f" in CSS.replace(" ", "")
    assert "--wk-elite-gold:#e9bd42" in CSS.replace(" ", "")
    assert "--wk-elite-border:#b99742" in CSS.replace(" ", "")
    # le jeton kit en conflit n'est pas écrasé
    assert re.search(r"--wk-bg\s*:\s*#07131f", CSS, re.I) is None
    assert re.search(r"--wk-gold\s*:\s*#e9bd42", CSS, re.I) is None


def test_wk_panel_not_redefined_in_elite_block():
    start = CSS.find("V49.1 elite-refonte étape 02")
    assert start > 0
    # le marqueur est *dans* le commentaire d'en-tête : on referme le /* tronqué
    stripped = re.sub(r"/\*.*?\*/", "", "/*" + CSS[start:], flags=re.S)
    assert ".wk-panel" not in stripped, "sélecteur .wk-panel présent dans le CSS ajouté à l'étape 02"


def test_new_component_names_exist():
    for cls in (
        ".wk-ds-shell",
        ".wk-ds-box",
        ".wk-ds-dashboard",
        ".wk-ds-tile",
        ".wk-ds-news",
        ".wk-ds-table",
        ".wk-ds-action",
        ".wk-ds-density",
        ".wk-ds-quick",
    ):
        assert cls in CSS, cls
    assert ".wk-ds-shell :focus-visible" in CSS
    assert "prefers-reduced-motion" in elite_section()
    for mode in ("ultra", "compact", "confort", "tv"):
        assert f"data-wk-density={mode}" in CSS.replace('"', "")


def elite_section() -> str:
    return CSS.split("elite-refonte étape 02", 1)[1]


def test_contrast_aa_elite_tokens():
    bg, panel, raised = "#07131f", "#0b1c2a", "#142b3c"
    pairs = [
        ("#eeeae2", bg, 4.5),
        ("#eeeae2", panel, 4.5),
        ("#b8c5d0", bg, 4.5),
        ("#b8c5d0", panel, 4.5),
        ("#b8c5d0", raised, 4.5),
        ("#e9bd42", bg, 4.5),
        ("#e9bd42", panel, 4.5),
        ("#e9bd42", raised, 4.5),
        ("#69b9ef", bg, 4.5),
        ("#69b9ef", panel, 4.5),
        ("#b99742", bg, 3.0),  # bordure UI
        ("#b99742", panel, 3.0),
        ("#6a869c", bg, 3.0),  # séparateur corrigé
        ("#6a869c", panel, 3.0),
        ("#6a869c", raised, 3.0),
        ("#65d27c", bg, 4.5),
        ("#c09af4", bg, 4.5),
        ("#f17c78", bg, 4.5),
        ("#efa953", bg, 4.5),
        ("#07131f", "#e9bd42", 4.5),  # encre sur bouton or
    ]
    failed = []
    for fg, background, need in pairs:
        c = contrast(fg, background)
        if c < need:
            failed.append(f"{fg} on {background}: {c:.2f} < {need}")
    assert not failed, "contraste AA insuffisant:\n" + "\n".join(failed)
    # le trait kit d'origine échoue : on ne l'utilise pas
    assert contrast("#344b5c", panel) < 3


def test_test_page_and_density_script_exist():
    assert PAGE.is_file()
    html = PAGE.read_text()
    assert 'name="robots" content="noindex,nofollow"' in html
    assert "wk-ds-shell" in html
    assert "wk-density.js" in html
    assert "Fiches publiées" in html
    assert "Catalogue" in html
    assert "142856" not in html  # pas les chiffres fictifs de maquette
    assert DENSITY.is_file()
    js = DENSITY.read_text()
    assert "wk-density" in js
    assert "localStorage" in js
    assert ".wk-ds-shell" in js

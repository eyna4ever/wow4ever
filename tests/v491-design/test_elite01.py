"""t475u / MM elite-01: no public filler, token 491e03, atlas pins unpublished unless validated."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e03"

FILLER = re.compile(
    r"""
    dans\s+les\s+fichiers\s+du\s+jeu
    |fichiers\s+du\s+jeu
    |in\s+the\s+game\s+files
    |\bgame\s+files\b
    |à\s+vérifier
    |to\s+be\s+checked
    |à\s+compléter
    |to\s+be\s+completed
    |information\s+inconnue
    |information\s+indisponible
    |information\s+unavailable
    |compatibilité\s+probable
    |probable\s+compatibility
    |non\s+renseigné(?:e|s|es)?
    |non\s+indiqué(?:e|s|es)?
    |non\s+documenté(?:e|s|es)?
    |not\s+documented
    |not\s+specified
    |not\s+given
    |not\s+stated
    |not\s+recorded
    |\bN/A\b
    |à\s+confirmer
    |to\s+be\s+confirmed
    |\bunconfirmed\b
    """,
    re.I | re.X,
)
EXTS = {".html", ".json", ".js", ".mjs", ".css", ".md", ".txt"}


class Elite01PublicData(unittest.TestCase):
    def test_token_on_home(self):
        html = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn(f"wk-design.css?v={TOKEN}", html)
        self.assertIn(f"wk-header.js?v={TOKEN}", html)

    def test_no_public_filler(self):
        hits = []
        for p in WIKI.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in EXTS:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            m = FILLER.search(text)
            if m:
                rel = p.relative_to(ROOT).as_posix()
                hits.append(f"{rel}: {m.group(0)}")
                if len(hits) >= 12:
                    break
        self.assertEqual(hits, [], msg="\n".join(hits))

    def test_atlas_public_pins_are_validated_or_absent(self):
        zones = WIKI / "assets/atlas/zones"
        if not zones.is_dir():
            return
        estimated = 0
        for p in zones.glob("*.json"):
            data = json.loads(p.read_text(encoding="utf-8"))
            for m in data.get("markers") or []:
                for loc in m.get("locations") or []:
                    if loc.get("status") == "estimated":
                        estimated += 1
        self.assertEqual(estimated, 0)

    def test_search_index_still_published_only(self):
        data = json.loads((WIKI / "search-index.json").read_text(encoding="utf-8"))
        entries = data["entries"]
        self.assertGreaterEqual(len(entries), 200)
        for e in entries:
            self.assertEqual(e.get("status"), "published")
            self.assertTrue(e.get("publicationValidated"))
            title = e.get("title") or {}
            self.assertTrue((title.get("fr") or "").strip())
            self.assertTrue((title.get("en") or "").strip())

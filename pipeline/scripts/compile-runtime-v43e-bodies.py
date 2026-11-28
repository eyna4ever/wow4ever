#!/usr/bin/env python3
"""Add article bodies to the 24 published v43e stubs that still lack one.

Reads entries-runtime-v43e.json and the local v43e wiki package.
Reuses compile-runtime-v43e.py (no import.mjs, no wiki regen, no deploy).
Leaves the two drafts without a live article page untouched.
"""
from __future__ import annotations

import json
import sys
from copy import deepcopy
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = DATA / "entries-runtime-v43e.json"
OUT = DATA / "entries-runtime-v43e.json"
LOTS = DATA / "lots" / "v43e"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
ACTOR = "Koa"
NOW = "2026-11-28T21:28:00.000Z"
NOTE = (
    "Réintégration pipeline (t434u) : corps d’article extrait de la fiche courte déjà en ligne (paquet v43e). "
    "Pas une nouvelle publication ni un déploiement."
)

c43e = SourceFileLoader("c43e", str(Path(__file__).with_name("compile-runtime-v43e.py"))).load_module()
c43e.NOW = NOW


def slug_from_url(rel: str) -> str:
    return rel.strip("/").rsplit("/", 1)[-1]


def paths_from_index(wiki: Path) -> dict:
    index = json.loads((wiki / "search-index.json").read_text(encoding="utf-8"))
    return {e["id"]: e["url"] for e in index["entries"]}


def apply_short_article(entry: dict, merged: dict, slug: dict) -> dict:
    entry = deepcopy(entry)
    article = {
        "format": 1,
        "illustration": entry.get("category") or "news",
        "slug": slug,
        "lead": merged["lead"],
    }
    if merged.get("keyPoints"):
        article["keyPoints"] = merged["keyPoints"]
    if merged.get("sections"):
        article["sections"] = merged["sections"]
    if merged.get("dates"):
        article["dates"] = merged["dates"]
    if merged.get("confirmed"):
        article["confirmed"] = merged["confirmed"]
    if merged.get("pending"):
        article["pending"] = merged["pending"]
    entry["article"] = article
    entry["sources"] = merged["sources"]
    entry["version"] = int(entry.get("version") or 0) + 1
    c43e.append_history(entry, NOTE)
    # Keep title, description, status, updatedAt and gameVersion: they already
    # match the live short fiche; this is a pipeline fill, not a content rewrite.
    return entry


def main(wiki: Path = DEFAULT_WIKI) -> int:
    records = json.loads(SEED.read_text(encoding="utf-8"))
    by_id = {e["id"]: i for i, e in enumerate(records)}
    urls = paths_from_index(wiki)
    lot = []
    report = {"revised": [], "skipped": [], "errors": []}

    stubs = [e for e in records if not e.get("article")]
    for stub in stubs:
        eid = stub["id"]
        if stub.get("status") != "published":
            report["skipped"].append({
                "id": eid,
                "status": stub.get("status"),
                "reason": "brouillon sans page article dédiée dans le paquet v43e (non inventé)",
            })
            continue
        if eid not in urls:
            report["skipped"].append({"id": eid, "reason": "absent de search-index.json"})
            continue
        fr_rel = urls[eid]["fr"].strip("/")
        en_rel = urls[eid]["en"].strip("/")
        fr_path = wiki / fr_rel / "index.html"
        en_path = wiki / en_rel / "index.html"
        if not fr_path.is_file() or not en_path.is_file():
            report["errors"].append(f"{eid}: page HTML manquante")
            continue
        fr = c43e.parse_page(fr_path, "fr")
        en = c43e.parse_page(en_path, "en")
        merged = c43e.merge_bilingual(fr, en, stub.get("sources") or [])
        slug = {"fr": slug_from_url(fr_rel), "en": slug_from_url(en_rel)}
        entry = apply_short_article(stub, merged, slug)
        records[by_id[eid]] = entry
        lot.append(entry)
        report["revised"].append(eid)

    leftover = [e["id"] for e in records if not e.get("article")]
    report["still_without_article"] = leftover
    report["entries"] = len(records)
    report["output"] = "pipeline/data/entries-runtime-v43e.json"

    LOTS.mkdir(parents=True, exist_ok=True)
    (LOTS / "v43e-bodies.entries.json").write_text(
        json.dumps(lot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    wiki = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_WIKI
    sys.exit(main(wiki))

#!/usr/bin/env python3
"""Compare the 26 previously body-less entries against the local v43e package."""
from __future__ import annotations

import argparse
import json
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "data" / "entries-runtime-v43e.json"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
REPORT = ROOT / "data" / "lots" / "v43e" / "compare-v43e-bodies.json"

# The 26 ids that lacked an article body before t434u.
STUB_IDS = [
    "forever-raid-barrow-deeps",
    "forever-raid-hyjal-summit",
    "forever-item-ladimore-heirloom-ring",
    "forever-item-worgenbane-talisman",
    "forever-pvp-darkspear-islands",
    "forever-progression-legacy",
    "forever-quests-new-adventures",
    "forever-questline-lord-valthalak",
    "forever-guide-choose-ruleset",
    "forever-guide-track-pvp",
    "forever-news-launch",
    "forever-news-beta",
    "forever-glossary-realmless",
    "forever-glossary-legacy-points",
    "forever-news-return-guide",
    "forever-news-starter-guide",
    "forever-news-podcast-tech",
    "forever-news-portal-room",
    "forever-raid-onyxias-lair",
    "forever-questline-dalaran-attunement",
    "forever-questline-onyxia-attunement",
    "forever-pvp-gear-rank-rewards",
    "forever-pvp-seasons",
    "forever-guide-experience-preset",
    "forever-guide-install-account",
    "forever-news-racials-final-pass",
]

cmp = SourceFileLoader(
    "cmp43e", str(Path(__file__).with_name("compare-runtime-v43e-to-v43e-pages.py"))
).load_module()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wiki", type=Path, default=DEFAULT_WIKI)
    parser.add_argument("--runtime", type=Path, default=RUNTIME)
    parser.add_argument("--out", type=Path, default=REPORT)
    args = parser.parse_args()

    records = json.loads(args.runtime.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in records}
    index = json.loads((args.wiki / "search-index.json").read_text(encoding="utf-8"))
    urls = {e["id"]: e["url"] for e in index["entries"]}

    report = {
        "runtime": str(args.runtime),
        "wiki": str(args.wiki),
        "runtime_entries": len(records),
        "pages": {},
        "gaps": [],
        "skipped_expected": {},
        "filled": [],
        "still_without_article": [],
    }

    for eid in STUB_IDS:
        entry = by_id.get(eid)
        if entry is None:
            report["gaps"].append(f"missing from runtime: {eid}")
            continue
        if not entry.get("article"):
            report["still_without_article"].append(eid)
            reason = []
            if entry.get("status") != "published":
                reason.append(f"status={entry.get('status')}")
            if eid not in urls:
                reason.append("pas dans search-index v43e")
            report["skipped_expected"][eid] = "; ".join(reason) or "sans corps article"
            # Honest gap only if we expected a published live article and didn't fill it.
            if entry.get("status") == "published" and eid in urls:
                report["gaps"].append(f"{eid}: published live page not extracted")
            continue

        report["filled"].append(eid)
        if eid not in urls:
            report["gaps"].append(f"{eid}: article in runtime but no v43e index URL")
            continue
        page_report = {"id": eid, "status": entry.get("status")}
        for lang in ("fr", "en"):
            rel = urls[eid][lang].strip("/")
            path = args.wiki / rel / "index.html"
            if not path.is_file():
                page_report[lang] = {"error": f"page not found: {path}"}
                report["gaps"].append(f"{eid} {lang}: page not found")
                continue
            html_page = path.read_text(encoding="utf-8")
            compared = cmp.compare_page(entry, lang, html_page)
            page_report[lang] = compared
            if not compared["title_match"]:
                report["gaps"].append(f"{eid} {lang}: title mismatch")
            if not compared["lead_match"]:
                report["gaps"].append(f"{eid} {lang}: lead mismatch")
            for phrase in compared["missing_in_html"]:
                report["gaps"].append(f"{eid} {lang}: phrase absente de la page v43e: {phrase[:160]}")
        report["pages"][eid] = page_report

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out),
        "entries": report["runtime_entries"],
        "filled": len(report["filled"]),
        "still_without_article": report["still_without_article"],
        "skipped_expected": report["skipped_expected"],
        "gaps": len(report["gaps"]),
    }, ensure_ascii=False, indent=2))
    for gap in report["gaps"]:
        print(gap)
    return 0 if not report["gaps"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check reintegrated v40 relations against the runtime and the local v43e package."""
from __future__ import annotations

import argparse
import json
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "data" / "entries-runtime-v43e.json"
LOT = ROOT / "data" / "lots" / "completion" / "v40-cross-links.json"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
REPORT = ROOT / "data" / "lots" / "v43e" / "compare-v43e-cross-links.json"

comp = SourceFileLoader(
    "xl43e", str(Path(__file__).with_name("compile-runtime-v43e-cross-links.py"))
).load_module()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wiki", type=Path, default=DEFAULT_WIKI)
    parser.add_argument("--runtime", type=Path, default=RUNTIME)
    parser.add_argument("--out", type=Path, default=REPORT)
    args = parser.parse_args()

    records = json.loads(args.runtime.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in records}
    lot = json.loads(LOT.read_text(encoding="utf-8"))
    urls, path_to_id = comp.index_paths(args.wiki)
    pairs = comp.collect_pairs(lot, path_to_id)

    report = {
        "runtime": str(args.runtime),
        "wiki": str(args.wiki),
        "runtime_entries": len(records),
        "pairs": len(pairs),
        "in_relations_and_live": [],
        "gaps": [],
        "details": [],
    }
    for pair in pairs:
        src, to_id = pair["src"], pair["to_id"]
        row = {"src": src, "to_id": to_id, "origins": pair["origins"]}
        if src not in by_id:
            report["gaps"].append(f"{src} -> {to_id}: source absente du runtime")
            continue
        if to_id not in by_id:
            report["gaps"].append(f"{src} -> {to_id}: cible absente du runtime")
            continue
        in_rel = to_id in (by_id[src].get("relations") or [])
        live = comp.pair_matches_live(pair, args.wiki, urls)
        row["in_relations"] = in_rel
        row["live_ok"] = live["ok"]
        row["live_issues"] = live["issues"]
        report["details"].append(row)
        if not in_rel:
            report["gaps"].append(f"{src} -> {to_id}: relation absente du runtime")
        if not live["ok"]:
            for issue in live["issues"]:
                report["gaps"].append(f"{src} -> {to_id}: {issue}")
        if in_rel and live["ok"]:
            report["in_relations_and_live"].append(f"{src} -> {to_id}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out),
        "pairs": report["pairs"],
        "ok": len(report["in_relations_and_live"]),
        "gaps": len(report["gaps"]),
    }, ensure_ascii=False, indent=2))
    for gap in report["gaps"]:
        print(gap)
    return 0 if not report["gaps"] else 1


if __name__ == "__main__":
    sys.exit(main())

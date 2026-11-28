#!/usr/bin/env python3
"""Compile pipeline/data/entries-runtime-v42.json from the v41 snapshot + v42 lots.

Does not run import.mjs, does not regenerate or deploy the wiki, invents no facts.
"""
from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = DATA / "entries-runtime-v41.json"
OUT = DATA / "entries-runtime-v42.json"
LOTS = DATA / "lots" / "v42"
NOTE = (
    "Réintégration pipeline (t432u) : lot v42 déjà publié en ligne (t408u). "
    "Pas une nouvelle publication ni un déploiement."
)
ACTOR = "Koa"
NOW = "2026-11-28T21:00:00.000Z"


def pubfix(value):
    if isinstance(value, dict):
        return {k: pubfix(v) for k, v in value.items()}
    if isinstance(value, list):
        return [pubfix(v) for v in value]
    if isinstance(value, str) and ("(v42, test)" in value or "(v41, test)" in value):
        value = value.replace("(v42, test)", "(v42)")
        value = value.replace(
            "(v41, test)",
            "(v41, publiée avec la v42)" if "17 novembre" in value else "(v41, published with v42)",
        )
        value = value.replace(" Pas une mise en ligne.", "").replace(" Not a publication.", "")
    return value


def append_history(entry: dict, note: str) -> None:
    history = entry.setdefault("history", [])
    if not isinstance(history, list):
        raise SystemExit(f"{entry.get('id')}: history is not a list")
    history.append({"at": NOW, "actor": ACTOR, "note": note, "version": entry.get("version")})


def load_array(path: Path) -> list:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not all(isinstance(e, dict) and "id" in e for e in raw):
        raise SystemExit(f"{path} must be an array of documentary entries")
    return raw


def main() -> int:
    records = json.loads(SEED.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise SystemExit("v41 runtime must be a list of entries")
    by_id = {e["id"]: i for i, e in enumerate(records)}
    report = {"inserted": [], "revised": [], "source": "pipeline/data/entries-runtime-v41.json"}

    for incoming in load_array(LOTS / "v42-new.entries.json"):
        entry = pubfix(deepcopy(incoming))
        if entry["id"] in by_id:
            raise SystemExit(f"{entry['id']} already in the v41 runtime")
        entry["status"] = "published"
        append_history(
            entry,
            NOTE + " Statut porté à published pour refléter le site en ligne, pas une nouvelle mise en ligne.",
        )
        records.append(entry)
        by_id[entry["id"]] = len(records) - 1
        report["inserted"].append(entry["id"])

    for incoming in load_array(LOTS / "v42-rev.entries.json"):
        entry = pubfix(deepcopy(incoming))
        eid = entry["id"]
        if eid not in by_id:
            raise SystemExit(f"revision {eid} not in the v41 runtime")
        previous = records[by_id[eid]]
        entry["version"] = max(int(entry.get("version") or 0), int(previous.get("version") or 0))
        entry["updatedAt"] = NOW
        append_history(entry, NOTE)
        records[by_id[eid]] = entry
        report["revised"].append(eid)

    ids = [e["id"] for e in records]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate IDs in compiled runtime")

    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report.update({"output": "pipeline/data/entries-runtime-v42.json", "entries": len(records)})
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

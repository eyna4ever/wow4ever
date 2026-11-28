#!/usr/bin/env python3
"""Compile pipeline/data/entries-runtime-v41.json from the v39 snapshot + v41 collection lots.

v40 had no encyclopedic entries (CSS typography only). Does not import v42–v43e.
Does not run import.mjs (which would force draft) and does not regenerate or deploy the wiki.
Publication wording already applied on the live site with v42 (t408u) is recorded via the
same pubfix as outils/v42/gen_entries42.py. No new facts are invented.
"""
from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = DATA / "entries-runtime-v39.json"
OUT = DATA / "entries-runtime-v41.json"
LOTS = DATA / "lots" / "collections"

NEW_LOT = LOTS / "new-forever-items-collections.json"
REV_LOTS = [
    LOTS / "rev-forever-items-mounts.json",
    LOTS / "rev-forever-items-pets.json",
    LOTS / "rev-forever-items-toys.json",
    LOTS / "rev-forever-legacy-rewards.json",
]

NOTE = (
    "Réintégration pipeline (t431u) : lot v41 déjà publié en ligne avec la v42 (t408u). "
    "Pas une nouvelle publication ni un déploiement."
)
ACTOR = "Koa"
NOW = "2026-11-28T20:50:00.000Z"


def load_entry(path: Path) -> dict:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        if len(raw) != 1 or not isinstance(raw[0], dict) or "id" not in raw[0]:
            raise SystemExit(f"{path} must contain exactly one entry object")
        return raw[0]
    if isinstance(raw, dict) and "id" in raw:
        return raw
    raise SystemExit(f"{path} is not a documentary entry")


def pubfix(value):
    """Same wording fix as outils/v42/gen_entries42.py (v41 test → published with v42)."""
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


def main() -> int:
    records = json.loads(SEED.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise SystemExit("v39 runtime must be a list of entries")
    by_id = {e["id"]: i for i, e in enumerate(records)}
    report = {"inserted": [], "revised": [], "source": str(SEED.relative_to(ROOT.parent))}

    new_entry = pubfix(deepcopy(load_entry(NEW_LOT)))
    if new_entry["id"] in by_id:
        raise SystemExit(f"{new_entry['id']} already in the v39 runtime")
    # Live since t408u (v42 package included v41). Snapshot records that fact; it is not a new publish.
    new_entry["status"] = "published"
    append_history(
        new_entry,
        NOTE + " Statut porté à published pour refléter le site en ligne, pas une nouvelle mise en ligne.",
    )
    records.append(new_entry)
    by_id[new_entry["id"]] = len(records) - 1
    report["inserted"].append(new_entry["id"])

    for path in REV_LOTS:
        incoming = pubfix(deepcopy(load_entry(path)))
        eid = incoming["id"]
        if eid not in by_id:
            raise SystemExit(f"revision {eid} not in the v39 runtime")
        previous = records[by_id[eid]]
        incoming["version"] = max(int(incoming.get("version") or 0), int(previous.get("version") or 0))
        incoming["updatedAt"] = NOW
        append_history(incoming, NOTE)
        records[by_id[eid]] = incoming
        report["revised"].append(eid)

    ids = [e["id"] for e in records]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate IDs in compiled runtime")

    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report.update({"output": str(OUT.relative_to(ROOT.parent)), "entries": len(records)})
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""DATA-20-APERCU — ETL déterministe et rejouable (aperçu privé, local).

Lit la base DATA20 en lecture seule (URI ?mode=ro) et les fichiers de zone
wiki/data/zones/*-bestiaire.json.

Règles :
1. Taux : une ligne `lootOfficial` sans `chance` reçoit l'estimation DATA20
   (`loot_probability`, kind=estimate) du même couple (PNJ, objet), seulement si
   le PNJ et l'objet ont un nom FR ou EN. La ligne est marquée `"estimate": true`
   pour que l'affichage ajoute la mention « Estimation » / « Estimate ».
   Un taux déjà présent n'est jamais modifié.
2. Quête 7741 : le nom FR (espace seul) est remplacé par le vrai nom FR de la base
   s'il existe, sinon par « Non documenté ».
3. Forever uniquement : seules les entités `forever:` de la base sont lues.
4. Coordonnées : non touchées.

Usage :
  python3 outils/data20/etl_apercu.py --db /workspace/uploads/WOWKIPEDIA_DATA20_CORE.sqlite [--check] [--stats SORTIE.json]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sqlite3
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ZONES = os.path.join(ROOT, "wiki", "data", "zones")
QUEST_ID = 7741
NON_DOC = {"fr": "Non documenté", "en": "Undocumented"}


def num(eid: str) -> int:
    return int(str(eid).rsplit(":", 1)[1])


def named(name) -> bool:
    if not isinstance(name, dict):
        return False
    return any(isinstance(name.get(l), str) and name.get(l).strip() for l in ("fr", "en"))


def open_ro(path: str) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{os.path.abspath(path)}?mode=ro", uri=True)


def load_estimates(con: sqlite3.Connection) -> tuple[dict, int]:
    est: dict[tuple[int, int], set] = {}
    ambiguous = 0
    for s, i, v, unit in con.execute(
        "select r.source_entity_id, r.item_id, p.raw_value, p.unit "
        "from loot_probability p join loot_relation r on r.id = p.relation_id "
        "where p.kind = 'estimate' and r.source_entity_id like 'forever:%' and r.item_id like 'forever:%'"
    ):
        val = v if unit == "percent" else round(v * 100, 4)
        est.setdefault((num(s), num(i)), set()).add(val)
    out = {}
    for k, vals in est.items():
        if len(vals) == 1:
            out[k] = next(iter(vals))
        else:
            ambiguous += 1
    return out, ambiguous


def db_quest_fr_name(con: sqlite3.Connection, qid: int) -> str | None:
    rows = con.execute(
        "select value from translation where entity_id = ? and locale = 'fr' and field = 'name'",
        (f"forever:quest:{qid}",),
    ).fetchall()
    for (v,) in rows:
        if isinstance(v, str) and v.strip():
            return v.strip()
    return None


def fmt(v: float):
    return int(v) if float(v).is_integer() else v


def process_zone(data: dict, est: dict, quest_fr: str | None, stats: dict) -> bool:
    changed = False
    for n in data.get("npcs", []):
        for r in n.get("lootOfficial") or []:
            stats["officialRows"] += 1
            if r.get("chance") is not None:
                continue
            stats["officialMissing"] += 1
            key = (n["id"], r["itemId"])
            if key not in est:
                stats["missingNoEstimate"] += 1
                continue
            it = (data.get("items") or {}).get(str(r["itemId"])) or {}
            if not named(n.get("name")) or not named(it.get("name")):
                stats["skippedUnnamed"] += 1
                continue
            r["chance"] = fmt(est[key])
            r["estimate"] = True
            stats["ratesAdded"] += 1
            stats["addedByZone"][data["zone"]] = stats["addedByZone"].get(data["zone"], 0) + 1
            changed = True
    for q in data.get("quests", []):
        if q.get("id") != QUEST_ID:
            continue
        nm = q.setdefault("name", {})
        cur = nm.get("fr")
        if isinstance(cur, str) and cur.strip():
            continue
        new = quest_fr if quest_fr else NON_DOC["fr"]
        if cur != new:
            nm["fr"] = new
            stats["quest7741"]["files"].append(data["zone"])
            stats["quest7741"]["from"] = cur
            stats["quest7741"]["to"] = new
            stats["quest7741"]["dbName"] = quest_fr
            changed = True
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--check", action="store_true", help="ne rien écrire, seulement calculer")
    ap.add_argument("--stats", help="fichier JSON de statistiques")
    a = ap.parse_args()

    con = open_ro(a.db)
    est, ambiguous = load_estimates(con)
    quest_fr = db_quest_fr_name(con, QUEST_ID)
    con.close()

    stats = {
        "db": os.path.basename(a.db),
        "dbSha256": hashlib.sha256(open(a.db, "rb").read()).hexdigest(),
        "estimatePairs": len(est),
        "ambiguousEstimatePairs": ambiguous,
        "officialRows": 0,
        "officialMissing": 0,
        "missingNoEstimate": 0,
        "skippedUnnamed": 0,
        "ratesAdded": 0,
        "addedByZone": {},
        "quest7741": {"files": [], "from": None, "to": None, "dbName": quest_fr},
        "filesChanged": [],
    }
    for f in sorted(glob.glob(os.path.join(ZONES, "*-bestiaire.json"))):
        raw = open(f, encoding="utf-8", newline="").read()
        data = json.loads(raw)
        if process_zone(data, est, quest_fr, stats):
            out = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            if out != raw:
                stats["filesChanged"].append(os.path.relpath(f, ROOT))
                if not a.check:
                    with open(f, "w", encoding="utf-8", newline="") as fh:
                        fh.write(out)
    stats["quest7741"]["files"] = sorted(set(stats["quest7741"]["files"]))
    txt = json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if a.stats and not a.check:
        with open(a.stats, "w", encoding="utf-8") as fh:
            fh.write(txt)
    sys.stdout.write(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

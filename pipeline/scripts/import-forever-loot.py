#!/usr/bin/env python3
"""Batch loot import for Wowkipedia (t476u–t478u, pass 2).

Sources (cached under /workspace/loot-caches, not dist/build/.cache):
  - cmangos/classic-db Full_DB (GPL-3.0): loot templates + rates (labelled Classic)
  - QuestieDB data/Forever (team GPLv3 terms): npcDrops/objectDrops (no rate) and Forever NPC/object IDs
  - AtlasLootClassic DungeonsAndRaids data.lua (GPL-2.0): boss/instance item lists (no rates)
  - forever-db / Polestar item caches (GPL-3.0): Forever client item filter + FR/EN names

Deterministic, rerunnable, no duplicates. Unknown rate stays empty. Never invents names or rates.
"""
from __future__ import annotations

import json, re, sys, html
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "lib"))
from loot_rates import aggregate_rates

CACHE = Path("/workspace/loot-caches")
SQL = CACHE / "cmangos/ClassicDB_1_12_1_z2815.sql"
QDB = CACHE / "questiedb"
AL_DATA = CACHE / "atlasloot/data.lua"
WIKI = ROOT / "wiki"
INTERNAL = ROOT / "pipeline/data/internal/loot"
STAGING_OUT = ROOT / "pipeline/data/staging/loot"
TODAY = date.today().isoformat()
TOKEN = "491e01"

RANK_LABEL = {
    0: ("normal", "créature", "creature"),
    1: ("elite", "élite", "elite"),
    2: ("rare-elite", "élite rare", "rare elite"),
    3: ("boss", "boss", "boss"),
    4: ("rare", "rare", "rare"),
}

# gameobject types whose data1 is a loot template
GO_LOOT_TYPES = {3, 25}  # chest (incl. herb/ore nodes), fishing hole


def slugify(value: str, suffix: str = "") -> str:
    s = str(value or "").lower()
    trans = str.maketrans("àáâäèéêëìíîïòóôöùúûüçñ", "aaaaeeeeiiiioooouuuucn")
    s = s.translate(trans)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if suffix:
        s = f"{s}-{suffix}" if s else str(suffix)
    return (s or "entry")[:80]


def parse_sql_values(blob: str):
    """Yield tuples from one or more INSERT ... VALUES (...),(...); chunks."""
    i, n = 0, len(blob)
    while i < n:
        if blob[i] != "(":
            i += 1
            continue
        i += 1
        row = []
        token = []
        in_str = False
        while i < n:
            ch = blob[i]
            if in_str:
                if ch == "\\" and i + 1 < n:
                    token.append(blob[i + 1]); i += 2; continue
                if ch == "'":
                    in_str = False
                    i += 1
                    continue
                token.append(ch); i += 1; continue
            if ch == "'":
                in_str = True; i += 1; continue
            if ch in ",)":
                raw = "".join(token).strip()
                token = []
                if raw.upper() == "NULL" or raw == "":
                    row.append(None)
                else:
                    try:
                        if "." in raw:
                            row.append(float(raw))
                        else:
                            row.append(int(raw))
                    except ValueError:
                        row.append(raw.strip("'"))
                i += 1
                if ch == ")":
                    yield tuple(row)
                    break
                continue
            token.append(ch); i += 1


def extract_table(sql: str, name: str):
    m = re.search(rf"LOCK TABLES `{name}` WRITE;\s*(.*?)\s*UNLOCK TABLES", sql, re.S)
    if not m:
        return []
    return list(parse_sql_values(m.group(1)))


def parse_lua_return_table(text: str) -> dict:
    """Parse Questie `QuestieDB.xxxData = [[return { ... }]]` into a Python dict."""
    m = re.search(r"\[\[return\s*(\{.*\})\s*\]\]", text, re.S)
    if not m:
        raise ValueError("no lua return table")
    s = m.group(1)
    i = 0
    n = len(s)

    def skip():
        nonlocal i
        while i < n and s[i] in " \t\r\n":
            i += 1

    def parse_value():
        nonlocal i
        skip()
        if i >= n:
            return None
        ch = s[i]
        if s.startswith("nil", i) and (i + 3 == n or not s[i+3].isalnum()):
            i += 3
            return None
        if ch in "'\"":
            quote = ch; i += 1
            out = []
            while i < n:
                c = s[i]
                if c == "\\" and i + 1 < n:
                    out.append(s[i+1]); i += 2; continue
                if c == quote:
                    i += 1; break
                out.append(c); i += 1
            return "".join(out)
        if ch == "{":
            return parse_table()
        if ch == "-" or ch.isdigit():
            j = i + 1
            while j < n and (s[j].isdigit() or s[j] in ".eE+-"):
                j += 1
            raw = s[i:j]; i = j
            if "." in raw or "e" in raw.lower():
                return float(raw)
            return int(raw)
        # identifier / unexpected
        j = i
        while j < n and (s[j].isalnum() or s[j] == "_"):
            j += 1
        raw = s[i:j]; i = j
        return raw

    def parse_table():
        nonlocal i
        assert s[i] == "{"
        i += 1
        # could be list or dict
        is_dict = False
        items = []
        mapping = {}
        skip()
        if i < n and s[i] == "}":
            i += 1
            return items
        while i < n:
            skip()
            if i < n and s[i] == "}":
                i += 1
                break
            # key?
            if s[i] == "[":
                i += 1
                key = parse_value()
                skip()
                if i < n and s[i] == "]":
                    i += 1
                skip()
                if i < n and s[i] == "=":
                    i += 1
                val = parse_value()
                mapping[key] = val
                is_dict = True
            else:
                val = parse_value()
                items.append(val)
            skip()
            if i < n and s[i] == ",":
                i += 1
                continue
            if i < n and s[i] == "}":
                i += 1
                break
        return mapping if is_dict else items

    skip()
    result = parse_table()
    return result if isinstance(result, dict) else {i+1: v for i, v in enumerate(result)}


def load_forever_items():
    ids = set()
    quality = {}
    ilvl = {}
    iclass = {}
    for path in (
        Path("/workspace/polestar-work/items/forever-items-70862.json"),
        Path("/workspace/polestar-work/items/forever-client-items-70862.json"),
    ):
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("items") or {}
        if isinstance(items, dict):
            for k, v in items.items():
                try:
                    iid = int(k)
                except ValueError:
                    continue
                ids.add(iid)
                if isinstance(v, dict):
                    if v.get("quality") is not None:
                        quality[iid] = int(v["quality"])
                    if v.get("ilvl") is not None:
                        ilvl[iid] = v["ilvl"]
                    if v.get("class") is not None:
                        iclass[iid] = v["class"]
        elif isinstance(items, list):
            for v in items:
                if isinstance(v, dict) and v.get("id") is not None:
                    ids.add(int(v["id"]))
    names_fr = {int(k): v for k, v in json.loads(Path("/workspace/polestar-work/items-fr-70862.json").read_text()).items() if str(k).isdigit()}
    names_en = {int(k): v for k, v in json.loads(Path("/workspace/polestar-work/items-en-70862.json").read_text()).items() if str(k).isdigit()}
    return ids, names_fr, names_en, quality, ilvl, iclass


def load_sql_templates():
    print("parsing CMaNGOS SQL…", flush=True)
    sql = SQL.read_text(encoding="utf-8", errors="replace")
    tables = {}
    for name in (
        "creature_loot_template", "gameobject_loot_template", "fishing_loot_template",
        "skinning_loot_template", "pickpocketing_loot_template", "reference_loot_template",
        "item_loot_template",
    ):
        rows = extract_table(sql, name)
        # entry, item, ChanceOrQuestChance, groupid, mincountOrRef, maxcount, condition_id, comments
        by = defaultdict(list)
        for r in rows:
            if len(r) < 6:
                continue
            by[int(r[0])].append({
                "item": int(r[1]),
                "chance": float(r[2] or 0),
                "group": int(r[3] or 0),
                "minref": int(r[4] or 1),
                "max": int(r[5] or 1),
            })
        tables[name] = by
        print(f"  {name}: {len(rows)} rows, {len(by)} templates", flush=True)

    creatures = {}
    for r in extract_table(sql, "creature_template"):
        # Entry=0 Name=1 Rank=33 LootId=56 Pickpocket=57 Skinning=58 MinLevel=3 MaxLevel=4
        if len(r) < 59:
            continue
        entry = int(r[0])
        creatures[entry] = {
            "name": r[1], "rank": int(r[33] or 0),
            "loot": int(r[56] or 0), "pickpocket": int(r[57] or 0), "skinning": int(r[58] or 0),
            "minlevel": r[3], "maxlevel": r[4],
        }
    print(f"  creature_template: {len(creatures)}", flush=True)

    gameobjects = {}
    for r in extract_table(sql, "gameobject_template"):
        if len(r) < 11:
            continue
        entry = int(r[0]); typ = int(r[1] or 0)
        data1 = int(r[9] or 0)  # data1
        gameobjects[entry] = {"name": r[3], "type": typ, "loot": data1 if typ in GO_LOOT_TYPES else 0}
    print(f"  gameobject_template: {len(gameobjects)}", flush=True)

    item_stats = {}
    for r in extract_table(sql, "item_template"):
        if len(r) < 15:
            continue
        try:
            entry = int(r[0])
        except (TypeError, ValueError):
            continue
        def inum(i):
            try:
                return int(r[i]) if r[i] is not None else None
            except (TypeError, ValueError):
                return None
        def fnum(i):
            try:
                return float(r[i]) if r[i] is not None else None
            except (TypeError, ValueError):
                return None
        stats = []
        # stat_type1=25, stat_value1=26, pairs through 10
        for i in range(10):
            typ, val = inum(25 + i*2), inum(26 + i*2)
            if typ and val:
                stats.append({"type": typ, "value": val})
        item_stats[entry] = {
            "quality": inum(5),
            "class": inum(1),
            "subclass": inum(2),
            "inv": inum(10),
            "ilvl": inum(13),
            "req": inum(14),
            "armor": inum(60) or None,
            "dmgMin": fnum(45),
            "dmgMax": fnum(46),
            "delay": inum(67),
            "bonding": inum(105),
            "displayId": inum(4),
            "stats": stats,
        }
    print(f"  item_template: {len(item_stats)}", flush=True)
    return tables, creatures, gameobjects, item_stats


def resolved_group_chances(entries):
    """CMaNGOS group rules: explicit chances keep their value; 0-chance items share the leftover equally."""
    groups = defaultdict(list)
    independent = []
    for e in entries:
        if e["group"]:
            groups[e["group"]].append(e)
        else:
            independent.append(e)
    out = []
    for e in independent:
        ch = abs(e["chance"])
        out.append({**e, "resolved": ch if ch > 0 else None, "quest": e["chance"] < 0})
    for gid, items in groups.items():
        explicit = [it for it in items if it["chance"] != 0]
        zeros = [it for it in items if it["chance"] == 0]
        used = sum(abs(it["chance"]) for it in explicit)
        leftover = max(0.0, 100.0 - used)
        share = (leftover / len(zeros)) if zeros else 0.0
        # If every explicit chance is equal and no zeros, leave them as stated
        for it in explicit:
            ch = abs(it["chance"])
            out.append({**it, "resolved": ch if ch > 0 else None, "quest": it["chance"] < 0})
        for it in zeros:
            out.append({**it, "resolved": share if share > 0 else None, "quest": False})
    return out


_EXPAND_CACHE = {}

def expand_template(tables, table_name, entry, scale=1.0, depth=0, seen=None):
    """Yield {item, chance, qty_min, qty_max, quest} after resolving references and groups."""
    if depth > 8 or not entry:
        return
    cache_key = (table_name, int(entry), round(scale, 8), depth)
    if seen is None and cache_key in _EXPAND_CACHE:
        yield from _EXPAND_CACHE[cache_key]
        return
    seen = seen or set()
    key = (table_name, int(entry))
    if key in seen:
        return
    seen = set(seen)
    seen.add(key)
    store = tables.get(table_name) or {}
    rows = store.get(int(entry)) or []
    if not rows:
        _EXPAND_CACHE[cache_key] = []
        return
    out = []
    for it in resolved_group_chances(rows):
        minref = it["minref"]
        chance = it["resolved"]
        effective = None if chance is None else chance * scale
        if minref < 0:
            ref_id = abs(minref)
            ref_scale = (effective if effective is not None else 100.0) / 100.0
            # rates stay per-roll (don't invent multiplied odds)
            for row in expand_template(tables, "reference_loot_template", ref_id, scale=ref_scale, depth=depth+1, seen=seen):
                out.append({**row, "via_ref": True})
        else:
            out.append({
                "item": it["item"],
                "chance": None if effective is None else min(100.0, effective),
                "qty_min": max(1, minref),
                "qty_max": max(max(1, minref), it["max"] or 1),
                "quest": it.get("quest") or False,
                "via_ref": table_name == "reference_loot_template" or depth > 0,
            })
    if depth == 0:
        _EXPAND_CACHE[cache_key] = out
    yield from out


def load_questie():
    print("parsing QuestieDB Forever…", flush=True)
    items_lua = (QDB / "foreverItemDB.lua").read_text(encoding="utf-8", errors="replace")
    npc_lua = (QDB / "foreverNpcDB.lua").read_text(encoding="utf-8", errors="replace")
    obj_lua = (QDB / "foreverObjectDB.lua").read_text(encoding="utf-8", errors="replace")
    items = parse_lua_return_table(items_lua)
    npcs = parse_lua_return_table(npc_lua)
    objs = parse_lua_return_table(obj_lua)
    print(f"  items {len(items)} npcs {len(npcs)} objects {len(objs)}", flush=True)
    return items, npcs, objs


def load_atlasloot():
    print("parsing AtlasLoot Classic…", flush=True)
    text = AL_DATA.read_text(encoding="utf-8", errors="replace")
    bosses = []
    # split on data["Name"]
    parts = re.split(r'\ndata\["([^"]+)"\]\s*=\s*\{', text)
    # parts[0] preamble, then key, body, key, body...
    for i in range(1, len(parts), 2):
        inst_key = parts[i]
        body = parts[i+1] if i+1 < len(parts) else ""
        content = "dungeon"
        if "RAID40_CONTENT" in body[:800] or "RAID20_CONTENT" in body[:800]:
            content = "raid"
        inst_m = re.search(r"InstanceID\s*=\s*(\d+)", body)
        map_m = re.search(r"MapID\s*=\s*(\d+)", body)
        instance_id = int(inst_m.group(1)) if inst_m else None
        map_id = int(map_m.group(1)) if map_m else None
        # boss blocks with npcID
        for bm in re.finditer(
            r'name\s*=\s*AL\["([^"]+)"\][^{]*?npcID\s*=\s*(\d+)(.*?)(?=\n\s*\{ --|\n\s*\},\s*\n\s*\{ --|\n\s*\},\s*\n\s*\},)',
            body, re.S):
            bname, npc, rest = bm.group(1), int(bm.group(2)), bm.group(3)
            items = [int(x) for x in re.findall(r"\{\s*\d+\s*,\s*(\d+)\s*\}", rest)]
            # filter obvious non-items later
            bosses.append({
                "instance_key": inst_key, "instance_id": instance_id, "map_id": map_id,
                "kind": content, "npc": npc, "name": bname, "items": items,
            })
    print(f"  atlasloot bosses {len(bosses)}", flush=True)
    return bosses


def merge_relations(tables, creatures, gameobjects, q_items, q_npcs, q_objs, forever_ids):
    """Build unique (sourceType, sourceId, itemId) -> observations list."""
    forever_npcs = {int(k) for k in q_npcs.keys()}
    forever_objs = {int(k) for k in q_objs.keys()}
    groups = defaultdict(list)

    def add(source_type, source_id, item_id, obs):
        if item_id not in forever_ids:
            return
        groups[(source_type, str(source_id), int(item_id))].append(obs)

    # CMaNGOS creature / skinning / pickpocket
    for cid, ct in creatures.items():
        if cid not in forever_npcs:
            continue
        if ct["loot"]:
            for row in expand_template(tables, "creature_loot_template", ct["loot"]):
                add("creature", cid, row["item"], {
                    "rate": row["chance"], "origin": "classic", "kind": "observed",
                    "version": "cmangos/classic-db ClassicDB_1_12_1_z2815",
                    "qty_min": row["qty_min"], "qty_max": row["qty_max"],
                    "method": "drop", "quest": row["quest"],
                    "via_ref": bool(row.get("via_ref")),
                })
        if ct["skinning"]:
            for row in expand_template(tables, "skinning_loot_template", ct["skinning"]):
                add("creature", cid, row["item"], {
                    "rate": row["chance"], "origin": "classic", "kind": "observed",
                    "version": "cmangos/classic-db ClassicDB_1_12_1_z2815",
                    "qty_min": row["qty_min"], "qty_max": row["qty_max"],
                    "method": "skinning", "via_ref": bool(row.get("via_ref")),
                })
        if ct["pickpocket"]:
            for row in expand_template(tables, "pickpocketing_loot_template", ct["pickpocket"]):
                add("creature", cid, row["item"], {
                    "rate": row["chance"], "origin": "classic", "kind": "observed",
                    "version": "cmangos/classic-db ClassicDB_1_12_1_z2815",
                    "qty_min": row["qty_min"], "qty_max": row["qty_max"],
                    "method": "pickpocketing", "via_ref": bool(row.get("via_ref")),
                })

    # Gameobjects
    for oid, go in gameobjects.items():
        if oid not in forever_objs or not go["loot"]:
            continue
        method = {3: "chest", 25: "fishing"}.get(go["type"], "object")
        for row in expand_template(tables, "gameobject_loot_template", go["loot"]):
            add("object", oid, row["item"], {
                "rate": row["chance"], "origin": "classic", "kind": "observed",
                "version": "cmangos/classic-db ClassicDB_1_12_1_z2815",
                "qty_min": row["qty_min"], "qty_max": row["qty_max"],
                "method": method,
            })

    # Fishing by zone (entry = area id). Keep if we will attach via zone later; no NPC filter.
    for area, _rows in tables["fishing_loot_template"].items():
        for row in expand_template(tables, "fishing_loot_template", area):
            add("fishing", f"area:{area}", row["item"], {
                "rate": row["chance"], "origin": "classic", "kind": "observed",
                "version": "cmangos/classic-db ClassicDB_1_12_1_z2815",
                "qty_min": row["qty_min"], "qty_max": row["qty_max"],
                "method": "fishing",
            })

    # Containers
    for item_entry, _rows in tables["item_loot_template"].items():
        if int(item_entry) not in forever_ids:
            continue
        for row in expand_template(tables, "item_loot_template", item_entry):
            add("container", item_entry, row["item"], {
                "rate": row["chance"], "origin": "classic", "kind": "observed",
                "version": "cmangos/classic-db ClassicDB_1_12_1_z2815",
                "qty_min": row["qty_min"], "qty_max": row["qty_max"],
                "method": "container",
            })

    # Questie drops (no rate) for Forever sources missing a rate later — always record as relation
    def field(row, idx):
        if not isinstance(row, (list, tuple)) or len(row) < idx:
            return None
        return row[idx-1]

    for iid, row in q_items.items():
        try:
            item_id = int(iid)
        except (TypeError, ValueError):
            continue
        npc_drops = field(row, 2) or []
        obj_drops = field(row, 3) or []
        item_drops = field(row, 4) or []
        if not isinstance(npc_drops, (list, tuple)):
            npc_drops = []
        if not isinstance(obj_drops, (list, tuple)):
            obj_drops = []
        if not isinstance(item_drops, (list, tuple)):
            item_drops = []
        for npc in npc_drops:
            try:
                npc = int(npc)
            except (TypeError, ValueError):
                continue
            if npc not in forever_npcs:
                continue
            add("creature", npc, item_id, {
                "rate": None, "origin": "questie-forever", "kind": "observed",
                "version": "QuestieDB data/Forever", "method": "drop",
            })
        for oid in obj_drops:
            try:
                oid = int(oid)
            except (TypeError, ValueError):
                continue
            if oid not in forever_objs:
                continue
            add("object", oid, item_id, {
                "rate": None, "origin": "questie-forever", "kind": "observed",
                "version": "QuestieDB data/Forever", "method": "object",
            })
        for cid in item_drops:
            try:
                cid = int(cid)
            except (TypeError, ValueError):
                continue
            if cid not in forever_ids:
                continue
            add("container", cid, item_id, {
                "rate": None, "origin": "questie-forever", "kind": "observed",
                "version": "QuestieDB data/Forever", "method": "container",
            })

    return groups


def add_atlasloot(groups, bosses, forever_ids, forever_npcs):
    for b in bosses:
        if b["npc"] not in forever_npcs:
            continue
        for item in b["items"]:
            if item not in forever_ids:
                continue
            groups[("creature", str(b["npc"]), int(item))].append({
                "rate": None, "origin": "atlasloot", "kind": "observed",
                "version": "AtlasLootClassic data.lua (Vanilla)", "method": "drop",
                "instance_key": b["instance_key"], "instance_kind": b["kind"],
                "boss_name": b["name"],
            })
    return groups


def finalize(groups, names_fr, names_en, quality, creatures, q_npcs, q_objs, q_items=None, item_stats=None):
    public = []
    internal = []
    stats = {"pairs": 0, "officialForeverRates": 0, "observedOrAverageRates": 0,
             "singleSourceApprox": 0, "averagedApprox": 0, "emptyRates": 0}
    for (stype, sid, item_id), recs in sorted(groups.items(), key=lambda x: (x[0][0], int(re.sub(r'\D','0',x[0][1]) or 0), x[0][2])):
        # observations for rates: only those with a numeric rate
        obs = [r for r in recs if r.get("rate") is not None]
        rate = aggregate_rates(obs) if obs else None
        qty_min = qty_max = None
        methods = []
        inst = None
        for r in recs:
            if r.get("qty_min") is not None:
                qty_min = r["qty_min"] if qty_min is None else min(qty_min, r["qty_min"])
            if r.get("qty_max") is not None:
                qty_max = r["qty_max"] if qty_max is None else max(qty_max, r["qty_max"])
            if r.get("method") and r["method"] not in methods:
                methods.append(r["method"])
            inst = inst or r.get("instance_key")
        if rate and rate.get("precedence") == "forever-official":
            stats["officialForeverRates"] += 1
        elif rate and rate.get("sourceCount", 1) > 1:
            stats["averagedApprox"] += 1
            stats["observedOrAverageRates"] += 1
        elif rate:
            stats["singleSourceApprox"] += 1
            stats["observedOrAverageRates"] += 1
        else:
            stats["emptyRates"] += 1
        stats["pairs"] += 1
        en = names_en.get(item_id) or ""
        if not en and q_items:
            row = q_items.get(item_id) or q_items.get(str(item_id))
            if isinstance(row, (list, tuple)) and row and isinstance(row[0], str):
                en = row[0]
        name = {"fr": names_fr.get(item_id) or "", "en": en}
        rarity = quality.get(item_id)
        if rarity is None and item_stats and item_id in item_stats:
            rarity = item_stats[item_id].get("quality")
        classic_obs = [r for r in recs if r.get("origin") == "classic"]
        via_ref = bool(classic_obs) and all(r.get("via_ref") for r in classic_obs)
        public.append({
            "itemId": item_id,
            "sourceId": sid,
            "sourceType": stype,
            "name": {k: v for k, v in name.items() if v},
            "rarity": rarity,
            "qtyMin": qty_min, "qtyMax": qty_max,
            "methods": methods,
            "instanceKey": inst,
            "viaRef": via_ref,
            "pool": "world" if via_ref else "specific",
            "rate": ({
                "display": rate["display"], "value": rate["value"], "approx": rate["approx"],
                "kind": rate["kind"], "originLabel": rate["originLabel"], "tooltip": rate["tooltip"],
            } if rate else None),
        })
        internal.append({
            "itemId": item_id, "sourceId": sid, "sourceType": stype,
            "observations": [
                {k: r[k] for k in r if k in {"rate", "origin", "kind", "version", "method", "n", "qty_min", "qty_max"}}
                for r in recs
            ],
            "importedAt": TODAY,
        })
    return public, internal, stats


def source_meta(sid, stype, creatures, q_npcs, q_objs):
    try:
        iid = int(sid)
    except (TypeError, ValueError):
        return {"name_en": sid, "rank": 0}
    if stype == "creature":
        q = q_npcs.get(iid) or q_npcs.get(str(iid))
        name = None; rank = 0; zone = None; spawns = None
        if isinstance(q, (list, tuple)):
            name = q[0] if q else None
            rank = int(q[5] or 0) if len(q) > 5 else 0
            zone = q[8] if len(q) > 8 else None
            spawns = q[6] if len(q) > 6 else None
        if not name and iid in creatures:
            name = creatures[iid]["name"]
            rank = creatures[iid]["rank"]
        minlevel = maxlevel = None
        if isinstance(q, (list, tuple)):
            if len(q) > 4:
                try:
                    minlevel = int(q[3]) if q[3] is not None else None
                    maxlevel = int(q[4]) if q[4] is not None else None
                except (TypeError, ValueError):
                    pass
        if minlevel is None and iid in creatures:
            minlevel = creatures[iid].get("minlevel")
            maxlevel = creatures[iid].get("maxlevel")
        return {"name_en": name or f"NPC {iid}", "rank": rank, "zone": zone, "spawns": spawns, "id": iid,
                "min_level": minlevel, "max_level": maxlevel}
    if stype == "object":
        q = q_objs.get(iid) or q_objs.get(str(iid))
        name = q[0] if isinstance(q, (list, tuple)) and q else f"Object {iid}"
        return {"name_en": name, "rank": 0, "id": iid}
    return {"name_en": str(sid), "rank": 0, "id": sid}


def main():
    INTERNAL.mkdir(parents=True, exist_ok=True)
    STAGING_OUT.mkdir(parents=True, exist_ok=True)
    forever_ids, names_fr, names_en, quality, ilvl, iclass = load_forever_items()
    print("Forever client items:", len(forever_ids), flush=True)
    tables, creatures, gameobjects, item_stats = load_sql_templates()
    q_items, q_npcs, q_objs = load_questie()
    bosses = load_atlasloot()
    # normalize questie keys to int
    q_npcs_i = {int(k): v for k, v in q_npcs.items() if str(k).lstrip("-").isdigit()}
    q_objs_i = {int(k): v for k, v in q_objs.items() if str(k).lstrip("-").isdigit()}

    groups = merge_relations(tables, creatures, gameobjects, q_items, q_npcs_i, q_objs_i, forever_ids)
    groups = add_atlasloot(groups, bosses, forever_ids, set(q_npcs_i))
    print("raw grouped pairs", len(groups), flush=True)
    public, internal, stats = finalize(groups, names_fr, names_en, quality, creatures, q_npcs_i, q_objs_i, q_items, item_stats)
    print("stats", json.dumps(stats), flush=True)

    # Persist a compact SQLite store (not served; also cached under /workspace/loot-caches).
    import sqlite3, shutil
    db_cache = Path("/workspace/loot-caches/forever-loot.sqlite")
    db_repo = INTERNAL / "loot.sqlite"
    db_cache.parent.mkdir(parents=True, exist_ok=True)
    if db_cache.exists():
        db_cache.unlink()
    conn = sqlite3.connect(db_cache)
    c = conn.cursor()
    c.executescript("""
    PRAGMA journal_mode=OFF;
    PRAGMA synchronous=OFF;
    CREATE TABLE relations (
      source_type TEXT NOT NULL,
      source_id TEXT NOT NULL,
      item_id INTEGER NOT NULL,
      name_fr TEXT,
      name_en TEXT,
      rarity INTEGER,
      qty_min INTEGER,
      qty_max INTEGER,
      methods TEXT,
      instance_key TEXT,
      rate_json TEXT,
      via_ref INTEGER,
      PRIMARY KEY (source_type, source_id, item_id)
    );
    CREATE INDEX idx_rel_item ON relations(item_id);
    CREATE TABLE sources (
      source_type TEXT NOT NULL,
      source_id TEXT NOT NULL,
      name_en TEXT,
      rank INTEGER,
      zone_id INTEGER,
      instance_key TEXT,
      instance_kind TEXT,
      min_level INTEGER,
      max_level INTEGER,
      PRIMARY KEY (source_type, source_id)
    );
    """)
    rel_rows = []
    src_rows = {}
    for row in public:
        rel_rows.append((
            row["sourceType"], str(row["sourceId"]), int(row["itemId"]),
            (row.get("name") or {}).get("fr") or "",
            (row.get("name") or {}).get("en") or "",
            row.get("rarity"), row.get("qtyMin"), row.get("qtyMax"),
            ",".join(row.get("methods") or []),
            row.get("instanceKey"),
            json.dumps(row["rate"], ensure_ascii=False) if row.get("rate") else None,
            1 if row.get("viaRef") else 0,
        ))
        key = (row["sourceType"], str(row["sourceId"]))
        if key not in src_rows:
            meta = source_meta(row["sourceId"], row["sourceType"], creatures, q_npcs_i, q_objs_i)
            inst = row.get("instanceKey")
            kind = None
            src_rows[key] = (key[0], key[1], meta.get("name_en"), int(meta.get("rank") or 0),
                             meta.get("zone") if isinstance(meta.get("zone"), int) else None,
                             inst, kind, meta.get("min_level"), meta.get("max_level"))
    c.executemany("INSERT OR REPLACE INTO relations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rel_rows)
    # overlay atlas instance keys on sources
    boss_by_npc = {str(b["npc"]): b for b in bosses}
    for key, rec in list(src_rows.items()):
        if key[0] == "creature" and key[1] in boss_by_npc:
            b = boss_by_npc[key[1]]
            rec = (rec[0], rec[1], rec[2] or b["name"], rec[3], rec[4], b.get("instance_key") or rec[5], b.get("kind"), rec[7] if len(rec)>7 else None, rec[8] if len(rec)>8 else None)
            src_rows[key] = rec
    c.executemany("INSERT OR REPLACE INTO sources VALUES (?,?,?,?,?,?,?,?,?)", list(src_rows.values()))
    c.execute("CREATE TABLE stats (k TEXT PRIMARY KEY, v TEXT)")
    c.execute("INSERT INTO stats VALUES ('report', ?)", (json.dumps(stats),))
    conn.commit(); conn.close()
    # full graph stays in the persistent cache, not in the git tree

    # slim public index only — shards for published entities are written by generate-loot-sheets.py
    (WIKI / "loot-index.json").write_text(json.dumps({"version": 1, "generated": TODAY, "stats": stats, "relations": [], "sharded": True}, ensure_ascii=False)+"\n", encoding="utf-8")
    (INTERNAL / "import-report.json").write_text(json.dumps(stats, indent=2)+"\n", encoding="utf-8")
    (STAGING_OUT / "_generated-from-caches.json").write_text(json.dumps({"meta": {"origin": "merged", "date": TODAY}, "stats": stats}, indent=2)+"\n")
    stats_path = Path("/workspace/loot-caches/item-stats.json")
    stats_path.write_text(json.dumps(item_stats, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
    (INTERNAL / "item-stats-count.json").write_text(json.dumps({"items": len(item_stats)}, indent=2)+"\n")
    print("wrote sqlite", db_cache, "pairs", stats["pairs"], "sources", len(src_rows), "item_stats", len(item_stats), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

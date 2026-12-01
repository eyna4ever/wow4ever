#!/usr/bin/env python3
"""Build a zone bestiary + loot payload from Forever sources only (pilot: Durotar).

No Classic auto-transpose. No invented rates. Official forever-db item_source
chances are kept distinct from Forever observed `seen` counts (Drop Tables).
Parameterized so later zones can reuse the same script without a new audit.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

TOKEN = "491e29"
SCHEMA = "wk-zone-bestiaire/1"

RANK_FR = {0: "Normal", 1: "Élite", 2: "Élite rare", 3: "Boss", 4: "Rare"}
RANK_EN = {0: "Normal", 1: "Elite", 2: "Rare Elite", 3: "Boss", 4: "Rare"}

QUALITY_EN = {0: "Poor", 1: "Common", 2: "Uncommon", 3: "Rare", 4: "Epic", 5: "Legendary", 6: "Artifact", 7: "Heirloom"}
QUALITY_FR = {0: "Médiocre", 1: "Commun", 2: "Inhabituel", 3: "Rare", 4: "Épique", 5: "Légendaire", 6: "Artéfact", 7: "Héritage"}

CLASS_EN = {
    0: "Consumable", 1: "Container", 2: "Weapon", 3: "Gem", 4: "Armor",
    5: "Reagent", 6: "Projectile", 7: "Trade Goods", 8: "Generic", 9: "Recipe",
    10: "Money", 11: "Quiver", 12: "Quest", 13: "Key", 14: "Permanent", 15: "Miscellaneous",
}
CLASS_FR = {
    0: "Consommable", 1: "Conteneur", 2: "Arme", 3: "Gemme", 4: "Armure",
    5: "Réactif", 6: "Projectile", 7: "Artisanat", 8: "Générique", 9: "Recette",
    10: "Argent", 11: "Carquois", 12: "Quête", 13: "Clé", 14: "Permanent", 15: "Divers",
}

HERB_EN = {
    "Peacebloom", "Silverleaf", "Earthroot", "Mageroyal", "Briarthorn", "Bruiseweed",
    "Wild Steelbloom", "Kingsblood", "Liferoot", "Fadeleaf", "Goldthorn",
    "Khadgar's Whisker", "Wintersbite", "Firebloom", "Purple Lotus", "Arthas' Tears",
    "Sungrass", "Blindweed", "Ghost Mushroom", "Gromsblood", "Golden Sansam",
    "Dreamfoil", "Mountain Silversage", "Plaguebloom", "Icecap", "Black Lotus",
    "Stranglekelp", "Grave Moss", "Wildvine", "Wilted Peacebloom",
}
ORE_WORDS = ("Vein", "Deposit", "Ore")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def published_index(root: Path, lang_dir: str, folder: str) -> dict[int, str]:
    out: dict[int, str] = {}
    base = root / "wiki" / lang_dir / folder
    if not base.exists():
        return out
    prefix = f"/{lang_dir}/{folder}/"
    for p in base.glob("*-*/index.html"):
        m = re.search(r"-(\d+)$", p.parent.name)
        if m:
            out[int(m.group(1))] = prefix + p.parent.name + "/"
    return out


def is_hidden(name: str | None) -> bool:
    if not name:
        return False
    return "Only GM" in name or name.startswith("Waypoint") or name.startswith("Spawn Point")


def item_fields(rec):
    if not rec:
        return {}
    # [name, quality, reqLevel, itemLevel, class, subclass, slot, iconFileId, ...]
    out = {
        "quality": rec[1] if len(rec) > 1 else None,
        "reqLevel": rec[2] if len(rec) > 2 else None,
        "itemLevel": rec[3] if len(rec) > 3 else None,
        "classId": rec[4] if len(rec) > 4 else None,
        "subclassId": rec[5] if len(rec) > 5 else None,
        "iconFileId": rec[7] if len(rec) > 7 else None,
    }
    return out


def yard_to_pct(x, y, frame):
    px = (y - frame["left"]) / (frame["right"] - frame["left"]) * 100
    py = (x - frame["top"]) / (frame["bottom"] - frame["top"]) * 100
    return round(px, 1), round(py, 1)


def add_loc(bucket: list, x, y, source: str, seen: set):
    key = (round(float(x), 1), round(float(y), 1))
    if key in seen:
        return
    if not (0 <= key[0] <= 100 and 0 <= key[1] <= 100):
        return
    seen.add(key)
    bucket.append({"x": key[0], "y": key[1], "source": source})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path("/workspace/wow4ever-elite-09"))
    ap.add_argument("--forever-json", type=Path, default=Path("/workspace/foreverfraddons-db/forever.json"))
    ap.add_argument("--forever-db", type=Path, default=Path("/workspace/polestar/forever-db"))
    ap.add_argument("--zone", default="durotar")
    ap.add_argument("--ui-map", type=int, default=1411)
    ap.add_argument("--area-id", type=int, default=14)
    ap.add_argument("--verified-at", default=date.today().isoformat())
    ap.add_argument("--token", default=TOKEN)
    args = ap.parse_args()

    repo = args.repo
    ff = load_json(args.forever_json)
    ui_map = str(args.ui_map)
    zone = args.zone

    pos_path = repo / "wiki" / "assets" / "atlas" / "positions-forever-491e16" / f"{args.ui_map}.json"
    map_path = repo / "wiki" / "assets" / "carte" / str(args.ui_map) / "donnees.json"
    positions = load_json(pos_path) if pos_path.exists() else {"entities": {}}
    donnees = load_json(map_path) if map_path.exists() else {"pins": []}

    npc_db = ff.get("npc", {})
    obj_db = ff.get("obj", {})
    item_db = ff.get("item", {})
    ctype = ff.get("ctype", {})
    seen = ff.get("seen", {})
    world = {str(k): v for k, v in (ff.get("world") or {}).items()}
    vend = set(str(k) for k in (ff.get("vend") or {}))
    train = set(str(k) for k in (ff.get("train") or {}))
    loc_fr = ff.get("loc", {}).get("frFR", {})
    loc_en = ff.get("loc", {}).get("enUS", {})
    fr_npc, en_npc = loc_fr.get("npc", {}), loc_en.get("npc", {})
    fr_item, en_item = loc_fr.get("item", {}), loc_en.get("item", {})
    fr_obj, en_obj = loc_fr.get("obj", {}), loc_en.get("obj", {})
    fr_quest, en_quest = loc_fr.get("quest", {}), loc_en.get("quest", {})
    ctypename_fr = loc_fr.get("ctypename", {})
    cfamily_fr = loc_fr.get("cfamily", {})
    spz = ff.get("spz", {})
    qg, qe = ff.get("qg", {}), ff.get("qe", {})
    quest_db = ff.get("quest", {})
    meta = ff.get("meta", {})

    # forever-db package meta
    pkg = {}
    idx_p = args.forever_db / "index.json"
    if idx_p.exists():
        pkg = load_json(idx_p)
    client_build = (
        (pkg.get("clientBuild") if isinstance(pkg, dict) else None)
        or (pkg.get("meta", {}) or {}).get("clientBuild")
        or "1.60.1.70532"
    )
    if isinstance(pkg, dict) and not isinstance(client_build, str):
        client_build = str(client_build)
    # datapackage or index may nest it
    for cand in (args.forever_db / "datapackage.json", args.forever_db / "index.json"):
        if cand.exists():
            raw = load_json(cand)
            if isinstance(raw, dict):
                client_build = raw.get("clientBuild") or raw.get("client_build") or (raw.get("metadata") or {}).get("clientBuild") or client_build
                if "version" in raw and "forever" in str(raw).lower():
                    pass

    # ui_map frame
    frame = None
    uimap_file = args.forever_db / "data" / "ui_map.jsonl"
    if uimap_file.exists():
        with uimap_file.open() as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("ui_map") == args.ui_map:
                    frame = r
                    break

    # official chances (quest-relevant designed tables)
    official: dict[int, list] = defaultdict(list)
    isrc_file = args.forever_db / "data" / "item_source.jsonl"
    if isrc_file.exists():
        with isrc_file.open() as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("kind") == "npc":
                    official[int(r["id"])].append(r)

    icons_dir = repo / "wiki" / "assets"
    icon_ids = set()
    for p in icons_dir.glob("icone-jeu-*.webp"):
        m = re.search(r"icone-jeu-(\d+)\.webp$", p.name)
        if m:
            icon_ids.add(int(m.group(1)))

    cre_fr = published_index(repo, "fr", "creatures")
    cre_en = published_index(repo, "en", "creatures")
    item_fr = published_index(repo, "fr", "objets")
    item_en = published_index(repo, "en", "items")

    # Membership: explicit ui_map, published atlas positions, existing zone map pins.
    npc_ids: set[int] = set()
    obj_ids: set[int] = set()
    for key, maps in spz.items():
        if ui_map in maps or args.ui_map in maps:
            if key.startswith("c"):
                npc_ids.add(int(key[1:]))
            elif key.startswith("o"):
                obj_ids.add(int(key[1:]))
    pos_npcs, pos_objs = {}, {}
    for e in (positions.get("entities") or {}).values():
        kind = e.get("kind")
        nid = int(str(e.get("id", "0")).split(":")[-1])
        if kind == "npc":
            npc_ids.add(nid)
            pos_npcs[nid] = e
        elif kind == "object":
            obj_ids.add(nid)
            pos_objs[nid] = e
    pin_npcs: dict[int, list] = defaultdict(list)
    pin_objs: dict[int, list] = defaultdict(list)
    pin_roles: dict[int, set] = defaultdict(set)
    for p in donnees.get("pins") or []:
        pid = int(p["id"])
        if p.get("k") == "npc":
            npc_ids.add(pid)
            pin_npcs[pid].append(p)
            pin_roles[pid].update(p.get("r") or [])
        elif p.get("k") == "object":
            obj_ids.add(pid)
            pin_objs[pid].append(p)

    # spawns for member ids only (do not pull every NPC in the map bbox — Orgrimmar overlap)
    spawn_npc: dict[int, list] = defaultdict(list)
    spawn_obj: dict[int, list] = defaultdict(list)
    spawn_file = args.forever_db / "data" / "spawn.jsonl"
    if frame and spawn_file.exists():
        with spawn_file.open() as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("map") != frame.get("map"):
                    continue
                iid = int(r["id"])
                if r["kind"] == "npc" and iid in npc_ids:
                    spawn_npc[iid].append(r)
                elif r["kind"] == "object" and iid in obj_ids:
                    spawn_obj[iid].append(r)

    # quests: only those anchored on this zone map, or given/ended by an NPC
    # whose documented maps are this ui_map alone (avoids pulling Ashenvale /
    # Winterspring / cloth-donation quests from multi-zone NPCs).
    def parse_actor(tag: str):
        if not tag:
            return None, None
        if tag.startswith("c"):
            return "npc", int(tag[1:])
        if tag.startswith("o"):
            return "object", int(tag[1:])
        return None, None

    def maps_of(kind: str, iid: int) -> set[str]:
        key = ("c" if kind == "npc" else "o") + str(iid)
        return {str(m) for m in (spz.get(key) or {})}

    local_npcs = set(pin_npcs) | {i for i, e in pos_npcs.items() if any(
        (loc.get("map") in (args.ui_map, ui_map) or loc.get("zone") == zone)
        for loc in (e.get("locations") or [])
    )}
    local_objs = set(pin_objs) | {i for i, e in pos_objs.items() if any(
        (loc.get("map") in (args.ui_map, ui_map) or loc.get("zone") == zone)
        for loc in (e.get("locations") or [])
    )}
    solo_npcs = {i for i in npc_ids if maps_of("npc", i) <= {ui_map} and maps_of("npc", i)}
    solo_objs = {i for i in obj_ids if maps_of("object", i) <= {ui_map} and maps_of("object", i)}
    # Positions can place a multi-zone NPC (e.g. Witch Doctor Mau'ari) on this
    # map; do not inherit that NPC's other-zone quests. Zone-map pins and
    # single-map (spz) NPCs are the quest anchors.
    anchored_npcs = set(pin_npcs) | solo_npcs
    anchored_objs = set(pin_objs) | solo_objs

    quest_ids: set[int] = set()
    for table in (qg, qe):
        for qid, actors in table.items():
            for a in actors or []:
                kind, iid = parse_actor(str(a))
                if kind == "npc" and iid in anchored_npcs:
                    quest_ids.add(int(qid))
                if kind == "object" and iid in anchored_objs:
                    quest_ids.add(int(qid))
    # Add quests already listed on the existing zone map, matched by English name.
    map_names = set()
    for v in (donnees.get("quests") or {}).values():
        map_names.update(v.get("g") or [])
        map_names.update(v.get("e") or [])
    name_to_qid = {rec[0]: int(qid) for qid, rec in quest_db.items() if isinstance(rec, list) and rec}
    for name in map_names:
        if name in name_to_qid:
            quest_ids.add(name_to_qid[name])

    items_out: dict[str, dict] = {}

    def ensure_item(item_id: int):
        key = str(item_id)
        if key in items_out:
            return items_out[key]
        rec = item_db.get(key)
        fields = item_fields(rec)
        name_en = en_item.get(key) or (rec[0] if rec else None)
        name_fr = fr_item.get(key)
        icon_id = fields.get("iconFileId")
        icon = None
        if isinstance(icon_id, int) and icon_id in icon_ids:
            icon = f"icone-jeu-{icon_id}.webp"
        is_world = key in world
        entry = {
            "id": item_id,
            "name": {"en": name_en, "fr": name_fr or None},
            "quality": fields.get("quality"),
            "reqLevel": fields.get("reqLevel"),
            "itemLevel": fields.get("itemLevel"),
            "classId": fields.get("classId"),
            "icon": icon,
            "href": {"fr": item_fr.get(item_id), "en": item_en.get(item_id)},
            "scope": "world" if is_world else "specific",
            "inForeverClient": rec is not None,
        }
        items_out[key] = entry
        return entry

    npcs_out = []
    skipped_hidden = 0
    for nid in sorted(npc_ids):
        rec = npc_db.get(str(nid))
        name_en = en_npc.get(str(nid)) or (rec[0] if rec else (pos_npcs.get(nid, {}).get("name") or {}).get("en"))
        if is_hidden(name_en) or is_hidden(rec[0] if rec else None):
            skipped_hidden += 1
            continue
        name_fr = fr_npc.get(str(nid)) or (pos_npcs.get(nid, {}).get("name") or {}).get("fr")
        # do not invent FR: if the only "FR" equals a missing loc, still emit if sourced from positions
        if name_fr == name_en and str(nid) not in fr_npc:
            # positions often copy EN into FR when loc is missing; treat as unsourced FR
            if not fr_npc.get(str(nid)):
                # keep positions FR only when loc has it; otherwise null
                # actually positions may have real FR from forever-db loc already used at generation
                # safer: if FR string != EN, keep it; if equal, it's fine for proper names (Kaltunk)
                pass
        level_min = rec[2] if rec and len(rec) > 2 else None
        level_max = rec[3] if rec and len(rec) > 3 else None
        rank = rec[4] if rec and len(rec) > 4 else None
        type_obj = None
        family_obj = None
        ct = ctype.get(str(nid))
        if ct:
            type_en = ct[0]
            # map typenames: ctypename keys are numeric ids; invert via known English
            type_id = None
            type_map_en = {
                "Beast": 1, "Dragonkin": 2, "Demon": 3, "Elemental": 4, "Giant": 5,
                "Undead": 6, "Humanoid": 7, "Critter": 8, "Mechanical": 9,
                "Not specified": 10, "Totem": 11, "Non-combat Pet": 12,
            }
            type_id = type_map_en.get(type_en)
            type_fr = ctypename_fr.get(str(type_id)) if type_id is not None else None
            type_obj = {"id": type_id, "en": type_en, "fr": type_fr}
            if len(ct) > 1 and ct[1]:
                fam_en = ct[1]
                # invert FR family table
                fam_id = None
                for fid, label in cfamily_fr.items():
                    # cannot invert EN from FR; store English from ctype, FR if we can map later
                    pass
                family_fr_map = {
                    "Wolf": "1", "Cat": "2", "Spider": "3", "Bear": "4", "Boar": "5",
                    "Crocolisk": "6", "Carrion Bird": "7", "Crab": "8", "Gorilla": "9",
                    "Raptor": "11", "Tallstrider": "12", "Felhunter": "15", "Voidwalker": "16",
                    "Succubus": "17", "Doomguard": "19", "Scorpid": "20", "Turtle": "21",
                    "Imp": "23", "Bat": "24", "Hyena": "25", "Owl": "26", "Wind Serpent": "27",
                    "Fox": None,
                }
                fid = family_fr_map.get(fam_en)
                family_fr = cfamily_fr.get(fid) if fid else None
                family_obj = {"en": fam_en, "fr": family_fr, "id": int(fid) if fid else None}

        locs: list = []
        seen_xy: set = set()
        for p in pin_npcs.get(nid, []):
            add_loc(locs, p["x"], p["y"], "zone-map-forever-db", seen_xy)
        for loc in (pos_npcs.get(nid, {}).get("locations") or []):
            if loc.get("map") in (args.ui_map, ui_map, None) or loc.get("zone") == zone:
                add_loc(locs, loc["x"], loc["y"], "positions-forever-db", seen_xy)
        if frame:
            for s in spawn_npc.get(nid, []):
                px, py = yard_to_pct(s["x"], s["y"], frame)
                add_loc(locs, px, py, "forever-db-spawn", seen_xy)

        loot_official = []
        for r in official.get(nid, []):
            iid = int(r["item"])
            ensure_item(iid)
            row = {
                "itemId": iid,
                "kind": "official",
                "source": "forever-db item_source",
                "licence": "GPL-3.0",
                "gameVersion": str(client_build),
                "verifiedAt": args.verified_at,
            }
            if r.get("chance") is not None:
                row["chance"] = r["chance"]
            loot_official.append(row)

        loot_observed = []
        sk = seen.get("c" + str(nid)) or {}
        kills_n = None
        for iid_s, arr in sk.items():
            if not isinstance(arr, list) or len(arr) < 2:
                continue
            drops, kills = arr[0], arr[1]
            try:
                iid = int(iid_s)
            except ValueError:
                continue
            ensure_item(iid)
            if kills_n is None or (isinstance(kills, (int, float)) and kills > kills_n):
                kills_n = kills
            rate = None
            if isinstance(kills, (int, float)) and kills > 0 and isinstance(drops, (int, float)):
                rate = round(100.0 * drops / kills, 2)
            loot_observed.append({
                "itemId": iid,
                "kind": "observed",
                "drops": drops,
                "kills": kills,
                "rate": rate,
                "source": "Drop Tables (WoW Forever) via forever.json seen",
                "licence": "CC BY-SA 4.0",
                "gameVersion": "WoW Forever",
                "verifiedAt": args.verified_at,
            })

        roles = sorted(pin_roles.get(nid, set()))
        if str(nid) in vend:
            roles = sorted(set(roles) | {"vendor"})
        if str(nid) in train:
            roles = sorted(set(roles) | {"trainer"})

        npcs_out.append({
            "id": nid,
            "name": {"fr": name_fr or None, "en": name_en or None},
            "levelMin": level_min,
            "levelMax": level_max,
            "rank": rank,
            "rankLabel": {
                "fr": RANK_FR.get(rank) if rank in RANK_FR else None,
                "en": RANK_EN.get(rank) if rank in RANK_EN else None,
            } if rank in RANK_FR else None,
            "type": type_obj,
            "family": family_obj,
            "roles": roles,
            "locations": locs,
            "href": {"fr": cre_fr.get(nid), "en": cre_en.get(nid)},
            "lootOfficial": loot_official,
            "lootObserved": loot_observed,
            "killsObserved": kills_n,
        })

    # objects (profession resources + POI)
    objects_out = []
    for oid in sorted(obj_ids):
        rec = obj_db.get(str(oid))
        name_en = en_obj.get(str(oid)) or (rec[0] if rec else (pos_objs.get(oid, {}).get("name") or {}).get("en"))
        name_fr = fr_obj.get(str(oid)) or (pos_objs.get(oid, {}).get("name") or {}).get("fr")
        if name_fr == name_en and str(oid) not in fr_obj:
            # keep equal names (proper / already translated elsewhere)
            pass
        profession = None
        if name_en in HERB_EN or (name_en or "").replace("Wilted ", "") in HERB_EN:
            profession = "herb"
        elif name_en and any(w in name_en for w in ORE_WORDS):
            profession = "ore"
        locs, seen_xy = [], set()
        for p in pin_objs.get(oid, []):
            add_loc(locs, p["x"], p["y"], "zone-map-forever-db", seen_xy)
        for loc in (pos_objs.get(oid, {}).get("locations") or []):
            if loc.get("map") in (args.ui_map, ui_map, None) or loc.get("zone") == zone:
                add_loc(locs, loc["x"], loc["y"], "positions-forever-db", seen_xy)
        if frame:
            for s in spawn_obj.get(oid, []):
                px, py = yard_to_pct(s["x"], s["y"], frame)
                add_loc(locs, px, py, "forever-db-spawn", seen_xy)
        objects_out.append({
            "id": oid,
            "name": {"fr": name_fr or None, "en": name_en or None},
            "profession": profession,
            "locations": locs,
        })

    quests_out = []
    for qid in sorted(quest_ids):
        rec = quest_db.get(str(qid))
        name_en = en_quest.get(str(qid)) or (rec[0] if rec else None)
        name_fr = fr_quest.get(str(qid))
        level = rec[1] if rec and len(rec) > 1 else None
        req = rec[2] if rec and len(rec) > 2 else None
        quests_out.append({
            "id": qid,
            "name": {"fr": name_fr or None, "en": name_en or None},
            "level": level,
            "reqLevel": req,
        })

    # World loot aggregation: items with scope=world observed or official in this zone
    world_rows = []
    # itemId -> list of (npc, drops, kills, rate, official_chance)
    by_item: dict[int, dict] = {}
    npc_by_id = {n["id"]: n for n in npcs_out}
    for n in npcs_out:
        for row in n["lootObserved"]:
            ensure_item(row["itemId"])
            if items_out[str(row["itemId"])]["scope"] != "world":
                continue
            slot = by_item.setdefault(row["itemId"], {"observed": [], "official": []})
            slot["observed"].append({
                "npcId": n["id"],
                "drops": row["drops"],
                "kills": row["kills"],
                "rate": row["rate"],
                "levelMin": n["levelMin"],
                "levelMax": n["levelMax"],
            })
        for row in n["lootOfficial"]:
            ensure_item(row["itemId"])
            if items_out[str(row["itemId"])]["scope"] != "world":
                continue
            slot = by_item.setdefault(row["itemId"], {"observed": [], "official": []})
            if "chance" in row:
                slot["official"].append({"npcId": n["id"], "chance": row["chance"], "levelMin": n["levelMin"], "levelMax": n["levelMax"]})

    for iid, slot in sorted(by_item.items()):
        obs = slot["observed"]
        weighted = None
        kills_sum = sum(o["kills"] or 0 for o in obs)
        drops_sum = sum(o["drops"] or 0 for o in obs)
        if kills_sum > 0:
            weighted = round(100.0 * drops_sum / kills_sum, 2)
        levels = [lv for o in (obs + slot["official"]) for lv in (o.get("levelMin"), o.get("levelMax")) if isinstance(lv, (int, float))]
        world_rows.append({
            "itemId": iid,
            "scope": "world",
            "weightedObservedRate": weighted,
            "drops": drops_sum or None,
            "kills": kills_sum or None,
            "monsters": [
                {"npcId": o["npcId"], "drops": o.get("drops"), "kills": o.get("kills"), "rate": o.get("rate"), "chance": o.get("chance")}
                for o in obs + slot["official"]
            ],
            "levelMin": min(levels) if levels else None,
            "levelMax": max(levels) if levels else None,
        })

    # coverage / honesty
    vis = npcs_out
    coverage = {
        "npcs": len(vis),
        "npcsHiddenSkipped": skipped_hidden,
        "objects": len(objects_out),
        "herbs": sum(1 for o in objects_out if o["profession"] == "herb"),
        "ores": sum(1 for o in objects_out if o["profession"] == "ore"),
        "quests": len(quests_out),
        "items": len(items_out),
        "npcsWithFrName": sum(1 for n in vis if n["name"]["fr"]),
        "npcsWithEnName": sum(1 for n in vis if n["name"]["en"]),
        "npcsWithPublishedFicheFr": sum(1 for n in vis if n["href"]["fr"]),
        "npcsWithType": sum(1 for n in vis if n["type"]),
        "npcsWithFamily": sum(1 for n in vis if n["family"]),
        "npcsWithRankLabel": sum(1 for n in vis if n["rankLabel"]),
        "npcsWithLevel": sum(1 for n in vis if n["levelMin"] is not None),
        "npcsWithLocation": sum(1 for n in vis if n["locations"]),
        "npcsWithOfficialLoot": sum(1 for n in vis if n["lootOfficial"]),
        "npcsWithObservedLoot": sum(1 for n in vis if n["lootObserved"]),
        "officialPairs": sum(len(n["lootOfficial"]) for n in vis),
        "officialPairsWithChance": sum(1 for n in vis for r in n["lootOfficial"] if "chance" in r),
        "observedPairs": sum(len(n["lootObserved"]) for n in vis),
        "worldLootItems": len(world_rows),
        "worldLootWithWeightedRate": sum(1 for r in world_rows if r["weightedObservedRate"] is not None),
    }

    payload = {
        "schema": SCHEMA,
        "token": args.token,
        "zone": zone,
        "uiMap": args.ui_map,
        "areaId": args.area_id,
        "gameVersion": str(client_build),
        "addonBuild": meta.get("build"),
        "verifiedAt": args.verified_at,
        "sources": [
            {
                "id": "forever-db-polestar",
                "title": "Polestar forever-db",
                "version": "2026.11.1",
                "gameVersion": str(client_build),
                "licence": "GPL-3.0",
                "usedFor": "item_source official chances (quest-relevant designed tables), spawn coordinates, ui_map frame",
                "url": "https://github.com/fitzforge/polestar",
            },
            {
                "id": "foreverfraddons-forever-db",
                "title": "foreverfraddons/forever-db (forever.json)",
                "build": meta.get("build"),
                "hash": meta.get("hash"),
                "licence": "GPL-3.0",
                "usedFor": "NPC/object/item/quest names and FR loc, creature type/family (ctype, partial), vendors/trainers, ui_map membership (spz), world-drop flag, observed kills (seen)",
                "url": "https://github.com/foreverfraddons/forever-db",
            },
            {
                "id": "drop-tables",
                "title": "Drop Tables (WoW Forever loot counts)",
                "licence": "CC BY-SA 4.0",
                "usedFor": "Observed drop counts and kill sample sizes (forever.json seen)",
                "url": "https://github.com/valcheffnet/DropTables",
                "credit": "Drop Tables contributors, including Blackthornes Farmer (MIT), Efficient Games (CC BY 4.0), Everloot (CC BY-SA 4.0)",
            },
            {
                "id": "positions-forever",
                "title": "Atlas positions (positions-forever-491e16)",
                "licence": "GPL-3.0",
                "usedFor": "Already-published map coordinates and names on the zone atlas",
            },
            {
                "id": "zone-map-pins",
                "title": f"assets/carte/{args.ui_map}/donnees.json",
                "version": donnees.get("version"),
                "commit": donnees.get("commit"),
                "licence": "GPL-3.0",
                "usedFor": "Existing interactive map pins (quest roles) and coordinates",
            },
        ],
        "notes": {
            "officialVsObserved": "item_source.chance is a designed official probability (percent) for quest-relevant items only. seen[] is a Forever observed count (drops, kills). They are never mixed into one number.",
            "classic": "Merged Classic (cMaNGOS / VMaNGOS / pfQuest) loot chances in forever.json drop tables are NOT used here. Missing rates display as Non documenté.",
            "family": "ctype in forever.json covers only a subset of NPCs; family/type are omitted when unsourced.",
            "regional": "No Forever source distinguishes regional loot from world or specific loot. Regional is not displayed as a third category.",
            "fiches": "Individual encyclopedia sheets are linked only when a published page already exists. No duplicate fiches are generated.",
            "outland": "Forever client only. No Outland / TBC / Wrath content.",
        },
        "labels": {
            "quality": {"fr": QUALITY_FR, "en": QUALITY_EN},
            "itemClass": {"fr": CLASS_FR, "en": CLASS_EN},
        },
        "coverage": coverage,
        "npcs": npcs_out,
        "objects": objects_out,
        "quests": quests_out,
        "items": items_out,
        "worldLoot": world_rows,
    }

    out_path = repo / "wiki" / "data" / "zones" / f"{zone}-bestiaire.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes)")
    print(json.dumps(coverage, indent=2))


if __name__ == "__main__":
    main()

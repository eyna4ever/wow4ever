#!/usr/bin/env python3
"""Build wiki/data/zones-meta.json from forever-db + atlas + existing wiki routes.

Reproducible. No hand-entered values. A field is written only when a source
supports it. Method is recorded in the JSON under "method".
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = Path("/workspace/foreverfraddons-db/forever.json")
FORBIDDEN = re.compile(
    r"outland|outreterre|hellfire peninsula|zangarmarsh|\bnagrand\b|terokkar|netherstorm|"
    r"blade'?s edge|shadowmoon valley|eversong|ghostlands|azuremyst|bloodmyst|"
    r"quel.?danas|silvermoon|the exodar|borean tundra|howling fjord|dragonblight|"
    r"grizzly hills|zul.?drak|sholazar|crystalsong|icecrown|storm peaks|wintergrasp|"
    r"utgarde|the nexus\b|ulduar|trial of the crusader|karazhan|magisters.? terrace|"
    r"sunwell|black temple|tempest keep|coilfang|gruul|zul.?aman|"
    r"the mechanar|the botanica|the arcatraz|shattered halls|the steamvault|"
    r"burning crusade|\bwrath of the lich\b|\bretail\b|"
    r"firelands|molten front|brawl.?gar|bizmo'?s brawlpub|blackwing descent|"
    r"blackrock caverns|upper blackrock spire|scarlet halls|"
    r"the burning of andorhal|scarlet enclave|the black morass|"
    r"culling of stratholme|well of eternity|end time|hour of twilight|"
    r"dragon soul|darkmoon faire island|demon fall canyon|"
    r"warsong gulch|arathi basin|eye of the storm|isle of conquest|"
    r"twilight highlands|deepholm|\buldum\b|the maelstrom|wandering isle",
    re.I,
)
TEST_QUEST = re.compile(r"\bTEST\b|UNUSED|DELETE ME|Quest Path|\"Chow\"|Programmer Isle", re.I)
DROP_PLACE = re.compile(
    r"UNUSED|DELETE ME|Programmer|zzOLD|\bGeneric\b|^Transport,|"
    r"^The Great Sea$|^The Forbidding Sea$|^The Veiled Sea$|^South Seas|"
    r"^Lordamere Lake$|^GM Island$",
    re.I,
)
SETTLEMENT = re.compile(
    r"\b(village|city|town|keep|abbey|camp|harbor|harbour|post|refuge|"
    r"retreat|chapel|outpost|hold|mill|farm|isle|isles|port|coast)\b|"
    r"^(goldshire|razor hill|crossroads|ratchet|kargath|stonard|darkshire|"
    r"lakeshire|sentinel hill|thelsamar|southshore|tarren mill|auberdine|"
    r"astranaar|theramore|gadgetzan|everlook|menethil|booty bay|"
    r"valley of trials|northshire valley)$",
    re.I,
)
TOKEN = "491e27"


def slugify(name: str) -> str:
    n = unicodedata.normalize("NFKD", name)
    n = "".join(c for c in n if not unicodedata.combining(c))
    n = n.lower().replace("'", "").replace("'", "").replace("'", "")
    n = re.sub(r"[^a-z0-9]+", "-", n).strip("-")
    return n


def load_wiki_routes(wiki: Path) -> dict[str, dict[str, str]]:
    """Map slugify(folder) and folder name -> {fr, en} hrefs."""
    out: dict[str, dict[str, str]] = {}

    def add(lang: str, kind: str, folder: str):
        href = f"/{lang}/{kind}/{folder}/"
        keys = {folder, slugify(folder)}
        for k in keys:
            out.setdefault(k, {})
            out[k][lang] = href

    for lang, zones, dungeons in (
        ("fr", "zones", "donjons-raids"),
        ("en", "zones", "dungeons-raids"),
    ):
        zdir = wiki / lang / zones
        if zdir.is_dir():
            for p in zdir.iterdir():
                if p.is_dir() and (p / "index.html").exists():
                    add(lang, zones, p.name)
        ddir = wiki / lang / dungeons
        if ddir.is_dir():
            for p in ddir.iterdir():
                if p.is_dir() and (p / "index.html").exists():
                    add(lang, dungeons, p.name)
    return out


def hrefs_for(name_en: str, name_fr: str, routes: dict, slugs_extra: list[str] | None = None) -> dict:
    keys = [slugify(name_en), slugify(name_fr)]
    if slugs_extra:
        keys.extend(slugs_extra)
    found: dict[str, str] = {}
    for k in keys:
        if k in routes:
            found.update(routes[k])
    return found


def aliases(en_name: str) -> set[str]:
    n = en_name.lower().strip()
    out = {n}
    for suf in (
        " forest", " mountains", " glades", " vale", " hills", " highlands",
        " foothills", " crater", " marsh", " woods",
    ):
        if n.endswith(suf):
            out.add(n[: -len(suf)].strip())
    special = {
        "tirisfal glades": "tirisfal",
        "elwynn forest": "elwynn",
        "stranglethorn vale": "stranglethorn",
        "redridge mountains": "redridge",
        "arathi highlands": "arathi",
        "dustwallow marsh": "dustwallow",
        "swamp of sorrows": "swamp of sorrows",
        "un'goro crater": "un'goro crater",
        "the barrens": "the barrens",
        "the hinterlands": "the hinterlands",
        "silverpine forest": "silverpine forest",
        "western plaguelands": "western plaguelands",
        "eastern plaguelands": "eastern plaguelands",
        "burning steppes": "burning steppes",
        "searing gorge": "searing gorge",
        "blasted lands": "blasted lands",
        "stonetalon mountains": "stonetalon mountains",
        "thousand needles": "thousand needles",
        "hillsbrad foothills": "hillsbrad",
        "alterac mountains": "alterac",
        "mount hyjal": "mount hyjal",
        "zephras isle": "zephras",
        "riverglades": "riverglades",
    }
    if n in special:
        out.add(special[n])
    return out



def parse_classic_zones(path: Path) -> dict[str, dict]:
    """Parse Warcraft Wiki Classic_zones table (CC-BY-SA). Returns by English zone name."""
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    out: dict[str, dict] = {}
    # Split rows starting with | [[
    rows = re.split(r"\n\|-", text)
    for row in rows:
        # region name
        m = re.search(r"\[\[(?:[A-Z][^\]|]*\|)?([^\]|]+?)(?: \(Classic\))?\]\]", row)
        if not m:
            continue
        name = m.group(1).strip()
        if name in {"Alliance", "Horde", "Contested", "Eastern Kingdoms", "Kalimdor", "Classic"}:
            continue
        # PvP status: a line that is exactly Alliance, Horde or Contested (with optional link)
        status = None
        if re.search(r"^\|\s*\[\[Alliance\]\]\s*$", row, re.M) or re.search(r"^\|\s*Alliance\s*$", row, re.M):
            status = "alliance"
        elif re.search(r"^\|\s*\[\[Horde\]\]\s*$", row, re.M) or re.search(r"^\|\s*Horde\s*$", row, re.M):
            status = "horde"
        elif re.search(r"Contested", row):
            # "Contested" appears in the PvP Status cell; also in notes rarely
            # Prefer a short cell
            if re.search(r"^\|\s*Contested\s*$", row, re.M) or re.search(r"^\|\s*\[\[Contested territory\|Contested\]\]", row, re.M):
                status = "contested"
            elif re.search(r"^\|\s*Contested\b", row, re.M):
                status = "contested"
        towns = []
        # {{alliance}}[[Goldshire]], ({{alliance}}[[Stormwind City]])
        for tm in re.finditer(
            r"(\()?\{\{(?:alliance|Alliance|horde|Horde|Neutral Icon Small|Neutral)\}\}\s*\[\[(?:[^\]|]+\|)?([^\]|]+?)\]\](\))?",
            row,
            re.I,
        ):
            town = tm.group(2).strip()
            # drop pipe leftovers already handled
            if "|" in town:
                town = town.split("|")[-1].strip()
            towns.append({
                "en": town,
                "capital_hint": bool(tm.group(1) or tm.group(3)),  # parenthesized
                "raw": tm.group(0),
            })
        # also bare [[Town]] after a faction icon might be missed; already covered
        if not status and not towns:
            continue
        # normalize common names
        aliases = {
            "barrens": "The Barrens",
            "the barrens": "The Barrens",
            "hinterlands": "The Hinterlands",
            "the hinterlands": "The Hinterlands",
            "the blasted lands": "Blasted Lands",
            "blasted lands": "Blasted Lands",
        }
        key = aliases.get(name.lower(), name)
        out[key.lower()] = {"name": key, "pvp": status, "towns": towns}
    return out


def main_cluster(vals: list[int], max_gap: int = 3) -> list[int] | None:
    """Largest cluster of levels separated by at most max_gap; tie → lower cluster."""
    if not vals:
        return None
    s = sorted(vals)
    clusters: list[list[int]] = [[s[0]]]
    for v in s[1:]:
        if v - clusters[-1][-1] <= max_gap:
            clusters[-1].append(v)
        else:
            clusters.append([v])
    clusters.sort(key=lambda c: (-len(c), c[0]))
    best = clusters[0]
    if len(best) < 3:
        return None
    return best


def build(db_path: Path, wiki: Path, out_path: Path) -> dict:
    data = json.loads(db_path.read_text(encoding="utf-8"))
    atlas = json.loads((wiki / "atlas-data.json").read_text(encoding="utf-8"))
    area: dict = data["area"]
    loc_fr: dict = data.get("loc", {}).get("frFR", {}).get("area", {})
    zbord: dict = data.get("zbord", {})
    quest: dict = data.get("quest", {})
    qx_tbl: dict = data.get("qx", {})
    npc: dict = data.get("npc", {})
    spz: dict = data.get("spz", {})
    taxi: dict = data.get("taxi", {})
    dng: dict = data.get("dng", {})
    meta_db = data.get("meta", {})
    routes = load_wiki_routes(wiki)
    classic_path = ROOT / "pipeline/data/classic-zones-warcraft-wiki-gg.wikitext"
    classic = parse_classic_zones(classic_path)

    children: dict[int, set[int]] = defaultdict(set)
    by_name: dict[str, list[int]] = defaultdict(list)
    for k, v in area.items():
        aid = int(k)
        by_name[v[0].lower()].append(aid)
        if v[2]:
            children[int(v[2])].add(aid)

    ui_to_area: dict[int, int] = {}
    for k, v in zbord.items():
        if str(k).isdigit() and v.get("ui"):
            ui_to_area[int(v["ui"])] = int(k)

    def area_name_fr(aid: int, en: str) -> str:
        fr = loc_fr.get(str(aid))
        return fr if fr else en

    def resolve_area(z: dict) -> int | None:
        ui = z.get("map")
        if ui in ui_to_area:
            return ui_to_area[ui]
        en = z["name"]["en"].lower()
        cands = by_name.get(en, [])
        preferred = []
        for aid in cands:
            rec = area[str(aid)]
            if FORBIDDEN.search(rec[0]):
                continue
            preferred.append((0 if rec[2] == 0 else 1, aid))
        if preferred:
            preferred.sort()
            return preferred[0][1]
        return None

    # quest levels per area id
    q_levels: dict[int, list[int]] = defaultdict(list)
    for qid, qx in qx_tbl.items():
        if len(qx) <= 10 or not isinstance(qx[10], int):
            continue
        q = quest.get(qid) or quest.get(str(qid))
        if not q or not q[0] or not isinstance(q[1], int) or q[1] <= 0 or q[1] > 60:
            continue
        if TEST_QUEST.search(str(q[0])) or FORBIDDEN.search(str(q[0])):
            continue
        q_levels[qx[10]].append(q[1])

    # creature levels per ui map
    cre_ui: dict[int, list[int]] = defaultdict(list)
    for cid, maps in spz.items():
        nid = cid[1:] if str(cid).startswith("c") else str(cid)
        rec = npc.get(nid) or npc.get(str(nid))
        if not rec or len(rec) < 4:
            continue
        mn, mx = rec[2], rec[3]
        if not isinstance(mn, int) or mn <= 0 or mn > 63:
            continue
        if not rec[0] or FORBIDDEN.search(str(rec[0])):
            continue
        hi = mx if isinstance(mx, int) and 0 < mx <= 63 else mn
        if not isinstance(maps, dict):
            continue
        for ui in maps:
            try:
                cre_ui[int(ui)].extend([mn, hi])
            except (TypeError, ValueError):
                continue

    capitals = [z for z in atlas["zones"] if z.get("capital")]
    cap_names = {z["name"]["en"].lower(): z for z in capitals}

    def taxi_parts(label: str) -> tuple[str, str] | None:
        if "," not in label:
            return None
        if DROP_PLACE.search(label) or label.startswith("Quest Path") or FORBIDDEN.search(label):
            return None
        a, b = [x.strip() for x in label.split(",", 1)]
        if not a or not b:
            return None
        return a, b

    zones_out = {}
    slug_index = {}

    for z in atlas["zones"]:
        zid = z["id"]
        en = z["name"]["en"]
        fr = z["name"]["fr"]
        if FORBIDDEN.search(en) or FORBIDDEN.search(fr):
            continue
        aid = resolve_area(z)
        rec = area.get(str(aid)) if aid else None
        ids = {aid} if aid else set()
        if aid:
            ids |= children.get(aid, set())

        entry: dict = {
            "id": zid,
            "ui_map": z.get("map"),
            "name": {"fr": fr, "en": en},
            "slugs": {"fr": zid, "en": None},
            "sources": [],
            "confiance": "elevee" if rec else "partielle",
        }
        # EN slug from filesystem
        en_hrefs = hrefs_for(en, fr, routes, [zid])
        if "en" in en_hrefs:
            entry["slugs"]["en"] = en_hrefs["en"].rstrip("/").split("/")[-1]
        if "fr" in en_hrefs:
            entry["href_fr"] = en_hrefs["fr"]
        if "en" in en_hrefs:
            entry["href_en"] = en_hrefs["en"]

        if aid:
            entry["area_id"] = aid
            entry["sources"].append("forever-db:area")

        # Continent — atlas grouping already used on /fr/zones/ and /en/zones/
        cont = z.get("continent")
        if cont == "kalimdor":
            entry["continent"] = {
                "id": "kalimdor",
                "fr": "Kalimdor",
                "en": "Kalimdor",
                "href_fr": "/fr/zones/#fiches-kalimdor",
                "href_en": "/en/zones/#fiches-kalimdor",
                "source": "wiki:atlas-data.json#zones.continent",
                "confiance": "elevee",
            }
        elif cont == "eastern-kingdoms":
            entry["continent"] = {
                "id": "eastern-kingdoms",
                "fr": "Royaumes de l’Est",
                "en": "Eastern Kingdoms",
                "href_fr": "/fr/zones/#fiches-eastern-kingdoms",
                "href_en": "/en/zones/#fiches-eastern-kingdoms",
                "source": "wiki:atlas-data.json#zones.continent",
                "confiance": "elevee",
            }
        else:
            entry["continent"] = {
                "id": "forever-regions",
                "fr": "Régions Forever",
                "en": "Forever regions",
                "href_fr": "/fr/zones/#fiches-forever-regions",
                "href_en": "/en/zones/#fiches-forever-regions",
                "source": "wiki:atlas-data.json#zones.continent (absent → regroupement existant)",
                "confiance": "elevee",
            }
        entry["sources"].append("wiki:atlas-data.json")

        # Type from area flags
        if rec:
            flags = rec[5]
            if flags in (312,) or z.get("capital"):
                typ_fr, typ_en = "Ville", "City"
                typ_src = "forever-db:area.flags=312" if flags == 312 else "wiki:atlas-data.json#capital"
            else:
                typ_fr, typ_en = "Zone", "Zone"
                typ_src = "forever-db:area.flags"
            entry["type"] = {
                "fr": typ_fr,
                "en": typ_en,
                "source": typ_src,
                "confiance": "elevee",
            }

        # Faction from AreaTable factionGroupMask (index 4)
        if rec:
            mask = rec[4]
            if mask == 4:
                entry["faction"] = {
                    "id": "horde",
                    "fr": "Horde",
                    "en": "Horde",
                    "source": "forever-db:area.factionGroupMask=4 (table AreaTable du client Forever)",
                    "confiance": "elevee",
                }
            elif mask == 2:
                entry["faction"] = {
                    "id": "alliance",
                    "fr": "Alliance",
                    "en": "Alliance",
                    "source": "forever-db:area.factionGroupMask=2 (table AreaTable du client Forever)",
                    "confiance": "elevee",
                }
            # mask 0: do not invent a label here; Classic_zones may add "Contestée" later if explicit

        # Levels: main cluster of quest levels; fallback creature cluster if < 3 quests
        qv: list[int] = []
        for a in ids:
            qv.extend(q_levels.get(a, []))
        cluster = main_cluster(qv)
        level_src = None
        if cluster and not z.get("capital"):
            entry["level_min"] = int(cluster[0])
            entry["level_max"] = int(cluster[-1])
            entry["level_n"] = len(cluster)
            entry["level_n_all"] = len(qv)
            entry["level_method"] = (
                "Groupe de niveaux le plus peuplé parmi les quêtes dont qx[10] "
                "est la zone ou une sous-zone fille ; un écart de plus de 3 niveaux "
                "sépare un autre groupe (quêtes isolées de haut niveau exclues)."
            )
            level_src = "forever-db:quest+qx"
            entry["level_source"] = level_src
            entry["sources"].append(level_src)
        elif not z.get("capital"):
            cre = list(cre_ui.get(int(z["map"]), []))
            # also try zbord ui if different
            if aid and aid in {int(k) for k in zbord if str(k).isdigit()}:
                alt_ui = zbord[str(aid)].get("ui")
                if alt_ui and int(alt_ui) != int(z["map"]):
                    cre.extend(cre_ui.get(int(alt_ui), []))
            cclu = main_cluster(cre)
            if cclu:
                entry["level_min"] = int(cclu[0])
                entry["level_max"] = int(cclu[-1])
                entry["level_n"] = len(cclu)
                entry["level_method"] = (
                    "Moins de 3 quêtes exploitables : plage dérivée des niveaux "
                    "min/max des PNJ dont le spawn (spz) est sur la carte UI de la zone."
                )
                level_src = "forever-db:npc+spz"
                entry["level_source"] = level_src
                entry["confiance"] = "moyenne"
                entry["sources"].append(level_src)

        if "level_min" in entry and entry["level_min"] > entry["level_max"]:
            entry.pop("level_min", None)
            entry.pop("level_max", None)
            entry.pop("level_source", None)

        # Capital / hub from taxi labels "City, Zone"
        zone_al = aliases(en)
        capital = None
        taxi_hubs = []
        for _tid, tv in taxi.items():
            label = tv[0] if tv else ""
            parts = taxi_parts(label)
            if not parts:
                continue
            left, right = parts
            if right.lower() not in zone_al and not any(right.lower() == a for a in zone_al):
                # also allow exact right == alias
                if not any(a == right.lower() or a.startswith(right.lower()) or right.lower().startswith(a) for a in zone_al):
                    continue
                # require a tight match: alias equality or zone starts with right
                if right.lower() not in zone_al and en.lower() != right.lower() and not en.lower().startswith(right.lower()):
                    continue
            taxi_hubs.append(left)
            left_l = left.lower()
            # capital city?
            cap_z = None
            for cn, cz in cap_names.items():
                if left_l == cn or left_l == cz["name"]["en"].lower().replace(" city", ""):
                    cap_z = cz
                    break
            if cap_z and cap_z["id"] != zid:
                capital = cap_z
        if capital:
            ch = hrefs_for(capital["name"]["en"], capital["name"]["fr"], routes, [capital["id"]])
            cap_obj = {
                "id": capital["id"],
                "fr": capital["name"]["fr"],
                "en": capital["name"]["en"],
                "source": 'forever-db:taxi (libellé « {0}, {1} »)'.format(capital["name"]["en"].split()[0] if False else left_if(capital, en), en),
                "confiance": "elevee",
            }
            # fix source string properly
            cap_obj["source"] = (
                "forever-db:taxi (nœud de vol nommé d'après la ville capitale et cette zone, "
                "ex. « {0}, {1} »)".format(capital["name"]["en"].replace(" City", ""), en)
            )
            if "fr" in ch:
                cap_obj["href_fr"] = ch["fr"]
            if "en" in ch:
                cap_obj["href_en"] = ch["en"]
            entry["capital"] = cap_obj
            entry["sources"].append("forever-db:taxi")

        cz = classic.get(en.lower()) or classic.get(en.lower().replace("the ", "", 1))
        if not cz:
            for k, v in classic.items():
                if en.lower() == k or en.lower().endswith(k) or k.endswith(en.lower()):
                    cz = v
                    break
                if aliases(en) & {k, v["name"].lower()}:
                    cz = v
                    break
        # Contested: only if the Classic_zones table says so explicitly, and AreaTable has no faction mask
        if cz and cz.get("pvp") == "contested" and "faction" not in entry:
            entry["faction"] = {
                "id": "contested",
                "fr": "Contestée",
                "en": "Contested",
                "source": "warcraft.wiki.gg/wiki/Classic_zones (CC-BY-SA), colonne « PvP Status » = Contested ; recoupé avec forever-db AreaTable (factionGroupMask=0)",
                "confiance": "elevee",
            }
            entry["sources"].append("warcraft.wiki.gg:Classic_zones (CC-BY-SA)")

        # Capital from parenthesized key towns (e.g. (Darnassus), (Stormwind City)) if present in Forever atlas
        if "capital" not in entry and cz:
            for town in cz.get("towns") or []:
                if not town.get("capital_hint"):
                    continue
                tname = town["en"].lower().replace(" city", "")
                for cn, capz in cap_names.items():
                    if tname == cn or tname == capz["name"]["en"].lower().replace(" city", ""):
                        ch = hrefs_for(capz["name"]["en"], capz["name"]["fr"], routes, [capz["id"]])
                        cap_obj = {
                            "id": capz["id"],
                            "fr": capz["name"]["fr"],
                            "en": capz["name"]["en"],
                            "source": "warcraft.wiki.gg/wiki/Classic_zones (CC-BY-SA), « Key Towns » : ({0}) ; ville présente dans l'atlas Forever".format(capz["name"]["en"]),
                            "confiance": "elevee",
                        }
                        if "fr" in ch:
                            cap_obj["href_fr"] = ch["fr"]
                        if "en" in ch:
                            cap_obj["href_en"] = ch["en"]
                        entry["capital"] = cap_obj
                        capital = capz
                        entry["sources"].append("warcraft.wiki.gg:Classic_zones (CC-BY-SA)")
                        break
                if "capital" in entry:
                    break

        # In-zone main settlement (hub) from first Key Town that exists in forever-db, if no capital already...
        # Always record hub when a key town in the zone exists in forever-db (even if capital is set).
        def find_area_named(tname: str):
            target = tname.lower().replace("the ", "", 1).strip()
            for k, rec in area.items():
                rec_n = rec[0].lower().replace("the ", "", 1).strip()
                if rec_n == target:
                    return int(k), rec
            return None

        def settlement_score(tname: str, has_taxi: bool) -> int:
            n = tname.lower()
            if re.search(r"\b(farm|pumpkin|quarry|vineyard|logging camp|barracks)\b", n):
                base = 5
            elif re.search(r"\b(village|town|shire|hill|harbor|harbour|crossroads|city|abbey|isle)\b", n) or n in {
                "goldshire", "razor hill", "dolanaar", "auberdine", "thelsamar", "brill", "kharanos",
                "astranaar", "gadgetzan", "theramore", "everlook", "nighthaven", "cenarion hold",
            }:
                base = 80
            elif re.search(r"\b(camp|post|retreat|point|chapel|keep)\b", n):
                base = 40
            else:
                base = 30
            return base + (100 if has_taxi else 0)

        if "hub" not in entry:
            candidates = []
            if cz:
                for town in cz.get("towns") or []:
                    if town.get("capital_hint"):
                        continue
                    tname = town["en"]
                    found_area = find_area_named(tname)
                    in_taxi = any(tname.lower().replace("the ", "") in h.lower().replace("the ", "") or h.lower().replace("the ", "") in tname.lower().replace("the ", "") for h in taxi_hubs)
                    if not found_area and not in_taxi:
                        continue
                    score = settlement_score(tname, in_taxi)
                    candidates.append((score, tname, found_area, "warcraft.wiki.gg/wiki/Classic_zones (CC-BY-SA), « Key Towns » : {0} ; présent dans forever-db (AreaTable ou nœud de vol)".format(tname)))
            if not candidates:
                for h in taxi_hubs:
                    if capital and h.lower() in {capital["name"]["en"].lower(), capital["name"]["en"].replace(" City", "").lower()}:
                        continue
                    if find_area_named(h) or True:
                        candidates.append((settlement_score(h, True), h, find_area_named(h), "forever-db:taxi (nœud de vol « {0}, {1} »)".format(h, en)))
            if candidates:
                candidates.sort(key=lambda c: -c[0])
                score, tname, found_area, src = candidates[0]
                href = hrefs_for(tname, loc_lookup_by_name(tname, loc_fr, area) or tname, routes)
                hub_obj = {
                    "fr": (loc_lookup_by_name(tname, loc_fr, area) or tname),
                    "en": found_area[1][0] if found_area else tname,
                    "source": src,
                    "confiance": "elevee",
                }
                if "fr" in href:
                    hub_obj["href_fr"] = href["fr"]
                if "en" in href:
                    hub_obj["href_en"] = href["en"]
                entry["hub"] = hub_obj
                if "warcraft.wiki.gg" in src:
                    entry["sources"].append("warcraft.wiki.gg:Classic_zones (CC-BY-SA)")
                else:
                    entry["sources"].append("forever-db:taxi")

        # Key places
        places = []
        seen_names = set()

        def add_place(name_en: str, name_fr: str, kind: str, source: str, priority: int, href: dict | None = None, area_id: int | None = None):
            if not name_en or DROP_PLACE.search(name_en) or FORBIDDEN.search(name_en):
                return
            key = re.sub(r"^the ", "", name_en.lower()).strip()
            if key in seen_names:
                return
            seen_names.add(key)
            item = {
                "fr": name_fr or name_en,
                "en": name_en,
                "kind": kind,
                "priority": priority,
                "source": source,
                "confiance": "elevee",
            }
            h = href or hrefs_for(name_en, name_fr or name_en, routes)
            if "fr" in h:
                item["href_fr"] = h["fr"]
            if "en" in h:
                item["href_en"] = h["en"]
            if area_id:
                item["area_id"] = area_id
            places.append(item)

        if capital:
            add_place(
                capital["name"]["en"],
                capital["name"]["fr"],
                "ville",
                "forever-db:taxi + area.flags=312",
                1,
                hrefs_for(capital["name"]["en"], capital["name"]["fr"], routes, [capital["id"]]),
            )

        # taxi hubs in this zone (not the capital itself)
        for hub in taxi_hubs:
            if capital and hub.lower() in {capital["name"]["en"].lower(), capital["name"]["en"].replace(" City", "").lower()}:
                continue
            add_place(hub, loc_lookup_by_name(hub, loc_fr, area) or hub, "hub", "forever-db:taxi", 1)

        # dungeons whose parent area is this zone (or a child), Forever only
        seen_dng = set()
        if aid:
            for did, dv in dng.items():
                if not dv or not dv[0]:
                    continue
                if FORBIDDEN.search(dv[0]):
                    continue
                parent = dv[1] if len(dv) > 1 else None
                if parent not in ids:
                    continue
                nm = dv[0]
                if nm.lower() in seen_dng:
                    continue
                # If the name clearly belongs to another atlas zone, skip
                other = None
                nm_l = nm.lower()
                for oz in atlas["zones"]:
                    if oz["id"] == zid:
                        continue
                    oz_l = oz["name"]["en"].lower()
                    tokens = [w for w in re.split(r"[^a-z0-9]+", oz_l) if len(w) >= 4 and w not in {"the", "city", "mount", "isle"}]
                    if oz_l in nm_l and en.lower() not in nm_l:
                        other = oz
                        break
                    if tokens and all(tok in nm_l for tok in tokens) and not all(tok in en.lower() for tok in tokens):
                        other = oz
                        break
                if other:
                    continue
                seen_dng.add(nm.lower())
                frn = None
                # try loc for dungeon area id
                if str(did) in loc_fr:
                    frn = loc_fr[str(did)]
                add_place(nm, frn or nm, "donjon", "forever-db:dng (aire parente = cette zone)", 1)

        # child areas
        if aid:
            for cid in sorted(children.get(aid, set()), key=lambda i: area[str(i)][0]):
                crec = area[str(cid)]
                nm = crec[0]
                if DROP_PLACE.search(nm) or FORBIDDEN.search(nm):
                    continue
                explvl = crec[3] if len(crec) > 3 else 0
                is_settl = bool(SETTLEMENT.search(nm))
                kind = "village" if re.search(r"village|town|goldshire|razor hill", nm, re.I) else (
                    "ville" if crec[5] == 312 else "sous-zone"
                )
                prio = 1 if (is_settl or (isinstance(explvl, int) and explvl > 0)) else 2
                add_place(nm, area_name_fr(cid, nm), kind, "forever-db:area (sous-zone fille, AreaTable du client Forever)", prio, area_id=cid)

        # Mark Classic_zones key towns and add a one-sentence factual summary when sourced
        if cz:
            town_names = {tw["en"].lower().replace("the ", ""): tw for tw in cz.get("towns") or []}
            for item in places:
                en_n = (item.get("en") or "").lower().replace("the ", "")
                fr_n = item.get("fr") or item.get("en")
                tw = town_names.get(en_n)
                if not tw:
                    # tight alias only (not "Razor Hill" inside "Razor Hill Barracks")
                    tw = next((v for k, v in town_names.items() if k == en_n or k.replace("'", "") == en_n.replace("'", "")), None)
                if tw:
                    item["key_town"] = True
                    item["priority"] = 1
                    if item.get("kind") == "sous-zone":
                        item["kind"] = "village"
                    if not item.get("summary"):
                        item["summary"] = {
                            "fr": "Localité principale de {0}.".format(fr),
                            "en": "Main settlement of {0}.".format(en),
                        }
            if any(p.get("key_town") for p in places):
                entry["sources"].append("warcraft.wiki.gg:Classic_zones (CC-BY-SA)")

        # Short factual summaries for capitals / flight hubs already in the list
        for item in places:
            if item.get("summary"):
                continue
            if item.get("kind") == "ville" and entry.get("capital") and item.get("en", "").lower() in {
                (entry["capital"]["en"] or "").lower(),
                (entry["capital"]["en"] or "").lower().replace(" city", ""),
            }:
                item["summary"] = {
                    "fr": "Ville capitale de cette zone.",
                    "en": "Capital city of this zone.",
                }
            elif item.get("kind") == "hub":
                item["summary"] = {
                    "fr": "Relais de vol de la zone.",
                    "en": "Flight hub in this zone.",
                }
            elif item.get("kind") == "donjon":
                item["summary"] = {
                    "fr": "Donjon de cette zone.",
                    "en": "Dungeon in this zone.",
                }

        if places:
            entry["key_places"] = places
            entry["sources"].append("forever-db:area|dng|taxi")

        # unique sources
        entry["sources"] = sorted(set(entry["sources"]))
        zones_out[zid] = entry
        slug_index[zid] = zid
        if entry["slugs"].get("en"):
            slug_index[entry["slugs"]["en"]] = zid
        slug_index[slugify(en)] = zid
        slug_index[slugify(fr)] = zid

    payload = {
        "version": TOKEN,
        "generated": date.today().isoformat(),
        "forever_db": {
            "build": meta_db.get("build"),
            "hash": meta_db.get("hash"),
            "licence": "GPL-3.0",
            "project": "https://github.com/foreverfraddons/forever-db",
            "input": str(db_path),
        },
        "method": {
            "fr": (
                "Fichier généré par pipeline/scripts/build_zones_meta.py (aucune saisie manuelle). "
                "Sources, dans l'ordre : (1) forever-db (GPL-3.0, tables du client Forever et données fusionnées) ; "
                "(2) atlas-data.json et fiches déjà publiées (liens uniquement). "
                "Faction : masque de faction de AreaTable (2 = Alliance, 4 = Horde) ; un masque 0 n'est pas affiché. "
                "Niveau conseillé : groupe de niveaux le plus peuplé des quêtes dont la zone (qx[10]) est la zone ou une sous-zone fille, "
                "en coupant dès qu'un écart de plus de 3 niveaux apparaît ; à défaut, niveaux des PNJ spawnés sur la carte (spz). "
                "Les villes capitales n'affichent pas de plage (les quêtes de ville vont de 1 à 60 et ne forment pas un niveau conseillé). "
                "Capitale/hub : nœud de vol forever-db libellé « Ville, Zone » dont la ville est une capitale déjà identifiée dans l'atlas. "
                "Type : flags AreaTable (312 = ville, sinon zone). "
                "Complément CC-BY-SA (warcraft.wiki.gg/wiki/Classic_zones, recoupé avec forever-db) : "
                "la mention explicite « Contested » de la colonne PvP Status peut afficher « Contestée » si AreaTable n'a pas de masque 2/4 ; "
                "les Key Towns entre parenthèses (Darnassus, …) peuvent fournir une capitale ; "
                "une Key Town ou un nœud de vol présent dans forever-db peut fournir une localité principale (hub). "
                "Les descriptions des lieux sont des phrases factuelles reformulées (pas de copie de texte protégé). "
                "Lieux principaux : capitale associée, nœuds de vol, donjons dont l'aire parente est la zone, sous-zones filles du client "
                "(hors UNUSED / mers génériques). Description seulement si une source en fournit une (aucune ici : libellé et type uniquement). "
                "Liens uniquement vers des fiches déjà publiées. Tout contenu d'une autre extension est exclu."
            ),
            "en": (
                "Generated by pipeline/scripts/build_zones_meta.py (no hand-entered values). "
                "Faction from Forever client AreaTable factionGroupMask (2 Alliance, 4 Horde; 0 not shown). "
                "Recommended level is the densest quest-level cluster in the zone or its child areas (gap > 3 starts a new cluster); "
                "NPC spawn levels are used only when fewer than 3 usable quests exist. Capital cities omit a range. "
                "Capital/hub from taxi nodes labelled 'City, Zone'. Key places from child AreaTable rows, taxis and dungeons. "
                "No other-expansion content."
            ),
        },
        "monde": {
            "fr": {"label": "Monde", "href": "/fr/guides/atlas-mondial/"},
            "en": {"label": "World", "href": "/en/guides/world-atlas/"},
        },
        "slugs": slug_index,
        "zones": zones_out,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def loc_lookup_by_name(en_name: str, loc_fr: dict, area: dict) -> str | None:
    target = en_name.lower().replace("the ", "", 1).strip()
    for k, v in area.items():
        rec_n = v[0].lower().replace("the ", "", 1).strip()
        if rec_n == target:
            return loc_fr.get(str(k)) or v[0]
    return None


def left_if(capital, en):
    return capital["name"]["en"]


def coverage(payload: dict) -> None:
    zs = payload["zones"]
    n = len(zs)
    def has(field):
        return sum(1 for z in zs.values() if field in z)
    print(f"zones {n}")
    for f in ("faction", "level_min", "capital", "hub", "type", "key_places", "continent"):
        print(f"  {f}: {has(f)}/{n}")
    # sample
    for zid in ("durotar", "foret-d-elwynn", "mulgore", "les-tarides", "mont-hyjal", "shen-dralas", "ile-de-zephras", "orgrimmar"):
        z = zs.get(zid)
        if not z:
            print("MISSING", zid)
            continue
        lvl = f"{z.get('level_min')}-{z.get('level_max')}" if "level_min" in z else "—"
        fac = (z.get("faction") or {}).get("fr", "—")
        cap = (z.get("capital") or {}).get("fr", "—")
        typ = (z.get("type") or {}).get("fr", "—")
        kp = z.get("key_places") or []
        p1 = [p["fr"] for p in kp if p.get("priority") == 1][:8]
        print(f"  {zid:22} fac={fac:9} lvl={lvl:7} cap={cap:12} typ={typ:6} lieux1={p1}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--wiki", type=Path, default=ROOT / "wiki")
    ap.add_argument("--out", type=Path, default=ROOT / "wiki/data/zones-meta.json")
    args = ap.parse_args()
    if not args.db.exists():
        raise SystemExit(f"forever-db not found: {args.db}")
    payload = build(args.db, args.wiki, args.out)
    coverage(payload)
    print("wrote", args.out, "bytes", args.out.stat().st_size)


if __name__ == "__main__":
    main()

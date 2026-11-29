#!/usr/bin/env python3
"""Publish Butin/Obtention sheets + sharded loot JSON from the loot SQLite store."""
from __future__ import annotations

import html as htmllib
import json, re, sqlite3, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
INTERNAL = ROOT / "pipeline/data/internal/loot"
DB = Path("/workspace/loot-caches/forever-loot.sqlite")
CONV = Path("/workspace/loot-caches/questiedb/conversion.json")
RUNTIME = ROOT / "pipeline/data/entries-runtime-v43e.json"
TOKEN = "491e04"
RANK = {
    0: ("creature", "Créature", "Creature"),
    1: ("elite", "Élite", "Elite"),
    2: ("rare-elite", "Élite rare", "Rare elite"),
    3: ("boss", "Boss", "Boss"),
    4: ("rare", "Rare", "Rare"),
}

def slugify(value: str, suffix: str = "") -> str:
    s = str(value or "").lower()
    trans = str.maketrans("àáâäèéêëìíîïòóôöùúûüçñ’'", "aaaaeeeeiiiioooouuuucn--")
    s = s.translate(trans)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if suffix:
        s = f"{s}-{suffix}" if s else str(suffix)
    parts = [p for p in (s or "entry").split("-") if p][:13]
    return "-".join(parts)[:80].strip("-") or "entry"

def esc(s):
    return htmllib.escape(str(s or ""), quote=True)

def load_zone_maps():
    runtime = json.loads(RUNTIME.read_text(encoding="utf-8"))
    idx = json.loads((WIKI / "search-index.json").read_text(encoding="utf-8"))
    urls = {e["id"]: e.get("url") or {} for e in idx.get("entries") or []}
    zones, instances = {}, {}
    def paths(entry, cat_fr, cat_en):
        fr_title = entry["title"].get("fr") or entry["title"].get("en")
        en_title = entry["title"].get("en") or entry["title"].get("fr")
        u = urls.get(entry["id"]) or {}
        fr = u.get("fr") or f"fr/{cat_fr}/{slugify(fr_title)}/"
        en = u.get("en") or f"en/{cat_en}/{slugify(en_title)}/"
        return {"id": entry["id"], "title": entry["title"], "fr": fr, "en": en}
    for e in runtime:
        if e.get("category") == "zones":
            zones[e["title"]["en"].lower()] = paths(e, "zones", "zones")
        elif e.get("category") == "instances":
            instances[e["title"]["en"].lower()] = paths(e, "donjons-raids", "dungeons-raids")
    area_to_ui, ui_to_en = {}, {}
    if CONV.is_file():
        geom = json.loads(CONV.read_text())["geometry"]
        for t in geom.get("transforms") or []:
            if t.get("area_id") is not None:
                area_to_ui[int(t["area_id"])] = t.get("ui_map_id")
                ui_to_en[t.get("ui_map_id")] = (t.get("target_name") or t.get("source_name") or "").lower()
    # pin index
    pins = defaultdict(list)
    carte = WIKI / "assets/carte"
    if carte.is_dir():
        for d in carte.iterdir():
            fp = d / "donnees.json"
            if not fp.is_file():
                continue
            data = json.loads(fp.read_text(encoding="utf-8"))
            for p in data.get("pins") or []:
                if p.get("k") == "npc" and p.get("id") is not None:
                    pins[int(p["id"])].append({"map": d.name, "x": p.get("x"), "y": p.get("y")})
    return zones, instances, area_to_ui, ui_to_en, pins

def existing_slugs():
    """Collide only with pre-existing encyclopedia folders (git HEAD), not our generated sheets."""
    import subprocess
    out = {"creatures": set(), "items": set(), "objets": set()}
    raw = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "0bd5ea80",
         "wiki/en/creatures", "wiki/fr/creatures", "wiki/en/items", "wiki/fr/objets"],
        cwd=str(ROOT), text=True)
    for line in raw.splitlines():
        parts = Path(line).parts  # wiki / lang / folder / slug / ...
        if len(parts) >= 4:
            out.setdefault(parts[2], set()).add(parts[3])
    return out

def pick_zone(area_id, zones, area_to_ui, ui_to_en):
    if not area_id:
        return None
    ui = area_to_ui.get(int(area_id))
    name = ui_to_en.get(ui) if ui else None
    if not name:
        return None
    z = zones.get(name)
    if z:
        z = dict(z)
        z["ui"] = ui
        return z
    return None

def match_instance(key, name, instances):
    if not key and not name:
        return None
    keys = []
    if name:
        keys.append(name.lower())
    if key:
        spaced = re.sub(r"([a-z])([A-Z])", r"\1 \2", key).replace("_", " ").strip().lower()
        keys.append(spaced)
        keys.append(key.lower())
    for k in keys:
        if k in instances:
            return instances[k]
        for title, inst in instances.items():
            if k == title or k in title or title in k:
                return inst
    return None

HEADER = '''<!doctype html>
<html lang="{lang}" data-theme="wow"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0d1118">
<link rel="icon" href="{pfx}assets/favicon.svg" type="image/svg+xml">
<title>{title} — Wowkipedia</title>
{desc}
<link rel="alternate" hreflang="{other}" href="{pfx}{alt}">
<link rel="canonical" href="{pfx}{url}">
<link rel="stylesheet" href="{pfx}v2.css?v=42c">
<link rel="stylesheet" href="{pfx}theme-wow.css">
<link rel="stylesheet" href="{pfx}wk-design.css?v={token}">
<link rel="stylesheet" href="{pfx}wk-loot.css?v={token}">
<script src="{pfx}theme.js"></script>
<link rel="modulepreload" href="{pfx}wk-header.js?v={token}">
</head><body class="v2 v39">
<a href="#main-content" class="skip-link">{skip}</a>
<header class="wk-header v2-header v39-header" data-wk-header data-lang="{lang}">
<div class="wk-heroes" aria-hidden="true"><picture class="wk-hero wk-hero-dwarf"><source media="(min-width:700px)" type="image/avif" srcset="{pfx}assets/header-dwarf-480.avif 480w, {pfx}assets/header-dwarf-800.avif 800w" sizes="(min-width:1221px) 320px, 240px"><source media="(min-width:700px)" type="image/webp" srcset="{pfx}assets/header-dwarf-480.webp 480w, {pfx}assets/header-dwarf-800.webp 800w" sizes="(min-width:1221px) 320px, 240px"><img class="wk-hero-img" src="{pfx}assets/header-dwarf-80.webp" width="80" height="86" alt="" decoding="async" fetchpriority="low"></picture><picture class="wk-hero wk-hero-tauren"><source media="(min-width:700px)" type="image/avif" srcset="{pfx}assets/header-tauren-480.avif 480w, {pfx}assets/header-tauren-800.avif 800w" sizes="(min-width:1221px) 320px, 240px"><source media="(min-width:700px)" type="image/webp" srcset="{pfx}assets/header-tauren-480.webp 480w, {pfx}assets/header-tauren-800.webp 800w" sizes="(min-width:1221px) 320px, 240px"><img class="wk-hero-img" src="{pfx}assets/header-tauren-80.webp" width="80" height="86" alt="" decoding="async" fetchpriority="low"></picture></div>
<div class="wk-bar">
<a class="wk-brand v24-brand" href="{pfx}{lang}/"><span class="v2-brandtext"><span class="wk-wordmark">Wowkipedia</span><span class="wk-subtitle">{subtitle}</span></span><span class="visually-hidden"> — {home}</span></a>
<a class="wk-search-open v39-search" href="{pfx}{lang}/wiki/" data-wk-search-open aria-keyshortcuts="/" title="{search_title}"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg><span class="v39-search-ph" aria-hidden="true">{search_ph}</span><kbd class="v39-kbd" aria-hidden="true">/</kbd><span class="visually-hidden">{search_vis}</span></a>
<div class="wk-tools">
<a class="wk-lang" href="{pfx}{alt}" hreflang="{other}" lang="{other}"><span class="v39-seg" aria-hidden="true">{lang_seg}</span><span class="visually-hidden">{lang_vis}</span></a>
</div></div>
</header>
<main id="main-content" tabindex="-1"><div class="v2-wrap">
<nav class="v2-crumbs" aria-label="{crumb_aria}"><ol>
<li><a href="{pfx}{lang}/">{home}</a></li>
<li><a href="{pfx}{cat_url}">{cat_label}</a></li>
<li><span aria-current="page">{crumb}</span></li>
</ol></nav>
'''

FOOTER = '''</div></main>
<footer class="v2-footer"><div class="v2-footer-inner">
<div class="v2-footer-brand"><p><strong>Wowkipedia</strong></p></div>
<nav class="v2-footer-nav" aria-label="{footer_aria}"><ul>
<li><a href="{pfx}{lang}/wiki/">{wiki}</a></li>
</ul></nav>
</div>
<p class="independence">Site indépendant et non officiel de Blizzard Entertainment. Independent, unofficial site, not affiliated with Blizzard Entertainment.</p>
</footer>
<script type="module" src="{pfx}wk-header.js?v={token}"></script>
<script type="module" src="{pfx}wk-loot.mjs?v={token}"></script>
</body></html>
'''

I18N = {
    "fr": dict(skip="Aller au contenu", subtitle="L'encyclopédie de World of Warcraft : Forever",
               home="Accueil", search_title="Rechercher (touche /)", search_ph="Rechercher une zone, un objet…",
               search_vis="Rechercher dans le wiki", lang_seg="<span>FR</span><b>EN</b>", lang_vis="Read in English",
               crumb_aria="Fil d’Ariane", footer_aria="Pied de page", wiki="Tout le wiki",
               creatures="Créatures", items="Objets", cat_c="fr/creatures/", cat_i="fr/objets/",
               level="Niveau", zone="Zone", instance="Donjon / raid", map="Carte", type="Type"),
    "en": dict(skip="Skip to content", subtitle="The encyclopedia of World of Warcraft: Forever",
               home="Home", search_title="Search (/ key)", search_ph="Search a zone, an item…",
               search_vis="Search the wiki", lang_seg="<b>FR</b><span>EN</span>", lang_vis="Lire en français",
               crumb_aria="Breadcrumb", footer_aria="Footer", wiki="The whole wiki",
               creatures="Creatures", items="Items", cat_c="en/creatures/", cat_i="en/items/",
               level="Level", zone="Zone", instance="Dungeon / raid", map="Map", type="Type"),
}

def write_html(path: Path, body: str, *, lang, title, desc, url, alt, crumb, kind):
    pfx = "../../../"
    other = "en" if lang == "fr" else "fr"
    i18n = I18N[lang]
    cat_url = i18n["cat_c"] if kind == "creature" else i18n["cat_i"]
    cat_label = i18n["creatures"] if kind == "creature" else i18n["items"]
    display = title or crumb
    desc_tag = f'<meta name="description" content="{esc(desc)}">' if desc else ""
    lang_seg = i18n["lang_seg"]
    if lang == "fr":
        lang_seg = "<b>FR</b><span>EN</span>"
    else:
        lang_seg = "<span>FR</span><b>EN</b>"
    head = HEADER.format(
        lang=lang, pfx=pfx, title=esc(display), desc=desc_tag, other=other, alt=alt, url=url,
        token=TOKEN, skip=i18n["skip"], subtitle=i18n["subtitle"], home=i18n["home"],
        search_title=i18n["search_title"], search_ph=i18n["search_ph"], search_vis=i18n["search_vis"],
        lang_seg=lang_seg, lang_vis=i18n["lang_vis"], crumb_aria=i18n["crumb_aria"],
        cat_url=cat_url, cat_label=cat_label, crumb=esc(crumb or display),
    )
    foot = FOOTER.format(pfx=pfx, token=TOKEN, footer_aria=i18n["footer_aria"], lang=lang, wiki=i18n["wiki"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + body + foot, encoding="utf-8")

def compact_rate(rate_json):
    if not rate_json:
        return None
    try:
        return json.loads(rate_json)
    except json.JSONDecodeError:
        return None

Q_LABEL = {0: ("Médiocre", "Poor"), 1: ("Commun", "Common"), 2: ("Inhabituel", "Uncommon"),
           3: ("Rare", "Rare"), 4: ("Épique", "Epic"), 5: ("Légendaire", "Legendary")}
ITEM_CLASS = {0: ("Consommable", "Consumable"), 1: ("Conteneur", "Container"), 2: ("Arme", "Weapon"),
              4: ("Armure", "Armor"), 5: ("Réactif", "Reagent"), 6: ("Projectile", "Projectile"),
              7: ("Artisanat", "Trade goods"), 9: ("Recette", "Recipe"), 11: ("Carquois", "Quiver"),
              12: ("Quête", "Quest"), 13: ("Clé", "Key"), 15: ("Divers", "Miscellaneous")}
INV = {1: ("Tête", "Head"), 2: ("Cou", "Neck"), 3: ("Épaules", "Shoulder"), 4: ("Chemise", "Shirt"),
       5: ("Torse", "Chest"), 6: ("Taille", "Waist"), 7: ("Jambes", "Legs"), 8: ("Pieds", "Feet"),
       9: ("Poignets", "Wrist"), 10: ("Mains", "Hands"), 11: ("Doigt", "Finger"), 12: ("Bijou", "Trinket"),
       13: ("Une main", "One-hand"), 14: ("Bouclier", "Shield"), 15: ("À distance", "Ranged"),
       16: ("Dos", "Back"), 17: ("Deux mains", "Two-hand"), 18: ("Sac", "Bag"), 19: ("Tabard", "Tabard"),
       21: ("Main droite", "Main hand"), 22: ("Main gauche", "Off hand"), 23: ("Tenu en main gauche", "Held in off hand"),
       25: ("Arme de jet", "Thrown"), 26: ("À distance", "Ranged"), 28: ("Relique", "Relic")}
WEAPON_SUB = {0: ("Hache", "Axe"), 1: ("Hache à deux mains", "Two-handed axe"), 2: ("Arc", "Bow"),
              3: ("Arme à feu", "Gun"), 4: ("Masse", "Mace"), 5: ("Masse à deux mains", "Two-handed mace"),
              6: ("Arme d'hast", "Polearm"), 7: ("Épée", "Sword"), 8: ("Épée à deux mains", "Two-handed sword"),
              10: ("Bâton", "Staff"), 13: ("Arme de pugilat", "Fist weapon"), 15: ("Dague", "Dagger"),
              16: ("Arme de jet", "Thrown"), 18: ("Arbalète", "Crossbow"), 19: ("Baguette", "Wand"),
              20: ("Canne à pêche", "Fishing pole")}
ARMOR_SUB = {0: ("Divers", "Miscellaneous"), 1: ("Tissu", "Cloth"), 2: ("Cuir", "Leather"),
             3: ("Mailles", "Mail"), 4: ("Plaques", "Plate"), 6: ("Bouclier", "Shield")}
STAT_NAME = {3: ("Agilité", "Agility"), 4: ("Force", "Strength"), 5: ("Intelligence", "Intellect"),
             6: ("Esprit", "Spirit"), 7: ("Endurance", "Stamina"), 0: ("Mana", "Mana"), 1: ("Vie", "Health")}


def item_type_labels(st):
    if not st:
        return "", ""
    cls, sub, inv = st.get("class"), st.get("subclass"), st.get("inv")
    fr, en = [], []
    if cls in ITEM_CLASS:
        fr.append(ITEM_CLASS[cls][0]); en.append(ITEM_CLASS[cls][1])
    if cls == 2 and sub in WEAPON_SUB:
        fr.append(WEAPON_SUB[sub][0]); en.append(WEAPON_SUB[sub][1])
    elif cls == 4 and sub in ARMOR_SUB:
        fr.append(ARMOR_SUB[sub][0]); en.append(ARMOR_SUB[sub][1])
    if inv in INV:
        fr.append(INV[inv][0]); en.append(INV[inv][1])
    return " · ".join(fr), " · ".join(en)


def item_stats_summary(st, lang):
    if not st:
        return ""
    bits = []
    dmin, dmax = st.get("dmgMin"), st.get("dmgMax")
    if dmin and dmax:
        bits.append(f"{int(dmin)}–{int(dmax)} " + ("dégâts" if lang == "fr" else "damage"))
    delay = st.get("delay")
    if delay:
        bits.append(f"{delay/1000:.1f} s")
    if st.get("armor"):
        bits.append(f"{st['armor']} " + ("armure" if lang == "fr" else "armor"))
    for s in st.get("stats") or []:
        names = STAT_NAME.get(s.get("type"))
        if names and s.get("value"):
            bits.append(f"+{s['value']} {names[0 if lang=='fr' else 1]}")
    return " · ".join(bits)


def glance_row(icon, lab_fr, lab_en, val_fr, val_en, href_fr=None, href_en=None, rarity=None):
    if not (val_fr or val_en):
        return None
    rec = {"icon": icon, "labelFr": lab_fr, "labelEn": lab_en,
           "valueFr": val_fr or val_en, "valueEn": val_en or val_fr}
    if href_fr:
        rec["hrefFr"] = href_fr
    if href_en:
        rec["hrefEn"] = href_en
    if rarity is not None:
        rec["rarity"] = rarity
    return rec


def map_payload(ui, pin_id, pin_count):
    folder = WIKI / "assets/carte" / str(ui)
    if not folder.is_dir():
        return None
    tiles = sorted(p.name for p in folder.glob("r*-c*.webp"))
    if not tiles:
        return None
    return {"ui": str(ui), "pinId": str(pin_id), "pinCount": pin_count, "tiles": tiles}


def main():
    if not DB.is_file():
        sys.exit(f"missing {DB}")
    item_stats = {}
    stats_path = Path("/workspace/loot-caches/item-stats.json")
    if stats_path.is_file():
        raw = json.loads(stats_path.read_text(encoding="utf-8"))
        item_stats = {int(k): v for k, v in raw.items()}

    zones, instances, area_to_ui, ui_to_en, pins = load_zone_maps()
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    sources = [dict(r) for r in conn.execute("select * from sources where source_type='creature'")]
    # world rank-1 elites that have a map pin
    pinned_rank1 = {int(s["source_id"]) for s in sources if s["rank"] == 1 and s["source_id"].isdigit() and int(s["source_id"]) in pins}
    publish_npcs = []
    for s in sources:
        sid = s["source_id"]
        inst = s.get("instance_key")
        rank = int(s["rank"] or 0)
        keep = bool(inst) or rank in (2, 3, 4) or (rank == 1 and sid.isdigit() and int(sid) in pinned_rank1)
        if keep:
            publish_npcs.append(s)
    pub_ids = {s["source_id"] for s in publish_npcs}
    print("publish npcs", len(publish_npcs), "of which pinned rank1", len(pinned_rank1), flush=True)

    # item source counts (all creatures)
    item_counts = {iid: n for iid, n in conn.execute(
        "select item_id, count(distinct source_id) from relations where source_type='creature' group by item_id")}
    # atlas items: items dropped by a source that has instance_key
    atlas_items = {r[0] for r in conn.execute(
        """select distinct r.item_id from relations r
           join sources s using(source_type, source_id)
           where s.instance_key is not null and s.instance_key != ''""")}
    # actually that's too broad (trash on bosses). Use AtlasLoot cache.
    import importlib.util
    spec = importlib.util.spec_from_file_location("imp", str(ROOT / "pipeline/scripts/import-forever-loot.py"))
    imp = importlib.util.module_from_spec(spec); spec.loader.exec_module(imp)
    bosses = imp.load_atlasloot()
    al_items = {it for b in bosses if str(b["npc"]) in pub_ids for it in b["items"]}
    boss_by_npc = {str(b["npc"]): b for b in bosses}

    rels_by_src = defaultdict(list)
    rels_by_item = defaultdict(list)
    q = """select * from relations where source_type='creature' and source_id in ({})""".format(
        ",".join("?" * len(pub_ids)))
    for r in conn.execute(q, tuple(pub_ids)):
        row = dict(r)
        rels_by_src[row["source_id"]].append(row)
        rels_by_item[row["item_id"]].append(row)

    item_meta = {}
    for iid, rows in rels_by_item.items():
        name_fr = next((x["name_fr"] for x in rows if x["name_fr"]), "")
        name_en = next((x["name_en"] for x in rows if x["name_en"]), "")
        rarity = next((x["rarity"] for x in rows if x["rarity"] is not None), None)
        item_meta[iid] = {"fr": name_fr, "en": name_en, "rarity": rarity}

    publish_items = set()
    for iid, meta in item_meta.items():
        rar = meta["rarity"]
        n = item_counts.get(iid, 99)
        # Green+ world-drop pool items are listed on Butin tables but do not get
        # a standalone sheet unless they are AtlasLoot, creature-specific, or rare (few sources).
        is_specific = any(not row.get("via_ref") for row in rels_by_item[iid] if str(row["source_id"]) in pub_ids)
        notable = iid in al_items or n <= 3 or (is_specific and rar is not None and rar >= 2)
        if notable and (meta["en"] or meta["fr"]):
            publish_items.add(iid)
    print("publish items", len(publish_items), "atlas", len(al_items & publish_items), flush=True)

    # slugs
    exist = existing_slugs()
    npc_slug = {}
    for s in publish_npcs:
        name = s["name_en"] or f"npc-{s['source_id']}"
        sl = slugify(name, s["source_id"])
        # if a pre-existing encyclopedia folder uses this slug, suffix with id- to avoid clobber
        if sl in exist.get("creatures", set()) and not sl.endswith("-" + s["source_id"]):
            sl = slugify(name, s["source_id"]) if sl.endswith("-" + s["source_id"]) else slugify(name, s["source_id"])
            # bare-name collision (onyxia): keep id suffix already present in slugify(name, id)
            if sl in exist.get("creatures", set()):
                sl = slugify("npc", s["source_id"])
        npc_slug[s["source_id"]] = sl
    item_slug = {}
    for iid in publish_items:
        name = item_meta[iid]["en"] or item_meta[iid]["fr"] or f"item-{iid}"
        sl = slugify(name, str(iid))
        if (sl in exist.get("items", set()) or sl in exist.get("objets", set())) and not sl.endswith("-" + str(iid)):
            sl = slugify("item", str(iid))
        item_slug[iid] = sl

    def npc_href(lang, sid):
        sl = npc_slug.get(str(sid))
        if not sl:
            return None
        folder = "creatures"
        return f"{lang}/{folder}/{sl}/"

    def item_href(lang, iid):
        sl = item_slug.get(int(iid))
        if not sl:
            return None
        folder = "objets" if lang == "fr" else "items"
        return f"{lang}/{folder}/{sl}/"

    # write shards: one file per source (grouped under instance/zone) and per published item
    loot_root = WIKI / "assets/loot"
    if loot_root.exists():
        import shutil
        shutil.rmtree(loot_root)
    (loot_root / "zones").mkdir(parents=True)
    (loot_root / "instances").mkdir(parents=True)
    (loot_root / "items").mkdir(parents=True)
    (loot_root / "world").mkdir(parents=True)

    def enrich_source_rows(sid, src, rows):
        out = []
        for row in rows:
            iid = row["item_id"]
            rate = compact_rate(row["rate_json"])
            name = {}
            if row["name_fr"]:
                name["fr"] = row["name_fr"]
            if row["name_en"]:
                name["en"] = row["name_en"]
            rec = {
                "itemId": iid, "sourceId": sid, "sourceType": "creature",
                "name": name, "rarity": row["rarity"],
                "qtyMin": row["qty_min"], "qtyMax": row["qty_max"],
                "methods": [m for m in (row["methods"] or "").split(",") if m],
                "rate": rate,
                "viaRef": bool(row.get("via_ref")),
                "pool": "world" if row.get("via_ref") else "specific",
            }
            if iid in item_slug:
                rec["itemHrefFr"] = item_href("fr", iid)
                rec["itemHrefEn"] = item_href("en", iid)
            out.append(rec)
        return out

    source_file = {}
    for s in publish_npcs:
        sid = s["source_id"]
        rows = enrich_source_rows(sid, s, rels_by_src.get(sid) or [])
        inst = s.get("instance_key") or (boss_by_npc.get(sid) or {}).get("instance_key")
        zone = s.get("zone_id")
        payload = {f"creature:{sid}": rows}
        if inst:
            rel = f"assets/loot/instances/{slugify(inst)}/{sid}.json"
        elif zone:
            rel = f"assets/loot/zones/{zone}/{sid}.json"
        else:
            rel = f"assets/loot/world/{sid}.json"
        path = WIKI / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
        source_file[f"creature:{sid}"] = rel

    item_file = {}
    for iid in publish_items:
        recs = []
        for row in rels_by_item[iid]:
            sid = row["source_id"]
            if sid not in pub_ids:
                continue
            src = next((s for s in publish_npcs if s["source_id"] == sid), None) or {}
            rate = compact_rate(row["rate_json"])
            rec = {
                "itemId": iid, "sourceId": sid, "sourceType": "creature",
                "sourceNameEn": src.get("name_en") or sid,
                "sourceName": {"en": src.get("name_en") or sid},
                "rarity": row["rarity"],
                "qtyMin": row["qty_min"], "qtyMax": row["qty_max"],
                "methods": [m for m in (row["methods"] or "").split(",") if m],
                "rate": rate,
                "viaRef": bool(row.get("via_ref")),
                "pool": "world" if row.get("via_ref") else "specific",
                "sourceHrefFr": npc_href("fr", sid),
                "sourceHrefEn": npc_href("en", sid),
            }
            z = pick_zone(src.get("zone_id"), zones, area_to_ui, ui_to_en)
            if z:
                rec["zoneName"] = z["title"]
                rec["zoneHrefFr"] = z["fr"]
                rec["zoneHrefEn"] = z["en"]
            recs.append(rec)
        rel = f"assets/loot/items/{iid}.json"
        (WIKI / rel).write_text(json.dumps({str(iid): recs}, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
        item_file[iid] = rel

    stats = json.loads(conn.execute("select v from stats where k='report'").fetchone()[0])
    manifest = {
        "version": 1, "sharded": True, "stats": stats,
        "publishedNpcs": len(publish_npcs), "publishedItems": len(publish_items),
        "sourceFiles": source_file,
        "itemFiles": {str(k): v for k, v in item_file.items()},
    }
    (WIKI / "loot-index.json").write_text(json.dumps({"version": 1, "sharded": True, "stats": stats,
        "publishedNpcs": len(publish_npcs), "publishedItems": len(publish_items), "relations": []}, ensure_ascii=False)+"\n")
    (loot_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":"))+"\n")
    (INTERNAL / "published.json").write_text(json.dumps({
        "npcs": {s["source_id"]: npc_slug[s["source_id"]] for s in publish_npcs},
        "items": {str(i): item_slug[i] for i in publish_items},
    }, ensure_ascii=False)+"\n")

    # --- payloads for official chrome (generate-loot-pages.mjs) ---
    created = {"npc_fr": 0, "npc_en": 0, "item_fr": 0, "item_en": 0, "empty_skipped": 0}
    search_entries = []
    payloads = []

    for s in publish_npcs:
        sid = s["source_id"]
        rows = rels_by_src.get(sid) or []
        if not rows:
            created["empty_skipped"] += 1
            continue
        name_en = s["name_en"] or f"NPC {sid}"
        name_fr = ""
        display_fr = name_fr or name_en
        sl = npc_slug[sid]
        url_fr, url_en = f"fr/creatures/{sl}/", f"en/creatures/{sl}/"
        rank = int(s["rank"] or 0)
        typ_fr, typ_en = RANK.get(rank, RANK[0])[1], RANK.get(rank, RANK[0])[2]
        if sid in boss_by_npc:
            typ_fr, typ_en = ("Boss de raid" if boss_by_npc[sid]["kind"] == "raid" else "Boss de donjon",
                              "Raid boss" if boss_by_npc[sid]["kind"] == "raid" else "Dungeon boss")
        z = pick_zone(s.get("zone_id"), zones, area_to_ui, ui_to_en)
        inst = match_instance(s.get("instance_key") or (boss_by_npc.get(sid) or {}).get("instance_key"),
                              (boss_by_npc.get(sid) or {}).get("name"), instances)
        loot_file = source_file.get(f"creature:{sid}")
        pin_list = pins.get(int(sid)) if sid.isdigit() else []
        glance = []
        glance.append(glance_row("type", "Type", "Type", typ_fr, typ_en))
        glance.append(glance_row("rank", "Rang", "Rank", typ_fr, typ_en))
        mn, mx = s.get("min_level"), s.get("max_level")
        if mn or mx:
            if mn and mx and int(mn) != int(mx):
                lvl = f"{int(mn)}–{int(mx)}"
            else:
                lvl = str(int(mn or mx))
            glance.append(glance_row("level", "Niveau", "Level", lvl, lvl))
        if inst:
            glance.append(glance_row("instance", "Donjon / raid", "Dungeon / raid",
                                     inst["title"].get("fr") or inst["title"]["en"], inst["title"].get("en") or inst["title"]["fr"],
                                     inst["fr"], inst["en"]))
        if z:
            glance.append(glance_row("zone", "Zone", "Zone",
                                     z["title"].get("fr") or z["title"]["en"], z["title"]["en"],
                                     z["fr"], z["en"]))
        glance = [g for g in glance if g]
        # de-dup type/rank if identical
        seen=set(); uniq=[]
        for g in glance:
            key=(g["labelFr"], g["valueFr"])
            if key in seen: continue
            seen.add(key); uniq.append(g)
        glance = uniq
        mapinfo = None
        if pin_list and z and z.get("ui"):
            mapinfo = map_payload(z["ui"], sid, len(pin_list))
        desc_fr = typ_fr
        desc_en = typ_en
        if z:
            desc_en = f"{typ_en} — {z['title']['en']}"
            desc_fr = f"{typ_fr} — {z['title'].get('fr') or z['title']['en']}"
        chips_fr = [typ_fr]
        chips_en = [typ_en]
        payloads.append({
            "kind": "creature", "entryId": f"forever-npc-{sid}", "cat": "creatures",
            "lootKey": f"creature:{sid}", "lootFile": loot_file,
            "title": {"en": name_en, "fr": display_fr},
            "urls": {"fr": url_fr, "en": url_en},
            "desc": {"fr": desc_fr, "en": desc_en},
            "chipsFr": chips_fr, "chipsEn": chips_en,
            "glance": glance, "map": mapinfo,
            "zoneTitle": z["title"] if z else None,
        })
        created["npc_fr"] += 1
        created["npc_en"] += 1
        search_entries.append({
            "id": f"forever-npc-{sid}",
            "status": "published",
            "publicationValidated": True,
            "category": "creatures",
            "subcategory": RANK.get(rank, RANK[0])[0],
            "title": {"en": name_en, **({"fr": name_fr} if name_fr else {"fr": name_en})},
            "description": {"en": desc_en, "fr": desc_fr},
            "url": {"fr": url_fr, "en": url_en},
            "searchText": " ".join(x for x in [name_en, name_fr, typ_en, typ_fr, sid] if x),
            "hasArticle": True,
            "thumb": "assets/art-creatures-640.webp",
            "typeLabel": {"fr": typ_fr, "en": typ_en},
        })

    for iid in sorted(publish_items):
        meta = item_meta[iid]
        name_en, name_fr = meta["en"], meta["fr"]
        display_fr = name_fr or name_en
        sl = item_slug[iid]
        url_fr, url_en = f"fr/objets/{sl}/", f"en/items/{sl}/"
        loot_file = item_file[iid]
        st = item_stats.get(int(iid)) or {}
        rarity = meta["rarity"] if meta["rarity"] is not None else st.get("quality")
        typ_fr, typ_en = item_type_labels(st)
        if not typ_fr:
            typ_fr, typ_en = "Objet", "Item"
        glance = []
        if rarity is not None and rarity in Q_LABEL:
            glance.append(glance_row("rarity", "Rareté", "Rarity", Q_LABEL[rarity][0], Q_LABEL[rarity][1], rarity=rarity))
        glance.append(glance_row("slot", "Type", "Type", typ_fr, typ_en))
        if st.get("ilvl"):
            glance.append(glance_row("ilvl", "Niveau d'objet", "Item level", str(st["ilvl"]), str(st["ilvl"])))
        if st.get("req"):
            glance.append(glance_row("level", "Niveau requis", "Required level", str(st["req"]), str(st["req"])))
        sum_fr, sum_en = item_stats_summary(st, "fr"), item_stats_summary(st, "en")
        glance.append(glance_row("stats", "Caractéristiques", "Stats", sum_fr, sum_en))
        glance = [g for g in glance if g]
        desc_fr = typ_fr
        desc_en = typ_en
        chips_fr = [x for x in [Q_LABEL.get(rarity, (None, None))[0], typ_fr.split(" · ")[0] if typ_fr else None] if x]
        chips_en = [x for x in [Q_LABEL.get(rarity, (None, None))[1], typ_en.split(" · ")[0] if typ_en else None] if x]
        payloads.append({
            "kind": "item", "entryId": f"forever-item-{iid}", "cat": "items",
            "lootKey": str(iid), "lootFile": loot_file, "rarity": rarity,
            "title": {"en": name_en, "fr": display_fr},
            "urls": {"fr": url_fr, "en": url_en},
            "desc": {"fr": desc_fr, "en": desc_en},
            "chipsFr": chips_fr, "chipsEn": chips_en,
            "glance": glance, "map": None,
        })
        created["item_fr"] += 1
        created["item_en"] += 1
        search_entries.append({
            "id": f"forever-item-{iid}",
            "status": "published",
            "publicationValidated": True,
            "category": "items",
            "subcategory": "loot",
            "title": {"en": name_en, "fr": name_fr or name_en},
            "description": {"en": desc_en, "fr": desc_fr if name_fr else typ_fr},
            "url": {"fr": url_fr, "en": url_en},
            "searchText": " ".join(x for x in [name_en, name_fr, typ_en, typ_fr, str(iid)] if x),
            "hasArticle": True,
            "thumb": "assets/art-items-640.webp",
            "typeLabel": {"fr": typ_fr, "en": typ_en},
        })

    (INTERNAL / "sheet-payloads.json").write_text(json.dumps(payloads, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
    import subprocess
    r = subprocess.run(["node", str(ROOT / "pipeline/scripts/generate-loot-pages.mjs")], cwd=str(ROOT))
    if r.returncode != 0:
        sys.exit("generate-loot-pages.mjs failed")

    # merge search index
    idx_path = WIKI / "search-index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    old = [e for e in idx["entries"] if not str(e.get("id","")).startswith(("forever-npc-", "forever-item-"))]
    # keep previous elite entries replaced
    idx["entries"] = old + search_entries
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
    print("created", created, "search", len(idx["entries"]), "bytes", idx_path.stat().st_size, flush=True)

    # report
    (INTERNAL / "sheet-report.json").write_text(json.dumps({
        "created": created,
        "publishedNpcs": len(publish_npcs),
        "publishedItems": len(publish_items),
        "searchEntries": len(idx["entries"]),
        "searchBytes": idx_path.stat().st_size,
        "pinnedRank1": len(pinned_rank1),
    }, indent=2)+"\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Bind, query, and snapshot the local WGL training database into CCGS.

WGL (Desktop/WGL/Szkolenie) holds Oko function cards, a Fab/engine licence CSV,
AAA field prefixes, and a 20-plugin genre card. CCGS copies only the allowlisted
overlap into production/wgl-sync/ as English JSON. Off-allowlist names, Polish
prompts, PDFs, demos, and Engine/C++ source stay in WGL.

  python tools/wgl_bridge.py status
  python tools/wgl_bridge.py sync [--dry-run]
  python tools/wgl_bridge.py slots [--plugin EnhancedInput]
  python tools/wgl_bridge.py oko --plugin EnhancedInput [--limit 20]
  python tools/wgl_bridge.py license --plugin Niagara

Paths: WGL_SZKOLENIE or wgl.szkolenie in gitignored project.local.yaml.
Exit 0 ok; 2 usage; 3 NOT ASSESSED (no source and no snapshot, or off allowlist).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLOTS = Path(__file__).resolve().parent / "wgl_content_slots.json"
SYNC_REL = Path("production") / "wgl-sync"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skill_index  # noqa: E402

OKO_ALIASES = {
    "StateTreeModule": "StateTree",
    "GameplayBehaviorsModule": "GameplayBehaviors",
    "GameplayInteractionsModule": "GameplayInteractions",
    "GameplayBehaviorSmartObjectsModule": "GameplayBehaviorSmartObjects",
    "AnimationWarpingRuntime": "AnimationWarping",
    "AISupportModule": "AISupport",
}

WGL_GENRE_TO_CCGS = {
    "fps": "fps",
    "rpg": "rpg",
    "platformer": "platformer",
    "puzzle": "puzzle",
    "survival": "survival_horror",
    "tower-defense": None,
    "visual-novel": "narrative_adventure",
    "roguelike": "roguelike",
    "card": "card_deckbuilder",
}

AAA_FIELD_EN = {
    "nazwa": "name",
    "silnik": "engine",
    "opis": "description",
    "mapa_startowa": "game_default_map",
    "mapa_edytora": "editor_startup_map",
    "tryb_gry": "game_mode",
    "instancja_gry": "game_instance",
    "akcje_wejscia": "legacy_input_actions",
    "osie_wejscia": "legacy_input_axes",
    "akcje_enhanced": "enhanced_input_actions",
    "konteksty_wejscia": "enhanced_input_contexts",
    "interfejs": "ui",
    "blueprinty": "blueprints",
    "postac": "character",
    "animacja": "animation",
    "mesh": "static_mesh",
    "material": "material",
    "dzwiek": "audio",
    "efekt": "vfx",
    "tekstura": "texture",
    "tabele": "data_tables",
    "mapy": "maps",
    "pluginy": "plugins",
}


def yaml_block_value(text, block, key):
    blk = re.search(
        r"(?m)^%s:[ \t]*(?:#.*)?$\n((?:^(?:[ \t]+.*|[ \t]*)$\n?)*)" % re.escape(block),
        text,
    )
    if not blk:
        return None
    m = re.search(
        r"(?m)^  %s:[ ]*(?:'([^']*)'|\"([^\"]*)\"|([^#\s][^#]*?))[ ]*(?:#.*)?$" % re.escape(key),
        blk.group(1),
    )
    if not m:
        return None
    return next(g for g in m.groups() if g is not None).strip() or None


def szkolenie_root(kit=None):
    env = os.environ.get("WGL_SZKOLENIE")
    if env and Path(env).is_dir():
        return Path(env)
    kit = Path(kit) if kit else ROOT
    local = kit / "project.local.yaml"
    try:
        text = local.read_text(encoding="utf-8-sig")
    except OSError:
        return None
    raw = yaml_block_value(text, "wgl", "szkolenie")
    if raw and Path(raw).is_dir():
        return Path(raw)
    return None


def allowlist():
    cfg = str(ROOT / "project.yaml")
    names = set()
    for pin in ("5.7", "5.8"):
        names |= set(skill_index.engine_plugin_allowlist(cfg, pin))
    return names


def canon_plugin(name):
    return OKO_ALIASES.get(name, name)


def load_slots():
    return json.loads(SLOTS.read_text(encoding="utf-8"))


def sync_dir(kit=None):
    return Path(kit) / SYNC_REL if kit else ROOT / SYNC_REL


def dump_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def oko_path(root, plugin):
    for name in (plugin, canon_plugin(plugin)):
        p = Path(root) / "Oko" / (name + ".json")
        if p.is_file():
            return p
    for wgl_name, ccgs in OKO_ALIASES.items():
        if ccgs == plugin:
            p = Path(root) / "Oko" / (wgl_name + ".json")
            if p.is_file():
                return p
    return None


def transform_oko(raw, plugin):
    fns = raw.get("funkcje") or []
    rows = []
    for item in fns:
        rows.append({
            "n": item.get("nr"),
            "class": item.get("klasa"),
            "function": item.get("funkcja"),
            "header": item.get("plik"),
        })
    return {
        "schema": "ccgs.wgl-oko/1",
        "plugin": plugin,
        "function_count": raw.get("liczba_funkcji") or len(rows),
        "functions": rows,
        "source": "WGL Oko (identifiers only; Polish prompts not copied)",
    }


def oko_card(root, plugin):
    path = oko_path(root, plugin)
    if path is None:
        return None
    raw = load_json(path)
    if not raw:
        return None
    return transform_oko(raw, plugin)


def oko_summary(root, plugin, limit=20, kit=None):
    card = oko_card(root, plugin) if root else None
    if card is None:
        snap = sync_dir(kit) / "oko" / (plugin + ".json")
        card = load_json(snap)
    if card is None:
        return None
    fns = card.get("functions") or []
    shown = fns[: max(0, limit)]
    return {
        "plugin": card.get("plugin") or plugin,
        "schema": card.get("schema"),
        "function_count": card.get("function_count") or len(fns),
        "shown": len(shown),
        "functions": shown,
        "source": card.get("source") or "CCGS snapshot",
    }


def license_row(root, plugin, kit=None):
    if root:
        csv_path = Path(root) / "rejestr_wtyczek_ai.csv"
        if csv_path.is_file():
            with csv_path.open(encoding="utf-8-sig", newline="") as fh:
                reader = csv.DictReader(fh, delimiter=";")
                for row in reader:
                    if (row.get("nazwa") or "").strip() == plugin:
                        return {
                            "plugin": plugin,
                            "source": row.get("zrodlo"),
                            "licence": row.get("licencja"),
                            "ai_learn": row.get("ai_nauka"),
                            "checked": row.get("data_sprawdzenia"),
                        }
    snap = load_json(sync_dir(kit) / "licenses.json") or {}
    row = (snap.get("plugins") or {}).get(plugin)
    if row:
        return {"plugin": plugin, **row}
    return None


def load_licenses_from_csv(root, allowed):
    csv_path = Path(root) / "rejestr_wtyczek_ai.csv"
    out = {}
    if not csv_path.is_file():
        return out
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for row in reader:
            name = (row.get("nazwa") or "").strip()
            if name in allowed:
                out[name] = {
                    "source": row.get("zrodlo"),
                    "licence": row.get("licencja"),
                    "ai_learn": row.get("ai_nauka"),
                    "checked": row.get("data_sprawdzenia"),
                    "notes": row.get("uwagi") or "",
                }
    return out


def load_aaa_fields(root):
    path = Path(root) / "Szablon_AAA" / "indeks.json"
    raw = load_json(path)
    if not raw:
        return None
    fields = []
    for row in raw.get("wiersze") or []:
        pole = row.get("pole") or ""
        fields.append({
            "field": AAA_FIELD_EN.get(pole, pole),
            "wgl_field": pole,
            "file": row.get("plik"),
            "prefix": row.get("prefiks") or "",
        })
    return {
        "schema": "ccgs.wgl-aaa-fields/1",
        "rule": "Empty names stay empty. Do not invent assets.",
        "fields": fields,
    }


def load_genre_plugins(root, allowed):
    path = Path(root) / "SILNIKI_I_20_WTYCZEK.json"
    raw = load_json(path)
    if not raw:
        return None
    skipped = []
    genres = []
    for item in raw.get("gatunki") or []:
        wgl_id = item.get("gatunek")
        ccgs_id = WGL_GENRE_TO_CCGS.get(wgl_id)
        kept = []
        dropped = []
        for name in item.get("wtyczki") or []:
            mapped = canon_plugin(name)
            if mapped in allowed:
                kept.append(mapped)
            else:
                dropped.append(name)
                skipped.append(name)
        genres.append({
            "wgl_id": wgl_id,
            "ccgs_id": ccgs_id,
            "in_catalogue": bool(ccgs_id),
            "plugins": kept,
            "skipped_off_allowlist": dropped,
        })
    slots_from_wgl = {}
    for card in raw.get("wtyczki") or []:
        mapped = canon_plugin(card.get("nazwa") or "")
        if mapped in allowed:
            prefixes = card.get("prefiks") or []
            if isinstance(prefixes, str):
                prefixes = [prefixes]
            slot = card.get("slot") or ""
            if slot.startswith("Source/"):
                slot = "Source"
            if slot.startswith("Plugins"):
                slot = "Plugins"
            slots_from_wgl[mapped] = {"slot": slot, "prefixes": list(prefixes)}
    return {
        "schema": "ccgs.wgl-genre-plugins/1",
        "note": "Overlay only. CCGS genres.json and the 39-plugin allowlist stay source of truth. GameplayAbilities stays on the allowlist even if WGL leaves GAS off.",
        "genres": genres,
        "slots": slots_from_wgl,
        "skipped_off_allowlist": sorted(set(skipped)),
    }


def merge_slots(wgl_slots):
    data = load_slots()
    plugs = data.setdefault("plugins", {})
    changed = []
    for name, row in (wgl_slots or {}).items():
        if name not in plugs:
            continue
        cur = plugs[name]
        new_pref = row.get("prefixes") or []
        if new_pref and cur.get("prefixes") != new_pref:
            cur["prefixes"] = new_pref
            changed.append(name)
        if row.get("slot") and cur.get("slot") != row["slot"] and row["slot"] not in ("", "Source/NAZWA"):
            if not str(row["slot"]).endswith(".ini") and not str(row["slot"]).endswith(".txt"):
                cur["slot"] = row["slot"]
                if name not in changed:
                    changed.append(name)
    return data, changed


def snapshot_manifest(kit=None):
    return load_json(sync_dir(kit) / "manifest.json")


def file_sha(path):
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def source_fingerprint(root, allowed):
    parts = []
    idx = Path(root) / "Oko" / "indeks.json"
    if idx.is_file():
        parts.append(file_sha(idx) or "")
    for name in sorted(allowed):
        p = oko_path(root, name)
        if p:
            parts.append(name + ":" + (file_sha(p) or ""))
    for rel in ("rejestr_wtyczek_ai.csv", "SILNIKI_I_20_WTYCZEK.json", "Szablon_AAA/indeks.json"):
        p = Path(root) / rel
        if p.is_file():
            parts.append(rel + ":" + (file_sha(p) or ""))
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def sync(kit=None, dry_run=False):
    kit = Path(kit) if kit else ROOT
    root = szkolenie_root(kit)
    allowed = allowlist()
    if root is None:
        return 3, {
            "ok": False,
            "verdict": "NOT ASSESSED",
            "message": "WGL Szkolenie not bound; cannot sync.",
        }
    dest = sync_dir(kit)
    idx = Path(root) / "Oko" / "indeks.json"
    oko_names = []
    if idx.is_file():
        raw_idx = load_json(idx) or {}
        oko_names = [x.get("wtyczka") for x in raw_idx.get("wtyczki") or [] if x.get("wtyczka")]
    overlap = sorted({canon_plugin(n) for n in oko_names} & allowed)
    skipped_oko = sorted({n for n in oko_names if canon_plugin(n) not in allowed})
    licenses = load_licenses_from_csv(root, allowed)
    aaa = load_aaa_fields(root)
    genres = load_genre_plugins(root, allowed)
    slots_data, slot_changed = merge_slots((genres or {}).get("slots") if genres else {})
    fp = source_fingerprint(root, allowed)
    written = []
    if dry_run:
        return 0, {
            "ok": True,
            "dry_run": True,
            "overlap_oko": overlap,
            "skipped_oko": skipped_oko,
            "licenses": sorted(licenses),
            "aaa_fields": len((aaa or {}).get("fields") or []),
            "genres": len((genres or {}).get("genres") or []),
            "slot_updates": slot_changed,
            "fingerprint": fp,
        }
    oko_meta = {}
    for name in overlap:
        card = oko_card(root, name)
        if not card:
            continue
        digest = dump_json(dest / "oko" / (name + ".json"), card)
        oko_meta[name] = {"function_count": card["function_count"], "sha256": digest}
        written.append("oko/" + name + ".json")
    dump_json(dest / "licenses.json", {
        "schema": "ccgs.wgl-licenses/1",
        "note": "Allowlisted CCGS plugins only. ai_learn TAK is not permission to copy Engine source.",
        "plugins": licenses,
    })
    written.append("licenses.json")
    if aaa:
        dump_json(dest / "aaa_fields.json", aaa)
        written.append("aaa_fields.json")
    if genres:
        dump_json(dest / "genre_plugins.json", genres)
        written.append("genre_plugins.json")
    if slot_changed:
        dump_json(SLOTS, slots_data)
        written.append("tools/wgl_content_slots.json")
    manifest = {
        "schema": "ccgs.wgl-sync/1",
        "synced_at": stamp(),
        "source": "WGL Szkolenie (allowlisted overlap only)",
        "fingerprint": fp,
        "oko_plugins": oko_meta,
        "license_plugins": sorted(licenses),
        "skipped_oko_off_allowlist": skipped_oko,
        "written": written,
        "slot_updates": slot_changed,
    }
    dump_json(dest / "manifest.json", manifest)
    return 0, {"ok": True, **manifest}


def status(kit=None):
    kit = Path(kit) if kit else ROOT
    root = szkolenie_root(kit)
    allowed = allowlist()
    slots = load_slots()["plugins"]
    man = snapshot_manifest(kit)
    snap_oko = sorted((man or {}).get("oko_plugins") or {})
    out = {
        "ok": False,
        "configured": bool(root),
        "snapshot": bool(man),
        "synced_at": (man or {}).get("synced_at"),
        "in_sync": None,
        "oko_plugins": [],
        "overlap_allowlist": [],
        "snapshot_oko": snap_oko,
        "slots": sorted(slots),
        "message": "",
    }
    if root:
        idx = Path(root) / "Oko" / "indeks.json"
        names = []
        if idx.is_file():
            try:
                names = [x.get("wtyczka") for x in json.loads(idx.read_text(encoding="utf-8")).get("wtyczki") or []]
            except ValueError:
                names = []
        out["oko_plugins"] = [n for n in names if n]
        out["overlap_allowlist"] = sorted({canon_plugin(n) for n in out["oko_plugins"]} & allowed)
        fp = source_fingerprint(root, allowed)
        if man:
            out["in_sync"] = fp == man.get("fingerprint")
        out["ok"] = True
        if out["in_sync"] is True:
            out["message"] = "WGL bound and snapshot in sync. Overlap: %s plugins." % len(out["overlap_allowlist"])
        elif man:
            out["message"] = "WGL bound; snapshot stale. Run python tools/wgl_bridge.py sync. Overlap: %s." % len(out["overlap_allowlist"])
        else:
            out["message"] = "WGL bound; no CCGS snapshot yet. Run python tools/wgl_bridge.py sync. Overlap: %s." % len(out["overlap_allowlist"])
        return 0, out
    if man:
        out["ok"] = True
        out["overlap_allowlist"] = snap_oko
        out["message"] = "WGL unbound; using CCGS snapshot from %s (%s Oko plugins)." % (
            man.get("synced_at"), len(snap_oko),
        )
        return 0, out
    out["message"] = (
        "WGL Szkolenie not bound and no snapshot. Set WGL_SZKOLENIE or wgl.szkolenie, then "
        "python tools/wgl_bridge.py sync."
    )
    return 3, out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", help="CCGS kit root")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sy = sub.add_parser("sync")
    sy.add_argument("--dry-run", action="store_true")
    sl = sub.add_parser("slots")
    sl.add_argument("--plugin")
    oko = sub.add_parser("oko")
    oko.add_argument("--plugin", required=True)
    oko.add_argument("--limit", type=int, default=20)
    oko.add_argument("--all", action="store_true", help="allow a plugin off the CCGS allowlist (study only)")
    lic = sub.add_parser("license")
    lic.add_argument("--plugin", required=True)
    args = p.parse_args(argv)
    kit = args.root
    if args.cmd == "status":
        code, out = status(kit)
        print(json.dumps(out, indent=2))
        return code
    if args.cmd == "sync":
        code, out = sync(kit, dry_run=args.dry_run)
        print(json.dumps(out, indent=2))
        return code
    if args.cmd == "slots":
        data = load_slots()
        plugs = data["plugins"]
        if args.plugin:
            row = plugs.get(args.plugin)
            if not row:
                print(json.dumps({"ok": False, "message": "no slot row for %s" % args.plugin}))
                return 3
            print(json.dumps({"plugin": args.plugin, **row}, indent=2))
            return 0
        print(json.dumps(data, indent=2))
        return 0
    allowed = allowlist()
    if args.cmd == "oko":
        if args.plugin not in allowed and not args.all:
            print(json.dumps({
                "ok": False,
                "verdict": "NEED_USER",
                "message": "%s is not on the CCGS allowlist; pass --all only for study" % args.plugin,
            }))
            return 3
        root = szkolenie_root(kit)
        summary = oko_summary(root, args.plugin, args.limit, kit)
        if summary is None:
            print(json.dumps({"ok": False, "message": "no Oko card for %s (live or snapshot)" % args.plugin}))
            return 3
        print(json.dumps(summary, indent=2))
        return 0
    if args.cmd == "license":
        root = szkolenie_root(kit)
        row = license_row(root, args.plugin, kit)
        if row is None:
            print(json.dumps({"ok": False, "verdict": "NOT ASSESSED", "message": "plugin not in WGL licence CSV or snapshot"}))
            return 3
        print(json.dumps(row, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())

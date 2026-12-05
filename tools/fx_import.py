#!/usr/bin/env python3
"""fx_import.py - copy effect assets listed in the effects asset manifest into a generated GAME project, stdlib only.

Used by `python tools/ue_run.py fx-import --manifest <effects-asset-manifest.csv> --uproject <game>.uproject`.

The manifest belongs to the genre catalog owner (.claude/docs/genres/effects-asset-manifest.csv): columns
sciezka,silnik,wtyczka,typ,wykrycie,rozmiar_B,tag_licencji,zrodlo_licencji,cel,slot,zdarzenie,powierzchnia,uwagi.
This tool reads ONLY that list; it never scans an asset library itself.

Rules
  - copy only: sources are never moved, renamed or modified; an existing different file in the project is kept (reported)
  - only into a game project: a .uproject inside the CCGS kit is refused; paths on drive E: or naming the forbidden
    project are refused (guard)
  - <UE_ROOT_5_x> in sciezka resolves from the engine roots ue_run knows (or env UE_ROOT_5_x); unresolved -> skipped
  - .uasset rows need silnik <= the project engine (a newer package does not load in an older engine)
  - tag_licencji licencja_nieznana -> skipped (never shippable); everything copied gets a provenance record
  - slot do_oceny.* -> skipped unless the mapping is explicit (zdarzenie names a spec event, and powierzchnia a spec
    surface for surface-dependent events); every skipped row is listed in the report
  - slot <event>[.<surface>].sfx|vfx with a spec event -> an override row in Scripts/fx_overrides.json (first candidate
    per slot wins; the others are copied and listed as alternatives); Scripts/ccgs_aaa_setup.py applies the overrides
  - surface.<surface>.material / textures -> copied to SourceArt/External/surfaces/<surface>/ (no slot change)
Outputs in the game project: SourceArt/External/..., Content/External/<plugin>/... (uasset), Scripts/fx_overrides.json,
Provenance/fx_provenance.csv (appended), Saved/CCGS/fx_import_report.json.
"""
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
class Forbidden(Exception):
    pass


def guard(path, what):
    """Refuse a path on drive E. The kit never reads or writes that drive."""
    p = str(path or "")
    drive = os.path.splitdrive(os.path.abspath(p))[0] if os.name == "nt" else ""
    if p[:2].upper() == "E:" or drive.upper() == "E:":
        raise Forbidden("%s on drive E is refused: %s" % (what, p))
    return p



COLUMNS = ["sciezka", "silnik", "wtyczka", "typ", "wykrycie", "rozmiar_B", "tag_licencji", "zrodlo_licencji", "cel", "slot",
           "zdarzenie", "powierzchnia", "uwagi"]
KNOWN_LICENCES = {"wlasny_PP", "producent_1_1", "pochodny_od_producenta", "licencja_nieznana", "cc0", "mit"}
AUDIO = (".wav", ".ogg", ".flac", ".aif", ".aiff")
TOKEN = re.compile(r"^<UE_ROOT_(\d+)_(\d+)>")
PROV_HEADER = ["asset", "kind", "licence", "source", "producer", "sha256", "slots", "copied_at"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_manifest(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() == ".json":
        data = json.loads(text)
        rows = data.get("rows", data) if isinstance(data, dict) else data
        return [{c: str(r.get(c, "") or "") for c in COLUMNS} for r in rows]
    rd = csv.DictReader(text.splitlines())
    missing = [c for c in COLUMNS if c not in (rd.fieldnames or [])]
    if missing:
        raise ValueError("manifest columns missing: %s" % ", ".join(missing))
    return [{c: (r.get(c) or "").strip() for c in COLUMNS} for r in rd]


def load_spec(project_dir, kit_root):
    for p in (Path(project_dir) / "Scripts" / "effects-events.yaml",
              Path(kit_root) / ".claude" / "docs" / "genres" / "effects-events.yaml"):
        if p.is_file():
            body = "\n".join(l for l in p.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#"))
            spec = json.loads(body)
            return {e["id"]: e for e in spec["events"]}, [s["id"] for s in spec["surfaces"]]
    raise FileNotFoundError("effects-events.yaml not found in the project (Scripts/) or the kit")


def engine_of(uproject):
    try:
        return json.loads(Path(uproject).read_text(encoding="utf-8")).get("EngineAssociation", "")
    except (OSError, ValueError):
        return ""


def vtuple(v):
    try:
        return tuple(int(x) for x in str(v).split(".")[:2])
    except ValueError:
        return (99, 99)


def resolve_source(sciezka, roots):
    m = TOKEN.match(sciezka)
    if not m:
        return sciezka, None
    ver = "%s.%s" % m.groups()
    root = roots.get(ver) or os.environ.get("UE_ROOT_%s_%s" % m.groups())
    if not root:
        return None, "engine root %s not configured (UE_ROOT_%s_%s)" % (ver, m.group(1), m.group(2))
    return str(Path(root) / sciezka[m.end():].lstrip("/\\")), None


def parse_slot(slot, events, surfaces):
    """'<event>[.<surface>].sfx|vfx' -> (event, surface|None, kind) or None."""
    parts = slot.split(".")
    if len(parts) < 2 or parts[-1] not in ("sfx", "vfx"):
        return None
    ev = parts[0]
    surf = parts[1] if len(parts) == 3 else None
    if ev not in events:
        return None
    if surf and surf not in surfaces:
        return None
    if events[ev].get("surface_dependent") and not surf:
        surf = "default"
    if not events[ev].get("surface_dependent"):
        surf = None
    return ev, surf, parts[-1]


def explicit_mapping(row, events, surfaces):
    """do_oceny row with an explicit event (+ surface for surface events) -> (event, surface, kind) or None."""
    ev = row["zdarzenie"]
    if not ev or ev not in events:
        return None
    kind = row["slot"].split(".")[-1] if row["slot"].split(".")[-1] in ("sfx", "vfx") else row["typ"]
    if kind not in ("sfx", "vfx"):
        return None
    surf = row["powierzchnia"] or None
    if events[ev].get("surface_dependent"):
        if surf not in surfaces:
            return None
    else:
        surf = None
    return ev, surf, kind


def destination(project_dir, row, mapped, src):
    name = Path(src).name
    plugin = re.sub(r"[^A-Za-z0-9_]", "_", row["wtyczka"] or "Engine")
    if name.lower().endswith(".uasset"):
        rel = row["sciezka"].replace("\\", "/")
        sub = rel.split("/Content/", 1)[1] if "/Content/" in rel else name
        return Path(project_dir) / "Content" / "External" / plugin / sub, "/Game/External/%s/%s" % (plugin, sub[:-7])
    if name.lower().endswith(AUDIO):
        return Path(project_dir) / "SourceArt" / "External" / "sfx" / name, "/Game/External/Audio/%s" % Path(name).stem
    if row["slot"].startswith("surface."):
        surf = row["slot"].split(".")[1]
        return Path(project_dir) / "SourceArt" / "External" / "surfaces" / surf / name, ""
    kind = mapped[2] if mapped else (row["typ"] or "other")
    return Path(project_dir) / "SourceArt" / "External" / kind / plugin / name, ""


def inside(child, parent):
    try:
        Path(child).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def run(manifest, uproject, kit_root=None, dry_run=False, engine=None, roots=None):
    """-> (exit code, report). 0 ok, 1 refused / copy errors, 2 usage."""
    kit_root = Path(kit_root or HERE.parent)
    report = {"manifest": str(manifest), "uproject": str(uproject), "dry_run": dry_run, "copied": [], "kept_existing": [],
              "overrides": [], "alternatives": [], "skipped_do_oceny": [], "skipped": [], "errors": [], "licences": {}}
    try:
        guard(manifest, "manifest")
        guard(uproject, "uproject")
    except Forbidden as e:
        report["message"] = "REFUSED: %s" % e
        return 1, report
    up = Path(uproject)
    if not up.is_file() or up.suffix != ".uproject":
        report["message"] = "not a .uproject: %s" % uproject
        return 2, report
    if inside(up, kit_root):
        report["message"] = "REFUSED: %s is inside the CCGS kit; inventory assets go into generated game projects only" % up
        return 1, report
    project = up.parent
    try:
        rows = read_manifest(manifest)
        events, surfaces = load_spec(project, kit_root)
    except (OSError, ValueError) as e:
        report["message"] = str(e)
        return 2, report
    eng = engine or engine_of(up)
    roots = dict(roots or {})
    report["engine"] = eng
    overrides = {}
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    prov = []
    for n, row in enumerate(rows, 2):
        item = {"line": n, "sciezka": row["sciezka"], "slot": row["slot"], "licence": row["tag_licencji"]}
        lic = row["tag_licencji"]
        if lic not in KNOWN_LICENCES:
            report["skipped"].append(dict(item, reason="unknown licence tag %r" % lic))
            continue
        if lic == "licencja_nieznana":
            report["skipped"].append(dict(item, reason="licencja_nieznana is never copied (not shippable)"))
            continue
        if row["slot"].startswith("do_oceny"):
            mapped = explicit_mapping(row, events, surfaces)
            if not mapped:
                report["skipped_do_oceny"].append(dict(item, typ=row["typ"], wtyczka=row["wtyczka"],
                                                       reason="slot to be assessed; no explicit event/surface mapping"))
                continue
        elif row["slot"].startswith("surface."):
            mapped = None
        else:
            mapped = parse_slot(row["slot"], events, surfaces)
            if not mapped:
                report["skipped"].append(dict(item, reason="slot names no event/surface of the effects spec"))
                continue
        src, why = resolve_source(row["sciezka"], roots)
        if not src:
            report["skipped"].append(dict(item, reason=why))
            continue
        if src.lower().endswith(".uasset") and eng and vtuple(row["silnik"]) > vtuple(eng):
            report["skipped"].append(dict(item, reason="package of UE %s does not load in UE %s" % (row["silnik"], eng)))
            continue
        try:
            guard(src, "source")
        except Forbidden as e:
            report["skipped"].append(dict(item, reason="REFUSED: %s" % e))
            continue
        if not os.path.isfile(src):
            report["skipped"].append(dict(item, reason="source file not found"))
            continue
        dest, asset = destination(project, row, mapped, src)
        try:
            guard(dest, "destination")
        except Forbidden as e:
            report["errors"].append(dict(item, reason="REFUSED: %s" % e))
            continue
        digest = sha256(src)
        if dest.exists():
            if sha256(dest) != digest:
                report["kept_existing"].append(dict(item, dest=str(dest), reason="a different file already exists; kept"))
                continue
        elif not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)  # copy only; the source stays untouched
        report["copied"].append(dict(item, dest=str(dest.relative_to(project)), asset=asset, sha256=digest))
        report["licences"][lic] = report["licences"].get(lic, 0) + 1
        slot_name = ""
        if mapped and asset:
            ev, surf, kind = mapped
            key = (ev, surf or "None", "None")
            slot_name = ev + ("." + surf if surf else "") + "." + kind
            field = "Sound" if kind == "sfx" else "Niagara"
            o = overrides.setdefault(key, {"Event": ev, "Surface": surf or "None", "VariantGenre": "None"})
            if field in o:
                report["alternatives"].append(dict(item, slot=slot_name, asset=asset))
            else:
                ref = asset + "." + asset.rsplit("/", 1)[1]
                o[field] = ref
                o["Licence"] = lic
                o["Source"] = (row["zrodlo_licencji"] or "")[:400]
                if kind == "vfx":
                    o["BurstCount"] = 0
                report["overrides"].append(dict(item, slot=slot_name, field=field, asset=ref))
        prov.append([asset or str(dest.relative_to(project)).replace("\\", "/"), row["typ"], lic,
                     (row["zrodlo_licencji"] or "")[:400], row["wtyczka"], digest, slot_name, now])
    if not dry_run:
        ov = project / "Scripts" / "fx_overrides.json"
        old = {}
        if ov.is_file():
            for r in json.loads(ov.read_text(encoding="utf-8")).get("rows", []):
                old[(r["Event"], r.get("Surface", "None"), r.get("VariantGenre", "None"))] = r
        old.update(overrides)
        ov.parent.mkdir(parents=True, exist_ok=True)
        ov.write_text(json.dumps({"rows": list(old.values())}, indent=1) + "\n", encoding="utf-8")
        pf = project / "Provenance" / "fx_provenance.csv"
        pf.parent.mkdir(parents=True, exist_ok=True)
        new = not pf.is_file()
        with open(pf, "a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(PROV_HEADER)
            w.writerows(prov)
        rp = project / "Saved" / "CCGS" / "fx_import_report.json"
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        report["report"] = str(rp)
    report["counts"] = {k: len(report[k]) for k in ("copied", "kept_existing", "overrides", "alternatives", "skipped_do_oceny",
                                                    "skipped", "errors")}
    report["message"] = ("%s %d files into the game project (%d slot overrides), skipped %d do_oceny rows and %d others"
                         % ("would copy" if dry_run else "copied", len(report["copied"]), len(report["overrides"]),
                            len(report["skipped_do_oceny"]), len(report["skipped"])))
    return (1 if report["errors"] else 0), report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--uproject", required=True)
    ap.add_argument("--engine")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    code, rep = run(a.manifest, a.uproject, dry_run=a.dry_run, engine=a.engine)
    print(json.dumps({k: rep[k] for k in ("message", "counts") if k in rep}, indent=1))
    sys.exit(code)

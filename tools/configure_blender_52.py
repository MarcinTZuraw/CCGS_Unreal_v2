#!/usr/bin/env python3
"""Install the MCP add-on into Blender 5.2 only.

Blender 4.10 and 5.1 stay untouched. Login stays unconfirmed: opening Blender
and `toolchain.py login-confirm` remain a producer step.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "third_party" / "blender_mcp" / "addon" / "blender_mcp_addon"
SETUP = Path(__file__).resolve().parent / "blender_52_ccgs_setup.py"
RECORD = ROOT / "production" / "blender" / "ccgs-blender-52.json"


def parse_blender_version(text):
    import re
    match = re.search(r"Blender\s+(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3) or 0))


def is_ccgs_blender(version):
    return bool(version) and version[:2] == (5, 2)


def format_version(version):
    if not version:
        return "?"
    return "%d.%d.%d" % version


def addon_zip(dest):
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ADDON.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            archive.write(path, path.relative_to(ADDON).as_posix())


def default_candidates():
    found = []

    def add(path):
        if not path:
            return
        item = Path(path)
        if item.is_file() and item not in found:
            found.append(item)

    override = os.environ.get("CCGS_BLENDER_CANDIDATES", "")
    if override:
        for piece in override.split(os.pathsep):
            add(piece)
        return found

    add(shutil.which("blender"))
    if os.name == "nt":
        bases = []
        for key in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432"):
            value = os.environ.get(key)
            if value:
                bases.append(Path(value) / "Blender Foundation")
        local = os.environ.get("LOCALAPPDATA")
        if local:
            bases.append(Path(local) / "Programs")
            bases.append(Path(local) / "Blender Foundation")
        for base in bases:
            if not base.is_dir():
                continue
            for child in base.iterdir():
                add(child / "blender.exe")
                add(child / "blender")
        for key in ("ProgramFiles(x86)", "ProgramFiles"):
            value = os.environ.get(key)
            if not value:
                continue
            steam = Path(value) / "Steam" / "steamapps" / "common"
            if steam.is_dir():
                for child in steam.iterdir():
                    add(child / "blender.exe")
    else:
        for pattern in ("/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender",
                        "/opt/blender*/blender", str(Path.home() / "blender*" / "blender")):
            for match in glob.glob(pattern):
                add(match)
        steam = Path.home() / ".steam" / "steam" / "steamapps" / "common"
        if steam.is_dir():
            for child in steam.iterdir():
                add(child / "blender")
    return found


def probe(path):
    try:
        proc = subprocess.run([str(path), "--version"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    text = (proc.stdout or "") + "\n" + (proc.stderr or "")
    return parse_blender_version(text), text


def partition(found):
    targets, skipped, unread = [], [], []
    for item in found:
        version = item["version"]
        if version is None:
            unread.append(item)
        elif is_ccgs_blender(version):
            targets.append(item)
        else:
            skipped.append(item)
    return targets, skipped, unread


def install(exe, config_dir=None):
    with tempfile.TemporaryDirectory(prefix="ccgs-blender-") as tmp:
        zpath = Path(tmp) / "blender_mcp_addon.zip"
        addon_zip(zpath)
        env = dict(os.environ)
        env["CCGS_BLENDER_ADDON_ZIP"] = str(zpath)
        if config_dir:
            env["BLENDER_USER_CONFIG"] = str(config_dir)
        cmd = [str(exe), "--background", "--online-mode", "--python", str(SETUP), "--"]
        try:
            proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            print("konfiguracja Blendera 5.2 nie doszła do skutku: %s" % exc, file=sys.stderr)
            return 2
    sys.stdout.write(proc.stdout or "")
    sys.stderr.write(proc.stderr or "")
    if proc.returncode != 0 or "CCGS_BLENDER_CONFIGURED" not in (proc.stdout or ""):
        print("konfiguracja Blendera 5.2 nie doszła do skutku.", file=sys.stderr)
        return 2
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps({
        "executable": str(exe),
        "host": "localhost",
        "port": 9876,
        "use_autostart": True,
        "login_confirmed": False,
    }, indent=2) + "\n", encoding="utf-8")
    assigned = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "toolchain.py"), "--root", str(ROOT), "assign",
         "--by", "producer", "--category", "modeling", "--program", "Blender 5.2",
         "--license", "free", "--agents", "art-director,level-designer,technical-artist",
         "--path", str(exe),
         "--notes", "Blender 5.2 z dodatkiem MCP, localhost:9876, autostart. 4.10 i 5.1 nietknięte. Logowanie niepotwierdzone."],
        cwd=str(ROOT), text=True,
    )
    if assigned.returncode != 0:
        print(assigned.stdout)
        print(assigned.stderr, file=sys.stderr)
        return 2
    print("Dodatek MCP jest w Blenderze 5.2. Logowanie CCGS nadal nie jest potwierdzone.")
    print("Gdy ten Blender jest otwarty: python tools/toolchain.py login-confirm --id modeling --by producer")
    return 0


def main(argv=None, install_fn=install):
    parser = argparse.ArgumentParser(description="Włącz dodatek MCP tylko w Blenderze 5.2.")
    parser.add_argument("--blender", help="Ścieżka blender.exe. Wersja musi mieć 5.2.")
    parser.add_argument("--config-dir", help="BLENDER_USER_CONFIG. Puste znaczy zwykły profil tej wersji.")
    parser.add_argument("--dry-run", action="store_true", help="Wypisz wybór i nie uruchamiaj instalacji.")
    args = parser.parse_args(argv)
    candidates = [Path(args.blender)] if args.blender else default_candidates()
    found = []
    for path in candidates:
        version, _text = probe(path)
        found.append({"path": path, "version": version})
    targets, skipped, unread = partition(found)
    for item in skipped:
        print("zostawiam Blender %s: %s" % (format_version(item["version"]), item["path"]))
    for item in unread:
        print("pomijam nieczytelną binarkę: %s" % item["path"])
    if not targets:
        print("nie znaleziono Blendera 5.2. Blender 4.10 i 5.1 nie dostają dodatku.", file=sys.stderr)
        return 1
    if len(targets) > 1 and not args.blender:
        print("jest więcej niż jeden Blender 5.2. Wskaż jeden przez --blender.", file=sys.stderr)
        for item in targets:
            print("kandydat %s: %s" % (format_version(item["version"]), item["path"]), file=sys.stderr)
        return 2
    target = targets[0]
    print("Blender %s: %s" % (format_version(target["version"]), target["path"]))
    if args.dry_run:
        print("konfigurowałbym tylko tę binarkę")
        return 0
    return install_fn(target["path"], config_dir=args.config_dir)


if __name__ == "__main__":
    sys.exit(main())

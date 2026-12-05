#!/usr/bin/env python3
"""Attach Visual Studio Code to this CCGS kit and, when configured, the Unreal game.

Discovers Code.exe / the `code` CLI. Writes a gitignored multi-root workspace
(kit + .uproject parent). Optionally runs UnrealBuildTool -projectfiles -VSCode
from the pin resolved by tools/ue_engine_path.py (launcher installs have no
GenerateProjectFiles.bat). Writes gitignored launch.json with UnrealEditor paths.
Opens VS Code on the workspace.

Does not vendor extensions, invent C++ / Blueprints, or store engine paths in
tracked files. VS Code is off until the user answers YES or NO
(`--set yes|no` or the CCGS menu). Exit 0 ready or opened; 2 usage;
3 VS Code missing, not approved, or UE not ready.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_NAME = "CCGS.local.code-workspace"
CONSENT_REL = Path("production") / "session-state" / "vscode-consent.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ue_cmd_common as common  # noqa: E402
import ue_engine_path  # noqa: E402

TASKS = {
    "version": "2.0.0",
    "tasks": [
        {
            "label": "CCGS: attach VS Code",
            "type": "shell",
            "command": "python tools/vsc_attach.py",
            "options": {"cwd": "${workspaceFolder}"},
            "problemMatcher": [],
            "group": "none",
        },
        {
            "label": "CCGS: generate UE VS Code files",
            "type": "shell",
            "command": "python tools/vsc_attach.py --ue --no-open",
            "options": {"cwd": "${workspaceFolder}"},
            "problemMatcher": [],
        },
        {
            "label": "CCGS: studio desk",
            "type": "shell",
            "command": "python tools/ccgs_desk.py --root . --no-browser",
            "options": {"cwd": "${workspaceFolder}"},
            "isBackground": True,
            "problemMatcher": [],
        },
        {
            "label": "CCGS: Unreal chain (dry-run)",
            "type": "shell",
            "command": "python tools/ue_run.py --json chain --dry-run",
            "options": {"cwd": "${workspaceFolder}"},
            "problemMatcher": [],
        },
        {
            "label": "CCGS: engine path",
            "type": "shell",
            "command": "python tools/ue_engine_path.py",
            "options": {"cwd": "${workspaceFolder}"},
            "problemMatcher": [],
        },
    ],
}


def find_code(extra=None):
    """Return an executable path for VS Code, or None."""
    env = os.environ.get("VSCODE_EXE") or os.environ.get("CCGS_VSCODE")
    candidates = []
    if extra:
        candidates.append(extra)
    if env:
        candidates.append(env)
    local = os.environ.get("LOCALAPPDATA") or ""
    pf = os.environ.get("ProgramFiles") or r"C:\Program Files"
    pf86 = os.environ.get("ProgramFiles(x86)") or r"C:\Program Files (x86)"
    candidates.extend([
        str(Path(local) / "Programs" / "Microsoft VS Code" / "Code.exe"),
        str(Path(local) / "Programs" / "Microsoft VS Code Insiders" / "Code - Insiders.exe"),
        str(Path(pf) / "Microsoft VS Code" / "Code.exe"),
        str(Path(pf86) / "Microsoft VS Code" / "Code.exe"),
    ])
    for name in ("code", "code.cmd", "code-insiders"):
        w = shutil.which(name)
        if w:
            candidates.append(w)
    seen = set()
    for c in candidates:
        if not c:
            continue
        key = os.path.normcase(c)
        if key in seen:
            continue
        seen.add(key)
        p = Path(c)
        if p.is_file():
            return str(p)
    return None


def consent_path(kit):
    return Path(kit) / CONSENT_REL


def load_consent(kit):
    """User YES/NO for VS Code in this project. Unset means do not use."""
    p = consent_path(kit)
    out = {
        "answer": None,
        "use": False,
        "approved_by": None,
        "updated": None,
        "decided": False,
        "message": "VS Code is off until the user answers YES or NO in this project.",
    }
    if not p.is_file():
        return out
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out
    answer = str(raw.get("answer") or "").strip().lower()
    if answer in ("yes", "y", "true", "1"):
        answer = "yes"
    elif answer in ("no", "n", "false", "0"):
        answer = "no"
    else:
        return out
    out["answer"] = answer
    out["use"] = answer == "yes"
    out["approved_by"] = raw.get("approved_by") or "user"
    out["updated"] = raw.get("updated")
    out["decided"] = True
    if out["use"]:
        out["message"] = "User approved YES: VS Code may be used in this project."
    else:
        out["message"] = "User approved NO: VS Code is not used in this project."
    return out


def set_consent(kit, answer, by="user"):
    """Record the user's YES/NO. Only the user approves; agents must not invent this."""
    text = str(answer or "").strip().lower()
    if text in ("yes", "y", "true", "1"):
        text = "yes"
    elif text in ("no", "n", "false", "0"):
        text = "no"
    else:
        raise ValueError("answer must be yes or no")
    if by != "user":
        raise ValueError("VS Code use in this project is approved only by the user")
    import datetime
    payload = {
        "answer": text,
        "use": text == "yes",
        "approved_by": "user",
        "updated": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    }
    path = consent_path(kit)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return load_consent(kit)


def allowed(kit):
    return load_consent(kit)["use"]


def kit_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "project.yaml").is_file() or (p / ".claude").is_dir():
            return p
        return None
    if (ROOT / "project.yaml").is_file() or (ROOT / ".claude").is_dir():
        return ROOT
    return None


def ubt_exe(engine_root):
    return Path(engine_root) / "Engine" / "Binaries" / "DotNET" / "UnrealBuildTool" / "UnrealBuildTool.exe"


def ubt_argv(engine_root, uproject):
    return [
        str(ubt_exe(engine_root)),
        "-projectfiles",
        "-VSCode",
        "-Project=%s" % str(Path(uproject).resolve()),
        "-Game",
        "-Engine",
    ]


def local_engine_value(kit, key):
    """engine.<key> from kit/project.local.yaml; same scalar rules as ue_run.local_value."""
    p = Path(kit) / "project.local.yaml"
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError:
        return None
    blk = re.search(r"(?m)^engine:[ \t]*(?:#.*)?$\n((?:^(?:[ \t]+.*|[ \t]*)$\n?)*)", text)
    if not blk:
        return None
    m = re.search(
        r"(?m)^  %s:[ ]*(?:'([^']*)'|\"([^\"]*)\"|([^#\s][^#]*?))[ ]*(?:#.*)?$" % re.escape(key),
        blk.group(1),
    )
    if not m:
        return None
    return next(g for g in m.groups() if g is not None).strip() or None


def resolve_uproject(kit, explicit=None):
    if explicit:
        p = Path(explicit)
        return p if p.is_file() else None
    version = common.engine_version(Path(kit) / "project.yaml") or "5.7"
    raw = local_engine_value(kit, "project_" + version.replace(".", "_"))
    if not raw:
        return None
    p = Path(raw)
    return p if p.is_file() else None


def write_tasks(kit):
    vs = kit / ".vscode"
    vs.mkdir(exist_ok=True)
    path = vs / "tasks.json"
    path.write_text(json.dumps(TASKS, indent=2) + "\n", encoding="utf-8")
    return path


def write_workspace(kit, game_dir=None):
    folders = [{"name": "CCGS kit", "path": str(kit)}]
    if game_dir:
        game_dir = Path(game_dir).resolve()
        if game_dir != kit.resolve():
            folders.append({"name": "Game", "path": str(game_dir)})
    payload = {
        "folders": folders,
        "settings": {
            "files.exclude": {
                "**/Binaries": True,
                "**/Intermediate": True,
                "**/DerivedDataCache": True,
            }
        },
    }
    path = kit / WORKSPACE_NAME
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def write_launch(kit, engine_root, uproject):
    vs = kit / ".vscode"
    vs.mkdir(exist_ok=True)
    editor = Path(engine_root) / "Engine" / "Binaries" / "Win64" / "UnrealEditor.exe"
    up = Path(uproject).resolve()
    payload = {
        "version": "0.2.0",
        "configurations": [
            {
                "name": "CCGS: UnrealEditor",
                "type": "cppvsdbg",
                "request": "launch",
                "program": str(editor),
                "args": [str(up)],
                "cwd": str(up.parent),
                "stopAtEntry": False,
            },
            {
                "name": "CCGS: attach UnrealEditor",
                "type": "cppvsdbg",
                "request": "attach",
                "processId": "${command:pickProcess}",
            },
        ],
    }
    path = vs / "launch.json"
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def probe(kit=None):
    kit = kit_root(kit) or ROOT
    consent = load_consent(kit)
    code = find_code()
    out = {
        "ok": True,
        "vscode": code,
        "found": bool(code),
        "consent": consent,
        "use": consent["use"],
        "decided": consent["decided"],
        "answer": consent["answer"],
        "workspace": str(kit / WORKSPACE_NAME),
        "workspace_exists": (kit / WORKSPACE_NAME).is_file(),
        "engine_verdict": None,
        "uproject": None,
        "ubt": None,
        "message": consent["message"],
    }
    if not consent["decided"]:
        out["ok"] = False
        return out
    if not consent["use"]:
        out["ok"] = False
        return out
    if not code:
        out["ok"] = False
        out["message"] = "VS Code not found: install it, or set VSCODE_EXE / CCGS_VSCODE to Code.exe"
        return out
    eng = ue_engine_path.report(str(kit / "project.yaml"))
    out["engine_verdict"] = eng.get("verdict")
    out["engine_message"] = eng.get("message")
    up = resolve_uproject(kit)
    if up:
        out["uproject"] = str(up)
    if eng.get("engine_root") and up:
        out["ubt"] = str(ubt_exe(eng["engine_root"]))
        out["ubt_exists"] = Path(out["ubt"]).is_file()
    out["message"] = "VS Code at %s" % code
    return out


def attach(kit=None, ue=False, open_editor=True, dry_run=False, uproject=None, ue_root=None, timeout=300):
    kit = kit_root(kit)
    if kit is None:
        return 3, {"ok": False, "verdict": "NOT_READY", "message": "kit root not found"}
    consent = load_consent(kit)
    if not consent["use"]:
        return 3, {
            "ok": False,
            "verdict": "NEED_USER",
            "consent": consent,
            "message": consent["message"] if consent["decided"] else (
                "User has not approved VS Code for this project. Answer YES or NO first."
            ),
        }
    code = find_code()
    if not code:
        return 3, {
            "ok": False, "verdict": "NOT_READY",
            "message": "VS Code not found: install Visual Studio Code, or set VSCODE_EXE to Code.exe",
        }
    eng = ue_engine_path.report(str(kit / "project.yaml"), ue_root, uproject)
    up = resolve_uproject(kit, uproject)
    game_dir = up.parent if up else None
    data = {
        "ok": True,
        "verdict": "PASS",
        "vscode": code,
        "kit": str(kit),
        "uproject": str(up) if up else None,
        "engine_verdict": eng.get("verdict"),
        "engine_root": eng.get("engine_root"),
        "workspace": None,
        "tasks": None,
        "launch": None,
        "ubt_cmd": None,
        "ubt_exit": None,
        "opened": False,
        "message": "",
    }
    if dry_run:
        if ue and eng.get("engine_root") and up:
            data["ubt_cmd"] = ubt_argv(eng["engine_root"], up)
        data["workspace"] = str(kit / WORKSPACE_NAME)
        data["message"] = "dry-run: would open %s" % code
        return 0, data
    data["tasks"] = str(write_tasks(kit))
    data["workspace"] = str(write_workspace(kit, game_dir))
    if ue:
        if eng.get("verdict") != "CONSISTENT" or not eng.get("engine_root"):
            data["verdict"] = "NOT_READY"
            data["ok"] = False
            data["message"] = "UE project files need a CONSISTENT engine: " + (eng.get("message") or "no engine")
            return 3, data
        if not up:
            data["verdict"] = "NOT_READY"
            data["ok"] = False
            data["message"] = "no .uproject: pass --uproject or set engine.project_5_7 / engine.project_5_8 in project.local.yaml"
            return 3, data
        ubt = ubt_exe(eng["engine_root"])
        if not ubt.is_file():
            data["verdict"] = "NOT_READY"
            data["ok"] = False
            data["message"] = "UnrealBuildTool.exe missing under %s" % eng["engine_root"]
            return 3, data
        argv = ubt_argv(eng["engine_root"], up)
        data["ubt_cmd"] = argv
        r = subprocess.run(
            argv, cwd=str(eng["engine_root"]),
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout,
        )
        data["ubt_exit"] = r.returncode
        if r.returncode != 0:
            data["ok"] = False
            data["verdict"] = "FAIL"
            data["message"] = "UBT -projectfiles -VSCode exit %s: %s" % (
                r.returncode, (r.stderr or r.stdout or "")[-800],
            )
            return 3, data
        data["launch"] = str(write_launch(kit, eng["engine_root"], up))
    if open_editor:
        subprocess.Popen([code, data["workspace"]], cwd=str(kit))
        data["opened"] = True
        data["message"] = "opened VS Code on %s" % data["workspace"]
    else:
        data["message"] = "workspace ready at %s" % data["workspace"]
    return 0, data


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", help="kit root (default: this repository)")
    p.add_argument("--ue", action="store_true", help="run UBT -projectfiles -VSCode and write launch.json")
    p.add_argument("--no-open", action="store_true", help="write files only; do not start VS Code")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--probe", action="store_true", help="report consent, VS Code and UE readiness")
    p.add_argument("--set", choices=("yes", "no"), help="user YES/NO: use VS Code in this project")
    p.add_argument("--allowed", action="store_true", help="exit 0 only if the user already answered YES")
    p.add_argument("--uproject")
    p.add_argument("--ue-root")
    args = p.parse_args(argv)
    kit = kit_root(args.root)
    if args.set:
        if kit is None:
            print(json.dumps({"ok": False, "message": "kit root not found"}))
            return 3
        out = set_consent(kit, args.set, by="user")
        print(json.dumps(out, indent=2))
        return 0
    if args.allowed:
        ok = bool(kit and allowed(kit))
        print(json.dumps({"ok": ok, "use": ok, **(load_consent(kit) if kit else {})}))
        return 0 if ok else 3
    if args.probe:
        out = probe(args.root)
        print(json.dumps(out, indent=2))
        return 0 if out.get("use") and out.get("found") else 3
    code, out = attach(
        kit=args.root, ue=args.ue, open_editor=not args.no_open,
        dry_run=args.dry_run, uproject=args.uproject, ue_root=args.ue_root,
    )
    print(json.dumps(out, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())

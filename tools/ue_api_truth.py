#!/usr/bin/env python3
"""Engine API truth merge, script pins, and a capped C++ name check.

Does not replace PROJECT_TRUTH.md. Does not start Unreal. Stdlib only.
Pins: 5.7.4 / 5.8.4. Sentinel in editor logs: CCGS_TRUTH_JSON:

  pin     --script FILE --by user     record SHA-256 (user only)
  check   --script FILE               0 if pinned and hash matches
  extract --log FILE                  print JSON after CCGS_TRUTH_JSON:
  merge   --pin 5.7|5.8 [--python FILE] [--mcp FILE] [--uproject FILE] [--cpp FILE] [--out FILE]
  grep-cpp --engine-root DIR [--out FILE]   optional; cap the walk; missing is partial

Script pins: production/qa/truth/script-pins.json (gitignored).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import sys
import time
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SENTINEL = "CCGS_TRUTH_JSON:"
PINS_FILE = ROOT / "production" / "qa" / "truth" / "script-pins.json"
VOLATILE = ("probed_at", "built_at", "truth_hash")
CPP_NAMES = (
    "UE_LOG",
    "UE_LOGFMT",
    "GetOnPostEngineInit",
    "BuildSettingsVersion",
    "EngineIncludeOrderVersion",
)
UPLUGIN_CAP = 4000
FILE_CAP = 8000


def rel(path):
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return None


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_pins(path=PINS_FILE):
    if not path.is_file():
        return {"pins": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_pins(data, path=PINS_FILE):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def check_pin(script, pins_path=PINS_FILE):
    p = Path(script)
    if not p.is_file():
        return {"ok": False, "reason": "SCRIPT_MISSING", "path": str(p)}
    key = rel(p)
    if key is None:
        return {"ok": False, "reason": "PATH_OUTSIDE_SANDBOX", "path": str(p.resolve())}
    digest = sha256_file(p)
    data = load_pins(pins_path)
    for row in data.get("pins") or []:
        if row.get("path") == key:
            if row.get("sha256") == digest:
                return {"ok": True, "reason": "PINNED", "path": key, "sha256": digest, "by": row.get("by")}
            return {"ok": False, "reason": "S020_HASH_MISMATCH", "path": key, "sha256": digest, "pinned": row.get("sha256")}
    return {"ok": False, "reason": "PATH_NOT_PINNED", "path": key, "sha256": digest}


def pin_command(path):
    return "python tools/ue_api_truth.py pin --script %s --by user" % path


def pin_owner_hint(result):
    """ENV_BLOCKED text for the owner. Agents still cannot pin."""
    reason = result.get("reason") or "PIN_FAILED"
    path = result.get("path") or ""
    cmd = pin_command(path)
    disk = result.get("sha256") or ""
    if reason == "S020_HASH_MISMATCH":
        return (
            "editor Python hash drifted (%s). on disk %s pinned %s. "
            "Review the file, then: %s"
            % (reason, disk, result.get("pinned") or "", cmd)
        )
    if reason == "PATH_NOT_PINNED":
        return (
            "editor Python script is not pinned (%s). sha256 %s. "
            "Review the file, then: %s. "
            "Open a question with python tools/ask.py ask --section code --question "
            "\"Pin editor Python %s?\" --by tools-programmer --why "
            "\"ue_run.py python refuses unpinned scripts\"."
            % (reason, disk, cmd, path)
        )
    return (
        "editor Python script is not pinned (%s). Review the file, then: %s"
        % (reason, cmd)
    )


def pin_script(script, by, pins_path=PINS_FILE):
    if by != "user":
        return {"ok": False, "reason": "PIN_REQUIRES_USER", "by": by}
    p = Path(script)
    if not p.is_file():
        return {"ok": False, "reason": "SCRIPT_MISSING", "path": str(p)}
    key = rel(p)
    if key is None:
        return {"ok": False, "reason": "PATH_OUTSIDE_SANDBOX", "path": str(p.resolve())}
    digest = sha256_file(p)
    data = load_pins(pins_path)
    pins = [row for row in data.get("pins") or [] if row.get("path") != key]
    pins.append({"path": key, "sha256": digest, "by": "user", "date": date.today().isoformat()})
    data["pins"] = pins
    save_pins(data, pins_path)
    return {"ok": True, "reason": "PINNED", "path": key, "sha256": digest}


def extract_truth(text):
    found = None
    for line in (text or "").splitlines():
        i = line.find(SENTINEL)
        if i < 0:
            continue
        payload = line[i + len(SENTINEL):].strip()
        try:
            found = json.loads(payload)
        except ValueError:
            continue
    return found


def canonical(truth):
    t = copy.deepcopy(truth)
    for k in VOLATILE:
        t.pop(k, None)
    if isinstance(t.get("transport"), dict):
        t["transport"].pop("endpoint", None)
        t["transport"].pop("url", None)
    for s in (t.get("sources") or {}).values():
        if isinstance(s, dict):
            for k in ("path", "log", "url"):
                s.pop(k, None)
    return json.dumps(t, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def truth_hash(truth):
    return hashlib.sha256(canonical(truth).encode("utf-8")).hexdigest()[:16]


def engine_plugins(config, pin):
    sys.path.insert(0, str(HERE))
    import skill_index as SI  # noqa: E402
    names = SI.engine_plugin_allowlist(str(config), pin)
    return SI.expand_allowlist(names, pin)


def collect_host(uproject, pin, config=None):
    out = {
        "schema": "ccgs.host_truth/1",
        "uproject": None,
        "plugins": {},
        "allowlist": [],
        "build_settings_version": None,
        "errors": [],
    }
    up = Path(uproject) if uproject else None
    if up and up.is_file():
        out["uproject"] = up.name
        try:
            proj = json.loads(up.read_text(encoding="utf-8-sig"))
            for p in proj.get("Plugins") or []:
                if isinstance(p, dict) and p.get("Name"):
                    out["plugins"][p["Name"]] = {"enabled": bool(p.get("Enabled", True)), "source": "uproject"}
        except (OSError, ValueError) as e:
            out["errors"].append({"where": "uproject", "error": str(e)})
        src = up.parent / "Source"
        if src.is_dir():
            for target in sorted(src.glob("*.Target.cs")):
                try:
                    m = re.search(r"BuildSettingsVersion\.(V\d+)", target.read_text(encoding="utf-8-sig"))
                except OSError:
                    continue
                if m:
                    out["build_settings_version"] = m.group(1)
                    break
    else:
        out["errors"].append({"where": "uproject", "error": "missing"})
    cfg = Path(config or (ROOT / "project.yaml"))
    if pin in ("5.7", "5.8") and cfg.is_file():
        try:
            out["allowlist"] = sorted(engine_plugins(cfg, pin))
        except OSError as e:
            out["errors"].append({"where": "project.yaml", "error": str(e)})
    return out


def grep_cpp(engine_root, cap=FILE_CAP):
    root = Path(engine_root) if engine_root else None
    out = {"schema": "ccgs.cpp_symbols/1", "present": {}, "errors": [], "capped": False}
    if root is None or not root.is_dir():
        out["errors"].append({"where": "engine_root", "error": "not provided or missing"})
        out["present"] = None
        return out
    found = {n: False for n in CPP_NAMES}
    n = 0
    for folder in (root / "Engine" / "Source", root):
        if not folder.is_dir():
            continue
        for p in folder.rglob("*"):
            if p.suffix.lower() not in (".h", ".hpp", ".cs"):
                continue
            n += 1
            if n > cap:
                out["capped"] = True
                out["errors"].append({"where": "grep", "error": "cap reached"})
                break
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for name in CPP_NAMES:
                if not found[name] and name in text:
                    found[name] = True
        if out["capped"]:
            break
    out["present"] = found
    return out


def merge_truth(pin, python=None, mcp=None, host=None, cpp=None):
    sources, missing = {}, []

    def mark(name, ok):
        sources[name] = {"status": "ok" if ok else "missing"}
        if not ok:
            missing.append(name)

    mark("mcp_toolsets", bool(mcp and (mcp.get("mcp_toolsets") or mcp.get("tools"))))
    mark("python_api", bool(python and (python.get("modules") or python.get("engine_version"))))
    mark("host_plugins", bool(host and (host.get("plugins") or host.get("allowlist"))))
    mark("cpp_symbols", bool(cpp and isinstance(cpp.get("present"), dict)))
    if pin == "5.7" and "mcp_toolsets" in missing:
        pass
    t = {
        "truth_version": "0.1",
        "built_at": time.time(),
        "engine": {
            "pin": pin,
            "version": (python or {}).get("engine_version"),
            "python_version": (python or {}).get("python_version"),
            "build_settings_version": (host or {}).get("build_settings_version"),
        },
        "python_api": (python or {}).get("modules") or {},
        "unreal_functions": (python or {}).get("unreal_functions") or [],
        "missing_modules": (python or {}).get("missing_modules") or [],
        "mcp_toolsets": (mcp or {}).get("mcp_toolsets") or (mcp or {}).get("tools") or {},
        "plugins": (host or {}).get("plugins") or {},
        "allowlist": (host or {}).get("allowlist") or [],
        "cpp_symbols": cpp if cpp and cpp.get("present") is not None else {},
        "transport": {
            "python": "ue_run.py python",
            "mcp": "5.8 list_toolsets/describe_toolset only",
            "calls_serial_on_game_thread": True,
        },
        "sources": sources,
        "missing_sources": missing,
        "confidence": "full" if not missing else "partial",
    }
    t["truth_hash"] = truth_hash(t)
    return t


def load_json(path):
    if not path:
        return None
    p = Path(path)
    if not p.is_file():
        return None
    return json.loads(p.read_text(encoding="utf-8-sig"))


def gate_status(skill, *, pin=None, truth=None, plugins=None, catalog=None):
    """OK / DEGRADED / UNSUPPORTED for a catalog skill. Does not open SKILL.md."""
    import skill_index as SI
    idx = catalog or SI.load()
    name = SI.canonical(skill, idx)
    e = idx.get(name)
    if not e:
        return "UNSUPPORTED"
    engines = e.get("engine") or []
    if pin and pin not in engines:
        return "UNSUPPORTED"
    plug = e.get("plugin") or "none"
    if plugins is not None and plug != "none" and plug not in plugins:
        return "DEGRADED"
    if not truth:
        return "OK"
    missing = set(truth.get("missing_sources") or [])
    kinds = set(e.get("content_kind") or [])
    if "python_api" in missing and "python" in kinds:
        return "DEGRADED"
    if pin == "5.7" and "mcp_toolsets" in missing and name in ("ue-unreal-mcp", "ue-mcp-agent-skills", "ue-mcp-live-operations"):
        return "UNSUPPORTED"
    if "mcp_toolsets" in missing and name.startswith("ue-mcp"):
        return "DEGRADED"
    return "OK"


def _dump(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pin")
    p.add_argument("--script", required=True)
    p.add_argument("--by", required=True)
    p = sub.add_parser("check")
    p.add_argument("--script", required=True)
    p = sub.add_parser("extract")
    p.add_argument("--log", required=True)
    p = sub.add_parser("merge")
    p.add_argument("--pin", required=True, choices=["5.7", "5.8"])
    p.add_argument("--python")
    p.add_argument("--mcp")
    p.add_argument("--uproject")
    p.add_argument("--cpp")
    p.add_argument("--config", default=str(ROOT / "project.yaml"))
    p.add_argument("--out")
    p = sub.add_parser("grep-cpp")
    p.add_argument("--engine-root", required=True)
    p.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "pin":
        r = pin_script(a.script, a.by)
        _dump(r)
        return 0 if r["ok"] else (2 if r["reason"] != "PIN_REQUIRES_USER" else 1)
    if a.cmd == "check":
        r = check_pin(a.script)
        _dump(r)
        return 0 if r["ok"] else 3
    if a.cmd == "extract":
        text = Path(a.log).read_text(encoding="utf-8", errors="replace")
        found = extract_truth(text)
        if found is None:
            print("no CCGS_TRUTH_JSON sentinel", file=sys.stderr)
            return 1
        _dump(found)
        return 0
    if a.cmd == "grep-cpp":
        r = grep_cpp(a.engine_root)
        if a.out:
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.out).write_text(json.dumps(r, indent=2) + "\n", encoding="utf-8")
        _dump(r)
        return 0 if r.get("present") is not None else 3
    host = collect_host(a.uproject, a.pin, a.config) if (a.uproject or a.config) else None
    if a.uproject is None and a.config:
        host = collect_host(None, a.pin, a.config)
    t = merge_truth(a.pin, load_json(a.python), load_json(a.mcp), host, load_json(a.cpp))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(t, indent=2) + "\n", encoding="utf-8")
    _dump(t)
    return 0


if __name__ == "__main__":
    sys.exit(main())

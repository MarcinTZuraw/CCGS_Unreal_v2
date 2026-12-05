# Probe for `python tools/ue_run.py python --script tools/ccgs_probe_python_truth.py`.
# Prints one CCGS_TRUTH_JSON: object. Pin the file before a live editor run.
# Safe to import outside Unreal: missing `unreal` is recorded, not guessed.

from __future__ import annotations

import json
import sys

SENTINEL = "CCGS_TRUTH_JSON:"


def probe():
    out = {
        "schema": "ccgs.python_truth/1",
        "engine_version": None,
        "python_version": "%s.%s.%s" % sys.version_info[:3],
        "modules": {},
        "unreal_functions": [],
        "missing_modules": [],
    }
    try:
        import unreal  # noqa: F401
    except ImportError:
        out["missing_modules"].append("unreal")
        return out
    out["modules"]["unreal"] = True
    names = []
    for attr in ("get_engine_version", "log", "EditorAssetLibrary", "SystemLibrary"):
        if hasattr(unreal, attr):
            names.append(attr)
    out["unreal_functions"] = names
    getter = getattr(unreal, "get_engine_version", None)
    if callable(getter):
        try:
            out["engine_version"] = str(getter())
        except Exception:
            out["engine_version"] = None
    return out


def main():
    payload = json.dumps(probe(), separators=(",", ":"), ensure_ascii=False)
    print(SENTINEL + payload)
    try:
        import unreal
        unreal.log(SENTINEL + payload)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Show which installed Unreal Engine the project's engine.version selects (read-only).

engine.version in project.yaml ("5.7" -> UE 5.7.4, "5.8" -> UE 5.8.4) picks the pin. The install path is
never stored in the repo; it comes from, in order: --ue-root, UE_ROOT, UE_ROOT_5_7 / UE_ROOT_5_8, then
engine.path_5_7 / engine.path_5_8 / engine.path in the gitignored project.local.yaml, then project.yaml.
The engine's Engine/Build/Build.version and an optional .uproject EngineAssociation are checked against
the pin. Exit 0 = consistent, 3 = NOT ASSESSED (no engine, no editor binary or a mismatch), 2 = usage.
Nothing is written and no engine process is started.
"""
import argparse
import json
from pathlib import Path
import sys

import ue_cmd_common as common

ROOT = Path(__file__).resolve().parent.parent


def report(config, ue_root=None, uproject=None):
    version = common.engine_version(config)
    out = dict(engine_version=version, pin=common.PINS.get(version), engine_root=None, engine_build=None,
               editor_cmd=None, engine_association=None, exit_code=3, verdict="NOT ASSESSED", message="")
    if version is None:
        out["message"] = "engine.version in project.yaml must be \"5.7\" or \"5.8\""
        return out
    try:
        root = common.resolve_engine_root(ue_root, config)
    except (ValueError, OSError) as exc:
        out["message"] = "engine configuration: " + str(exc)
        return out
    if root is None:
        out["message"] = ("no engine for %s: set UE_ROOT_%s or engine.path_%s in project.local.yaml"
                          % (version, version.replace(".", "_"), version.replace(".", "_")))
        return out
    out["engine_root"] = str(root)
    exe = Path(root) / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    out["editor_cmd"] = str(exe) if exe.is_file() else None
    out["engine_build"] = common.engine_build_version(root)
    assoc = common.engine_association(uproject) if uproject else ""
    out["engine_association"] = assoc or None
    mismatch = common.pin_mismatch(version, out["engine_build"], assoc)
    if mismatch:
        out["message"] = mismatch
    elif out["engine_build"] is None:
        out["message"] = "Engine/Build/Build.version not readable under " + str(root)
    elif out["editor_cmd"] is None:
        out["message"] = "no UnrealEditor-Cmd.exe under " + str(root)
    else:
        note = "" if out["engine_build"] == out["pin"] else " (hotfix differs from the approved pin %s)" % out["pin"]
        out.update(exit_code=0, verdict="CONSISTENT", message="engine %s matches engine.version %s%s"
                   % (out["engine_build"], version, note))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--config", default=str(ROOT / "project.yaml"))
    p.add_argument("--ue-root")
    p.add_argument("--uproject", help="optional .uproject whose EngineAssociation must match engine.version")
    a = p.parse_args(argv)
    if a.uproject and not (a.uproject.lower().endswith(".uproject") and Path(a.uproject).is_file()):
        print(json.dumps(dict(exit_code=2, verdict="USAGE", message="--uproject must name an existing .uproject")))
        return 2
    out = report(a.config, a.ue_root, a.uproject)
    print(json.dumps(out, indent=2))
    return out["exit_code"]


if __name__ == "__main__":
    sys.exit(main())

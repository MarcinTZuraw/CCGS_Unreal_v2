#!/usr/bin/env python3
"""Print the approved engine pins (UE 5.7.4 and UE 5.8.4) and the project line. Does not change them."""
from __future__ import annotations

import re
import sys
from pathlib import Path


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    print("pin: kit root not found", file=sys.stderr)
    return None


def engine_version(text):
    in_engine = False
    for line in text.splitlines():
        if line.startswith("engine:"):
            in_engine = True
            continue
        if in_engine and line and not line[0].isspace():
            break
        if in_engine:
            m = re.match(r'\s+version:\s*"([^"]+)"', line)
            if m:
                return m.group(1)
    return ""


def main():
    root = find_root()
    if root is None:
        return 2
    project = (root / "project.yaml").read_text(encoding="utf-8")
    version = (root / "docs" / "engine-reference" / "unreal" / "VERSION.md").read_text(encoding="utf-8")
    got = engine_version(project)
    lines = {"5.7": "5.7.4", "5.8": "5.8.4"}
    print("approved pins: Unreal Engine 5.7.4 and Unreal Engine 5.8.4")
    if "Unreal Engine **5.7.4**" not in version or "Unreal Engine **5.8.4**" not in version:
        print("pin: VERSION.md must name both pins, Unreal Engine **5.7.4** and **5.8.4**", file=sys.stderr)
        return 1
    if got not in lines:
        print("pin: project.yaml engine.version must be \"5.7\" or \"5.8\", got %r" % got, file=sys.stderr)
        return 1
    print("project line: Unreal Engine %s (engine.version %s)" % (lines[got], got))
    uplugin = root / "Plugins" / "UnrealClaude" / "UnrealClaude.uplugin"
    if uplugin.is_file():
        declared = re.search(r'"EngineVersion"\s*:\s*"([^"]+)"', uplugin.read_text(encoding="utf-8"))
        if declared:
            print("plugin declares EngineVersion %s; that is not the pin" % declared.group(1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

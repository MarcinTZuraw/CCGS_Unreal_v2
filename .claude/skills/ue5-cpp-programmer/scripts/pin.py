#!/usr/bin/env python3
"""Print the approved engine pin. Does not change it."""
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
    print("approved pin: Unreal Engine %s" % got)
    if "Unreal Engine **5.8**" not in version or got != "5.8":
        print("pin: VERSION.md and project.yaml must both say 5.8", file=sys.stderr)
        return 1
    uplugin = root / "Plugins" / "UnrealClaude" / "UnrealClaude.uplugin"
    if uplugin.is_file():
        declared = re.search(r'"EngineVersion"\s*:\s*"([^"]+)"', uplugin.read_text(encoding="utf-8"))
        if declared:
            print("plugin declares EngineVersion %s; that is not the pin" % declared.group(1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

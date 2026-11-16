#!/usr/bin/env python3
"""Confirm UnrealClaude script auto-approve stays off. Does not edit the header."""
from __future__ import annotations

import sys
from pathlib import Path

HEADER = (
    "Plugins/UnrealClaude/Source/UnrealClaude/Public/UnrealClaudeSettings.h"
)


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    return None


def main():
    root = find_root()
    if root is None:
        print("consent: kit root not found", file=sys.stderr)
        return 2
    path = root / HEADER
    if not path.is_file():
        print("consent: settings header is not in this kit; leave auto-approve off in the editor")
        return 0
    text = path.read_text(encoding="utf-8")
    if "bAutoApproveScripts = false" not in text:
        print("consent: bAutoApproveScripts is not false", file=sys.stderr)
        return 1
    print("consent: bAutoApproveScripts stays false")
    return 0


if __name__ == "__main__":
    sys.exit(main())

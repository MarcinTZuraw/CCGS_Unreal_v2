#!/usr/bin/env python3
"""Check C++ identifiers named in UE skills against an installed engine tree (read-only).

Scans code spans of .claude/skills/ue-*/SKILL.md (and references/*.md) for identifiers such as UStateTreeComponent
or FInstancedStruct and looks them up in Engine/Source and Engine/Plugins of the engine selected by
--ue-root or project.yaml engine.version (same resolution as tools/ue_engine_path.py). A name that is present
is NOT proof that its signature or behaviour matches; a missing name is reported, never silently ignored.
Exit 0 = report written to stdout (JSON), 3 = NOT ASSESSED (no engine), 2 = usage. Nothing is written.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys

import ue_cmd_common as common

ROOT = Path(__file__).resolve().parent.parent
IDENT = re.compile(r"\b[UAFIET][A-Z][A-Za-z0-9_]{2,}\b")
SKIP_DIRS = {"Binaries", "Intermediate", "Content", "ThirdParty", "DerivedDataCache", "Saved"}
COMMON = {"TEXT", "TSubclassOf", "TObjectPtr", "TArray", "TMap", "TSet", "TWeakObjectPtr", "TSharedPtr", "TSoftObjectPtr",
          "TOptional", "TFunction", "UCLASS", "USTRUCT", "UENUM", "UFUNCTION", "UPROPERTY", "UINTERFACE", "TODO"}


def skill_identifiers(path):
    texts = [path.read_text(encoding="utf-8")]
    refs = path.parent / "references"
    if refs.is_dir():
        texts += [p.read_text(encoding="utf-8") for p in sorted(refs.glob("*.md"))]
    found = set()
    for t in texts:
        for span in re.findall(r"`([^`\n]+)`", t) + re.findall(r"(?s)```[a-zA-Z+#]*\n(.*?)```", t):
            found.update(IDENT.findall(span))
    return found - COMMON


def engine_tokens(root):
    tokens = set()
    tok = re.compile(rb"\b[UAFIET][A-Z][A-Za-z0-9_]{2,}\b")
    for base in (Path(root) / "Engine" / "Source", Path(root) / "Engine" / "Plugins"):
        for d, dirs, files in os.walk(base):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            for f in files:
                if f.endswith((".h", ".cpp", ".inl", ".ini", ".Build.cs")):
                    try:
                        with open(os.path.join(d, f), "rb") as fh:
                            tokens.update(t.decode("ascii", "replace") for t in tok.findall(fh.read()))
                    except OSError:
                        pass
    return tokens


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--config", default=str(ROOT / "project.yaml"))
    p.add_argument("--ue-root")
    p.add_argument("--skills-dir", default=str(ROOT / ".claude" / "skills"))
    p.add_argument("--skill", action="append", help="skill name (repeatable); default: every ue-* skill")
    a = p.parse_args(argv)
    skills_dir = Path(a.skills_dir)
    names = a.skill or sorted(d.name for d in skills_dir.glob("ue-*") if (d / "SKILL.md").is_file())
    missing_skills = [n for n in names if not (skills_dir / n / "SKILL.md").is_file()]
    if missing_skills:
        print(json.dumps(dict(exit_code=2, verdict="USAGE", message="unknown skill: " + ", ".join(missing_skills))))
        return 2
    try:
        root = common.resolve_engine_root(a.ue_root, a.config)
    except (ValueError, OSError) as exc:
        root, why = None, "engine configuration: " + str(exc)
    else:
        why = "no engine: pass --ue-root or set UE_ROOT_5_7 / UE_ROOT_5_8 (see tools/ue_engine_path.py)"
    if root is None or not (Path(root) / "Engine").is_dir():
        print(json.dumps(dict(exit_code=3, verdict="NOT ASSESSED", message=why if root is None else "no Engine folder under " + str(root))))
        return 3
    tokens = engine_tokens(root)
    report = dict(exit_code=0, engine_root=str(root), engine_build=common.engine_build_version(root),
                  engine_version=common.engine_version(a.config), skills={})
    for n in names:
        ids = skill_identifiers(skills_dir / n / "SKILL.md")
        miss = sorted(i for i in ids if i not in tokens)
        report["skills"][n] = dict(checked=len(ids), missing=miss)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

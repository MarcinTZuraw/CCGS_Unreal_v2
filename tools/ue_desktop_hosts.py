#!/usr/bin/env python3
"""Desktop host commands for UE 5.7.4 and 5.8.4.

Editor paths are the ones UnrealBuildTool writes in
Engine/Source/Programs/UnrealBuildTool/System/HotReload.cs:
Win64 UnrealEditor-Cmd.exe, Mac UnrealEditor.app/Contents/MacOS/UnrealEditor,
Linux UnrealEditor with no extension.

probe() reports which of those files exist under an engine root. It does not
launch an editor. On the Windows launcher installs, the Linux build script and
both foreign editors are absent; the test records that.

Usage: python tools/ue_desktop_hosts.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ue_cmd_common as common  # noqa: E402

# Relative to the engine root. Development editor, base name UnrealEditor.
COMMANDS = {
    "Windows": {
        "build": "Engine/Build/BatchFiles/Build.bat",
        "platform": "Win64",
        "editor": "Engine/Binaries/Win64/UnrealEditor-Cmd.exe",
        "uat": "Engine/Build/BatchFiles/RunUAT.bat",
        "cook_platform": "Win64",
    },
    "Linux": {
        "build": "Engine/Build/BatchFiles/Linux/Build.sh",
        "platform": "Linux",
        "editor": "Engine/Binaries/Linux/UnrealEditor",
        "uat": "Engine/Build/BatchFiles/RunUAT.sh",
        "cook_platform": "Linux",
        "setup": "Engine/Build/BatchFiles/Linux/SetupEnvironment.sh",
    },
    "Mac": {
        "build": "Engine/Build/BatchFiles/Mac/Build.sh",
        "platform": "Mac",
        "editor": "Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor",
        "uat": "Engine/Build/BatchFiles/RunUAT.sh",
        "cook_platform": "Mac",
        "setup": "Engine/Build/BatchFiles/Mac/SetupEnvironment.sh",
    },
}

HOTRELOAD = "Engine/Source/Programs/UnrealBuildTool/System/HotReload.cs"
# Substrings HotReload.cs uses while assembling the editor path. Both pins.
HOTRELOAD_MARKERS = (
    'Binaries", "Win64"',
    'Binaries", "Mac"',
    '.app/Contents/MacOS/',
    'Binaries", "Linux"',
)
RUNUBT = "Engine/Build/BatchFiles/RunUBT.sh"
RUNUBT_MARKERS = (
    "Linux/SetupEnvironment.sh",
    "Mac/SetupEnvironment.sh",
)


def editor_path(host, configuration="Development"):
    """Development keeps the name UnrealEditor. Other configurations insert the platform and the configuration, as HotReload.cs does."""
    spec = COMMANDS[host]
    if configuration == "Development":
        return spec["editor"]
    parent = {
        "Windows": "Engine/Binaries/Win64",
        "Linux": "Engine/Binaries/Linux",
        "Mac": "Engine/Binaries/Mac",
    }[host]
    name = "UnrealEditor-%s-%s" % (spec["platform"], configuration)
    if host == "Windows":
        return parent + "/" + name + ".exe"
    if host == "Mac":
        return parent + "/" + name + ".app/Contents/MacOS/" + name
    return parent + "/" + name


def probe(root):
    """Which command files exist. Missing means this tree cannot run that host's editor."""
    root = os.path.abspath(root)
    present = {}
    for host, spec in COMMANDS.items():
        for key in ("build", "editor", "uat", "setup"):
            rel = spec.get(key)
            if not rel:
                continue
            present["%s:%s" % (host, key)] = os.path.isfile(os.path.join(root, *rel.split("/")))
    hr = os.path.join(root, *HOTRELOAD.split("/"))
    text = ""
    if os.path.isfile(hr):
        with open(hr, encoding="utf-8", errors="replace") as f:
            text = f.read()
    ubt = os.path.join(root, *RUNUBT.split("/"))
    ubt_text = ""
    if os.path.isfile(ubt):
        with open(ubt, encoding="utf-8", errors="replace") as f:
            ubt_text = f.read()
    return {
        "root": root,
        "present": present,
        "hotreload_markers": {m: m in text for m in HOTRELOAD_MARKERS},
        "runubt_markers": {m: m in ubt_text for m in RUNUBT_MARKERS},
    }


def installed_roots():
    """5.7 and 5.8 roots from the machine-local binding. A missing root is omitted."""
    local = os.path.join(ROOT, "project.local.yaml")
    config = os.path.join(ROOT, "project.yaml")
    out = {}
    for pin in ("5.7", "5.8"):
        root = None
        for candidate in (local, config):
            try:
                found = common.engine_root(None, candidate, pin)
            except (ValueError, OSError):
                found = None
            if found is not None and os.path.isdir(found):
                root = found
                break
        if root is not None:
            out[common.PINS[pin]] = str(root)
    return out


def main(argv=None):
    roots = installed_roots()
    report = {version: probe(root) for version, root in roots.items()}
    json.dump({"commands": COMMANDS, "installs": report}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if report else 1


if __name__ == "__main__":
    sys.exit(main())

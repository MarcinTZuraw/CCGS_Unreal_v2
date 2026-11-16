#!/usr/bin/env python3
"""Install the UnrealClaude MCP bridge. Does not compile the editor plugin.

The plugin source is already at Plugins/UnrealClaude (MIT, Natfii/UnrealClaude,
commit recorded in Plugins/unrealclaude-pin.json). UnrealClaude.uplugin declares
EngineVersion 5.7.0. This script does not edit that file and does not change the
project pin in docs/engine-reference/unreal/VERSION.md.

Compiling needs Unreal Engine 5.7 (RunUAT BuildPlugin). This script never
downloads an engine. Script auto-approve stays at the upstream default (off).

    python tools/install_unrealclaude.py --check
    python tools/install_unrealclaude.py
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN_PATH = ROOT / "Plugins" / "unrealclaude-pin.json"
PLUGIN = ROOT / "Plugins" / "UnrealClaude"
UPLUGIN = PLUGIN / "UnrealClaude.uplugin"
BRIDGE = PLUGIN / "Resources" / "mcp-bridge"
MCP = ROOT / ".mcp.json"
SETTINGS = PLUGIN / "Source" / "UnrealClaude" / "Public" / "UnrealClaudeSettings.h"
ROUTER = BRIDGE / "tool-router.js"


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def check():
    errors = []
    if not PIN_PATH.is_file():
        return ["missing %s" % PIN_PATH.relative_to(ROOT)]
    pin = load_json(PIN_PATH)
    if pin.get("engine_version_declared") != "5.7.0":
        errors.append("pin engine_version_declared must stay 5.7.0")
    if len(pin.get("commit") or "") != 40 or len((pin.get("bridge") or {}).get("commit") or "") != 40:
        errors.append("pin commits must be full git SHAs")
    if not UPLUGIN.is_file():
        errors.append("missing UnrealClaude.uplugin")
    else:
        declared = load_json(UPLUGIN).get("EngineVersion")
        if declared != pin.get("engine_version_declared"):
            errors.append("uplugin EngineVersion %s does not match the pin" % declared)
        if load_json(UPLUGIN).get("VersionName") != pin.get("plugin_version"):
            errors.append("uplugin VersionName does not match the pin")
    index = BRIDGE / "index.js"
    if not index.is_file():
        errors.append("missing mcp-bridge/index.js")
    if not (PLUGIN / "LICENSE").is_file():
        errors.append("missing plugin LICENSE")
    if not (BRIDGE / "LICENSE").is_file():
        errors.append("missing bridge LICENSE")
    if SETTINGS.is_file():
        text = SETTINGS.read_text(encoding="utf-8")
        if "bAutoApproveScripts = false" not in text:
            errors.append("bAutoApproveScripts must stay false")
    else:
        errors.append("missing UnrealClaudeSettings.h")
    if ROUTER.is_file():
        router = ROUTER.read_text(encoding="utf-8")
        for name in ("execute_script", "run_console_command"):
            if '"%s"' % name not in router:
                errors.append("tool-router.js no longer names %s" % name)
    else:
        errors.append("missing tool-router.js")
    if not MCP.is_file():
        errors.append("missing .mcp.json")
    else:
        args = ((load_json(MCP).get("mcpServers") or {}).get("unrealclaude") or {}).get("args") or []
        if not args or not (ROOT / args[0]).is_file():
            errors.append(".mcp.json does not point at the bridge")
        env = ((load_json(MCP).get("mcpServers") or {}).get("unrealclaude") or {}).get("env") or {}
        if env.get("UNREAL_MCP_URL") != "http://localhost:3000":
            errors.append("UNREAL_MCP_URL must stay http://localhost:3000")
    return errors


def npm_install():
    npm = shutil.which("npm")
    if not npm:
        print("node/npm is not installed (need Node 18+).", file=sys.stderr)
        return 2
    proc = subprocess.run([npm, "install"], cwd=str(BRIDGE))
    return proc.returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description="Install the UnrealClaude MCP bridge.")
    ap.add_argument("--check", action="store_true", help="verify the pin and files, do not run npm")
    args = ap.parse_args(argv)
    errors = check()
    if errors:
        for err in errors:
            print("unrealclaude: %s" % err, file=sys.stderr)
        return 1
    print("unrealclaude: source pin %s, plugin declares EngineVersion 5.7.0" % load_json(PIN_PATH)["commit"][:12])
    print("unrealclaude: project engine pins stay UE 5.7.4 and UE 5.8.4. This script does not compile the editor plugin.")
    if args.check:
        print("unrealclaude: check ok")
        return 0
    code = npm_install()
    if code != 0:
        return code
    print("unrealclaude: MCP bridge dependencies installed. The editor HTTP server starts only when Unreal is open.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

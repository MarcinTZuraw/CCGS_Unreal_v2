#!/usr/bin/env python3
"""Check the Blender 5.2 MCP pin and the CCGS modeling entry. Does not launch Blender."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN_PATH = ROOT / "third_party" / "blender-mcp-pin.json"
MANIFEST = ROOT / "third_party" / "blender_mcp" / "addon" / "blender_mcp_addon" / "blender_manifest.toml"
MCP = ROOT / ".mcp.json"
TOOLCHAIN = ROOT / "production" / "toolchain.json"


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def version_tuple(text):
    return tuple(int(part) for part in text.split("."))


def manifest_min():
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.startswith("blender_version_min"):
            return line.split("=", 1)[1].strip().strip('"')
    return ""


def check():
    errors = []
    if not PIN_PATH.is_file():
        return ["missing blender-mcp pin"]
    pin = load_json(PIN_PATH)
    if pin.get("blender_version_requested") != "5.2":
        errors.append("requested Blender version must stay 5.2")
    if pin.get("blender_version_min") != "5.1.0":
        errors.append("pin blender_version_min must stay 5.1.0")
    if len(pin.get("commit") or "") != 40:
        errors.append("pin commit must be a full git SHA")
    got = manifest_min()
    if got != pin.get("blender_version_min"):
        errors.append("addon manifest min %s does not match the pin" % got)
    elif version_tuple("5.2") < version_tuple(got):
        errors.append("Blender 5.2 is older than the addon minimum")
    if not (ROOT / "third_party" / "blender_mcp" / "mcp" / "pyproject.toml").is_file():
        errors.append("missing blender-mcp server")
    else:
        spec = (ROOT / "third_party" / "blender_mcp" / "mcp" / "pyproject.toml").read_text(encoding="utf-8")
        if "mcp[cli]>=1.2.0,<2" not in spec:
            errors.append("mcp dependency must stay below 2 so FastMCP still imports")
    cfg = load_json(MCP)
    blender = (cfg.get("mcpServers") or {}).get("blender") or {}
    args = blender.get("args") or []
    if blender.get("command") != "uv" or "third_party/blender_mcp/mcp" not in args or "blender-mcp" not in args:
        errors.append(".mcp.json does not launch the pinned blender-mcp server")
    if (blender.get("env") or {}).get("BLENDER_MCP_PORT") != "9876":
        errors.append("BLENDER_MCP_PORT must stay 9876")
    entry = next(e for e in load_json(TOOLCHAIN)["entries"] if e["id"] == "modeling")
    if entry.get("program") != "Blender 5.2":
        errors.append("modeling program must be Blender 5.2")
    if entry.get("login_confirmed") is True or entry.get("status") == "ready":
        errors.append("modeling must stay unconfirmed until Blender 5.2 is open")
    if set(entry.get("owner_agents") or []) != {"art-director", "level-designer", "technical-artist"}:
        errors.append("modeling owners must be the world-department Blender agents")
    concept = next(e for e in load_json(TOOLCHAIN)["entries"] if e["id"] == "concept-art")
    if concept.get("program") != "Blender 5.2" or concept.get("license") != "free":
        errors.append("concept-art must be free Blender 5.2, the stand-in for OpenRouter")
    if concept.get("login_confirmed") is True or concept.get("status") == "ready":
        errors.append("concept-art must stay unconfirmed until Blender 5.2 is open")
    if set(concept.get("owner_agents") or []) != {"art-director"}:
        errors.append("concept-art owner must stay art-director")
    for server in (cfg.get("mcpServers") or {}):
        if "openrouter" in server.lower():
            errors.append("OpenRouter must not be an MCP server")
    for row in load_json(TOOLCHAIN)["entries"]:
        if "openrouter" in (row.get("program") or "").lower():
            errors.append("OpenRouter must not be a toolchain program")
    truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
    if "OpenRouter nie wchodzi w skład zestawu" not in truth:
        errors.append("PROJECT_TRUTH must say OpenRouter is outside the kit")
    return errors


def main(argv=None):
    errors = check()
    if errors:
        for err in errors:
            print("blender-mcp: %s" % err, file=sys.stderr)
        return 1
    print("blender-mcp: Blender 5.2 is inside addon minimum %s" % manifest_min())
    print("blender-mcp: CCGS modeling entry is assigned and login is not confirmed")
    if shutil.which("blender") is None:
        print("blender-mcp: blender binary is not on PATH")
    if shutil.which("uv") is None:
        print("blender-mcp: uv is not on PATH; Claude Code needs it to start the server")
    return 0


if __name__ == "__main__":
    sys.exit(main())

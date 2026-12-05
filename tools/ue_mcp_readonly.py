#!/usr/bin/env python3
"""Read-only Unreal 5.8 MCP helper. Stdlib HTTP. No FastAPI.

Official tool-search surface: list_toolsets, describe_toolset, call_tool.
Unknown inner tools fail closed. Write/import/spawn/execute-python names are denied
even when described. Does not start the editor.

  python tools/ue_mcp_readonly.py describe --url http://127.0.0.1:8000/mcp --toolset NAME
  python tools/ue_mcp_readonly.py call --url URL --toolset NAME --tool NAME [--args JSON]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

ALLOWED_META = ("list_toolsets", "describe_toolset", "call_tool")
DENY_SUBSTR = (
    "execute", "write", "delete", "import", "spawn", "python",
    "runtests", "save", "create", "move", "remove",
)


class Denied(Exception):
    def __init__(self, reason, detail=None):
        super().__init__(reason)
        self.reason = reason
        self.detail = detail or {}


def deny_inner(name):
    n = (name or "").lower()
    if not n:
        return "FAIL_CLOSED_UNKNOWN_TOOL"
    for s in DENY_SUBSTR:
        if s in n:
            return "FAIL_CLOSED_DENIED_TOOL"
    return None


def authorize(meta, toolset=None, inner=None, described=None):
    if meta not in ALLOWED_META:
        raise Denied("FAIL_CLOSED_UNKNOWN_TOOL", {"meta": meta})
    if meta in ("list_toolsets", "describe_toolset"):
        return {"decision": "ALLOW", "meta": meta}
    reason = deny_inner(inner)
    if reason:
        raise Denied(reason, {"toolset": toolset, "tool": inner})
    if described is not None:
        tools = described if isinstance(described, (list, tuple, set)) else []
        names = set()
        for t in tools:
            if isinstance(t, str):
                names.add(t)
            elif isinstance(t, dict) and t.get("name"):
                names.add(t["name"])
        if inner not in names:
            raise Denied("FAIL_CLOSED_UNKNOWN_TOOL", {"toolset": toolset, "tool": inner})
    return {"decision": "ALLOW", "meta": meta, "toolset": toolset, "tool": inner}


def rpc(url, method, params=None, timeout=60):
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            code = resp.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        return {"http": e.code, "error": raw[:1000]}
    except urllib.error.URLError as e:
        return {"http": 0, "error": str(e)}
    parsed = None
    try:
        parsed = json.loads(raw)
    except ValueError:
        for line in raw.splitlines():
            line = line.strip()
            if line.startswith("data:"):
                payload = line[5:].strip()
                if payload and payload != "[DONE]":
                    try:
                        parsed = json.loads(payload)
                        break
                    except ValueError:
                        continue
    return {"http": code, "raw": parsed if parsed is not None else raw[:1000]}


def jsonrpc_error(reason, detail, req_id=1):
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32001, "message": "CCGS MCP guard denied", "data": {"reason": reason, **detail}},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default="http://127.0.0.1:8000/mcp")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("describe")
    p.add_argument("--toolset", required=True)
    p = sub.add_parser("call")
    p.add_argument("--toolset", required=True)
    p.add_argument("--tool", required=True)
    p.add_argument("--args", default="{}")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "list":
            authorize("list_toolsets")
            out = rpc(a.url, "tools/call", {"name": "list_toolsets", "arguments": {}})
        elif a.cmd == "describe":
            authorize("describe_toolset")
            out = rpc(a.url, "tools/call", {"name": "describe_toolset", "arguments": {"toolset_name": a.toolset}})
        else:
            args = json.loads(a.args)
            described = None
            desc = rpc(a.url, "tools/call", {"name": "describe_toolset", "arguments": {"toolset_name": a.toolset}})
            parsed = desc.get("raw") if isinstance(desc, dict) else None
            if isinstance(parsed, dict):
                result = parsed.get("result", parsed)
                if isinstance(result, dict):
                    described = result.get("tools") or result.get("tool_names")
            authorize("call_tool", a.toolset, a.tool, described)
            out = rpc(a.url, "tools/call", {
                "name": "call_tool",
                "arguments": {"toolset_name": a.toolset, "tool_name": a.tool, "arguments": args},
            })
    except Denied as e:
        print(json.dumps(jsonrpc_error(e.reason, e.detail), indent=2))
        return 1
    print(json.dumps(out, indent=2, default=str)[:8000])
    return 0 if isinstance(out, dict) and out.get("http") == 200 else 1


if __name__ == "__main__":
    sys.exit(main())

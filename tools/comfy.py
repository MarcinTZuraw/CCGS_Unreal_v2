#!/usr/bin/env python3
"""ComfyUI runner (local only). Queues an API-format workflow from
tools/comfy/workflows/ on a LOCAL ComfyUI, waits for it and reports output paths.

  python tools/comfy.py list
  python tools/comfy.py check [--port 8000]
  python tools/comfy.py run <workflow> [--set 6.text="..."] [--port 8000] [--timeout 1800] [--json]

Never starts ComfyUI, never talks to anything but 127.0.0.1/localhost/::1.
Exit: 0 ok, 1 workflow failed, 2 usage/refused, 3 ComfyUI not reachable (start it yourself).
"""
import argparse, json, sys, time, uuid, urllib.request, urllib.error
from pathlib import Path

WF_DIR = Path(__file__).resolve().parent / "comfy" / "workflows"
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
DEFAULT_PORT = 8000  # Comfy Desktop; plain ComfyUI uses 8188


class Refused(Exception):
    pass


def check_host(host):
    if (host or "").strip().lower().strip("[]") not in LOCAL_HOSTS:
        raise Refused(f"host '{host}' refused: comfy.py talks only to a local ComfyUI ({', '.join(sorted(LOCAL_HOSTS))})")
    return host.strip("[]")


def base_url(host, port):
    h = check_host(host)
    return f"http://[{h}]:{int(port)}" if ":" in h else f"http://{h}:{int(port)}"


def _http(url, data=None, timeout=10):
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"} if body else {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8") or "null")


def list_workflows():
    out = []
    for p in sorted(WF_DIR.glob("*.json")):
        meta = json.loads(p.read_text(encoding="utf-8")).get("_ccgs", {})
        out.append({"name": p.stem, "purpose": meta.get("purpose"), "owner": meta.get("owner"), "licence": meta.get("licence")})
    return out


def load_workflow(name):
    p = Path(name)
    if not p.suffix:
        p = WF_DIR / (name + ".json")
    if not p.is_file():
        raise FileNotFoundError(f"workflow not found: {name}")
    d = json.loads(p.read_text(encoding="utf-8"))
    return d.get("_ccgs", {}), d["prompt"] if "prompt" in d else d


def _coerce(v):
    try:
        return json.loads(v)
    except ValueError:
        return v


def apply_sets(prompt, sets):
    for s in sets or []:
        key, sep, val = s.partition("=")
        node, dot, inp = key.partition(".")
        if not sep or not dot or node not in prompt:
            raise ValueError(f"bad --set '{s}' (expected <node>.<input>=<value>, node must exist)")
        prompt[node]["inputs"][inp] = _coerce(val)
    return prompt


def collect_outputs(entry):
    paths = []
    for node, out in (entry.get("outputs") or {}).items():
        for kind, items in out.items():
            if not isinstance(items, list):
                continue
            for it in items:
                if isinstance(it, dict) and "filename" in it:
                    sub = it.get("subfolder") or ""
                    paths.append({"node": node, "kind": kind, "type": it.get("type", "output"),
                                  "path": (sub + "/" if sub else "") + it["filename"]})
    return paths


def run(name, host="127.0.0.1", port=DEFAULT_PORT, sets=None, timeout=1800, poll=1.0, http=_http, sleep=time.sleep, clock=time.monotonic):
    base = base_url(host, port)
    meta, prompt = load_workflow(name)
    apply_sets(prompt, sets)
    try:
        res = http(base + "/prompt", {"prompt": prompt, "client_id": "ccgs-" + uuid.uuid4().hex[:8]})
    except urllib.error.HTTPError as e:
        return 1, {"status": "rejected", "error": e.read().decode("utf-8", "replace")[:2000]}
    except (urllib.error.URLError, OSError) as e:
        return 3, {"status": "unreachable", "error": f"ComfyUI not reachable at {base} ({e}); start ComfyUI yourself, comfy.py never starts it"}
    if res.get("node_errors"):
        return 1, {"status": "rejected", "node_errors": res["node_errors"]}
    pid = res["prompt_id"]
    end = clock() + timeout
    while clock() < end:
        hist = http(f"{base}/history/{pid}")
        entry = (hist or {}).get(pid)
        if entry:
            st = entry.get("status") or {}
            if st.get("status_str") == "error":
                return 1, {"status": "error", "prompt_id": pid, "messages": st.get("messages")}
            if st.get("completed", True):
                return 0, {"status": "ok", "prompt_id": pid, "outputs": collect_outputs(entry),
                           "note": "paths are relative to ComfyUI's output directory", "licence": meta.get("licence")}
        sleep(poll)
    return 1, {"status": "timeout", "prompt_id": pid}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    for n in ("check", "run"):
        sp = sub.add_parser(n)
        sp.add_argument("--host", default="127.0.0.1")
        sp.add_argument("--port", type=int, default=DEFAULT_PORT)
        sp.add_argument("--json", action="store_true")
        if n == "run":
            sp.add_argument("workflow")
            sp.add_argument("--set", action="append", default=[])
            sp.add_argument("--timeout", type=float, default=1800)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "list":
            code, data = 0, {"workflows": list_workflows()}
        elif a.cmd == "check":
            base = base_url(a.host, a.port)
            try:
                code, data = 0, {"status": "ok", "system_stats": _http(base + "/system_stats")}
            except (urllib.error.URLError, OSError) as e:
                code, data = 3, {"status": "unreachable", "error": f"{base}: {e}"}
        else:
            code, data = run(a.workflow, a.host, a.port, a.set, a.timeout)
    except Refused as e:
        code, data = 2, {"status": "refused", "error": str(e)}
    except (ValueError, FileNotFoundError) as e:
        code, data = 2, {"status": "usage", "error": str(e)}
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())

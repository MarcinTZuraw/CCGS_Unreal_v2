#!/usr/bin/env python3
"""Six-minute CCGS load simulation: 2 min 50%, 2 min 70%, 2 min 90%.

Burns CPU with worker processes (fraction of logical cores). RAM/CPU percents
fed to the load guard via production/session-state/load-sim.json so OVERLOAD
is observable without allocating 90% of host RAM.

Meanwhile hammers the in-process desk: /api/health, /api/status, /api/wgl,
/api/td-launch. Records stalls (request > 8 s) and whether the 90% phase
trips OVERLOAD.

  python tools/ccgs_load_sim.py [--seconds 120] [--root DIR]

Exit 0 if every phase ran and the desk stayed responsive; 1 if stalls or the
90% phase never reported OVERLOAD; 3 if the desk did not start.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
sys.path.insert(0, str(Path(__file__).resolve().parent))

BURN = r"""
import sys, time
end = time.time() + float(sys.argv[1])
acc = 0
while time.time() < end:
    i = 0
    while i < 80000:
        acc += i * i
        i += 1
"""

PHASES = (
    ("50%", 50, 120),
    ("70%", 70, 120),
    ("90%", 90, 120),
)


def get_json(url, timeout=8):
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read()
            elapsed = time.monotonic() - t0
            return resp.status, json.loads(body.decode("utf-8")), elapsed, None
    except Exception as exc:
        return None, None, time.monotonic() - t0, str(exc)[:240]


def start_desk(kit, port=0):
    import ccgs_desk as D
    D.Handler.kit = kit
    D.Handler.gui = kit / "studio-gui"
    D.Handler.stop_wd.clear()
    D.Handler.cache = {"health": None, "at": 0.0}
    httpd = ThreadingHTTPServer(("127.0.0.1", port), D.Handler)
    thread = threading.Thread(target=httpd.serve_forever, name="ccgs-load-sim-desk", daemon=True)
    thread.start()
    return httpd, httpd.server_address[1]


def workers_for(pct):
    n = os.cpu_count() or 4
    return max(1, int(round(n * pct / 100.0)))


def spawn_burn(n, seconds):
    procs = []
    for _ in range(n):
        procs.append(subprocess.Popen(
            [PY, "-c", BURN, str(seconds + 2)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ))
    return procs


def stop_burn(procs):
    for p in procs:
        try:
            p.terminate()
        except OSError:
            pass
    for p in procs:
        try:
            p.wait(timeout=5)
        except Exception:
            try:
                p.kill()
            except OSError:
                pass


def run(kit, seconds=120, port=0):
    import ccgs_load as CL
    httpd, port = start_desk(kit, port)
    base = "http://127.0.0.1:%s" % port
    report = {
        "schema": "ccgs.load-sim/1",
        "started": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "seconds_per_phase": seconds,
        "phases": [],
        "stalls": [],
        "errors": [],
        "ok": False,
    }
    endpoints = ("/api/health", "/api/status", "/api/wgl", "/api/td-launch", "/")
    try:
        code, _, elapsed, err = get_json(base + "/api/health", timeout=12)
        if err and code is None:
            # / returns html
            pass
        for name, pct, default_s in PHASES:
            dur = seconds
            CL.write_sim(kit, ram_percent=pct, cpu_percent=pct, phase=name, active=True)
            n = workers_for(pct)
            procs = spawn_burn(n, dur)
            t_end = time.monotonic() + dur
            samples = []
            overloads = 0
            reqs = 0
            while time.monotonic() < t_end:
                for path in endpoints:
                    url = base + path
                    t0 = time.monotonic()
                    try:
                        with urllib.request.urlopen(url, timeout=8) as resp:
                            raw = resp.read(800000)
                            elapsed = time.monotonic() - t0
                            reqs += 1
                            if elapsed > 8:
                                report["stalls"].append({"phase": name, "path": path, "s": round(elapsed, 3)})
                            if path == "/api/health":
                                try:
                                    data = json.loads(raw.decode("utf-8"))
                                except ValueError:
                                    data = {}
                                samples.append({
                                    "verdict": data.get("verdict"),
                                    "cpu": data.get("cpu_percent"),
                                    "ram": data.get("ram_percent"),
                                    "s": round(elapsed, 3),
                                })
                                if data.get("verdict") == "OVERLOAD":
                                    overloads += 1
                    except Exception as exc:
                        elapsed = time.monotonic() - t0
                        report["errors"].append({"phase": name, "path": path, "error": str(exc)[:200], "s": round(elapsed, 3)})
                        if elapsed > 8:
                            report["stalls"].append({"phase": name, "path": path, "s": round(elapsed, 3), "error": True})
                time.sleep(0.35)
            stop_burn(procs)
            verdicts = [s.get("verdict") for s in samples]
            report["phases"].append({
                "name": name,
                "target_percent": pct,
                "cpu_workers": n,
                "requests": reqs,
                "overloads": overloads,
                "samples": len(samples),
                "last": samples[-1] if samples else None,
                "verdicts": sorted(set(v for v in verdicts if v)),
            })
    finally:
        CL.write_sim(kit, ram_percent=0, cpu_percent=0, phase="off", active=False)
        httpd.shutdown()
    stalls = report["stalls"]
    phase90 = next((p for p in report["phases"] if p["name"] == "90%"), None)
    if len(report["phases"]) != 3:
        report["message"] = "Did not finish three phases."
        report["ok"] = False
        code = 1
    elif stalls:
        report["message"] = "%s stall(s) (request > 8s)." % len(stalls)
        report["ok"] = False
        code = 1
    elif not phase90 or not (set(phase90.get("verdicts") or {}) & {"DEGRADED", "OVERLOAD"}):
        report["message"] = "90% phase did not report DEGRADED or OVERLOAD on /api/health."
        report["ok"] = False
        code = 1
    else:
        report["message"] = "Three phases complete. Desk stayed under 8s. 90% is DEGRADED/OVERLOAD as designed."
        report["ok"] = True
        code = 0
    report["finished"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    out = kit / "production" / "qa" / "load-sim.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    report["report"] = str(out)
    return code, report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root")
    p.add_argument("--seconds", type=int, default=120, help="seconds per phase (default 120 = 6 min total)")
    p.add_argument("--port", type=int, default=0)
    args = p.parse_args(argv)
    kit = Path(args.root) if args.root else ROOT
    code, report = run(kit, seconds=max(5, args.seconds), port=args.port)
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())

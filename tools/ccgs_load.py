#!/usr/bin/env python3
"""Host load and live-step guard so CCGS does not pile agents onto a saturated machine.

Unreal project creation (UBT, editor, cook) already saturates CPU, GPU and RAM.
This tool does not throttle the engine. It stops extra CCGS work: a fourth live
agent step, a second heavy desk job, START while RAM is critically full.

  python tools/ccgs_load.py probe
  python tools/ccgs_load.py check [--agent NAME]
  python tools/ccgs_load.py heartbeat --root DIR

Exit 0 OK or DEGRADED (work may continue, slower); 3 OVERLOAD / STALL (do not
start another agent or heavy desk job). Stdlib only. GPU is NOT ASSESSED unless
nvidia-smi answers within 2 s.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIM_REL = Path("production") / "session-state" / "load-sim.json"
MAX_LIVE = int(os.environ.get("CCGS_MAX_LIVE_STEPS") or 3)
RAM_OVER = int(os.environ.get("CCGS_RAM_OVERLOAD") or 92)
CPU_OVER = int(os.environ.get("CCGS_CPU_OVERLOAD") or 93)
HEARTBEAT_STALE_S = int(os.environ.get("CCGS_HEARTBEAT_STALE") or 25)


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def health_path(kit):
    return Path(kit) / "production" / "session-state" / "health.json"


def sim_path(kit):
    return Path(kit) / SIM_REL


def sim_override(kit):
    p = sim_path(kit)
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if data.get("active") else {}


def write_sim(kit, ram_percent, cpu_percent, phase, active=True):
    p = sim_path(kit)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({
        "active": bool(active),
        "ram_percent": int(ram_percent),
        "cpu_percent": int(cpu_percent),
        "phase": phase,
        "at": stamp(),
    }, indent=2) + "\n", encoding="utf-8")
    return p


def _win_ram_percent():
    try:
        import ctypes
        from ctypes import wintypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", wintypes.DWORD),
                ("dwMemoryLoad", wintypes.DWORD),
                ("ullTotalPhys", ctypes.c_uint64),
                ("ullAvailPhys", ctypes.c_uint64),
                ("ullTotalPageFile", ctypes.c_uint64),
                ("ullAvailPageFile", ctypes.c_uint64),
                ("ullTotalVirtual", ctypes.c_uint64),
                ("ullAvailVirtual", ctypes.c_uint64),
                ("ullAvailExtendedVirtual", ctypes.c_uint64),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            return None, None, None
        total = int(stat.ullTotalPhys)
        avail = int(stat.ullAvailPhys)
        used = max(0, total - avail)
        pct = int(stat.dwMemoryLoad)
        return pct, used, total
    except (AttributeError, OSError, ValueError):
        return None, None, None


def _win_cpu_percent(sample_s=0.12):
    try:
        import ctypes
        from ctypes import wintypes

        class FILETIME(ctypes.Structure):
            _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

        def ticks(ft):
            return (ft.dwHighDateTime << 32) | ft.dwLowDateTime

        idle = FILETIME()
        kernel = FILETIME()
        user = FILETIME()
        k32 = ctypes.windll.kernel32
        if not k32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            return None
        i1, k1, u1 = ticks(idle), ticks(kernel), ticks(user)
        time.sleep(max(0.05, sample_s))
        if not k32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            return None
        i2, k2, u2 = ticks(idle), ticks(kernel), ticks(user)
        idle_d = i2 - i1
        # Kernel includes idle on Windows.
        total_d = (k2 - k1) + (u2 - u1)
        if total_d <= 0:
            return 0
        busy = max(0.0, min(100.0, 100.0 * (1.0 - (idle_d / float(total_d)))))
        return int(round(busy))
    except (AttributeError, OSError, ValueError):
        return None


def _gpu_nvidia():
    try:
        r = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=utilization.gpu,memory.used,memory.total",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=1,
            encoding="utf-8",
            errors="replace",
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0 or not (r.stdout or "").strip():
        return None
    line = r.stdout.strip().splitlines()[0]
    parts = [p.strip() for p in line.split(",")]
    if len(parts) < 3:
        return None
    try:
        return {
            "util_percent": int(float(parts[0])),
            "mem_used_mib": int(float(parts[1])),
            "mem_total_mib": int(float(parts[2])),
            "source": "nvidia-smi",
        }
    except ValueError:
        return None


def _count_processes(names):
    names = {n.lower() for n in names}
    if os.name != "nt":
        return None
    try:
        r = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            timeout=3,
            encoding="utf-8",
            errors="replace",
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    n = 0
    for line in (r.stdout or "").splitlines():
        low = line.lower()
        if any(('"%s"' % name) in low or name in low.split(",")[0].strip('"') for name in names):
            n += 1
    return n


def live_steps(kit):
    folder = Path(kit) / "production" / "checkpoints"
    if not folder.is_dir():
        return []
    held = []
    for path in folder.glob("*.json"):
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        steps = raw.get("steps") or []
        if not steps:
            continue
        cur = steps[-1]
        if cur.get("status") == "in-progress" and raw.get("status") == "open":
            held.append({"id": raw.get("id"), "agent": raw.get("agent"), "step": cur.get("title")})
    return held


def heartbeat_age_s(kit):
    p = health_path(kit)
    if not p.is_file():
        return None
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        ts = float(raw.get("monotonic") or 0)
    except (OSError, ValueError):
        return None
    if ts <= 0:
        return None
    return max(0.0, time.monotonic() - ts)


def probe(kit=None, sample_cpu=True, ram_percent=None, cpu_percent=None, gpu=None, live=None, unreal_processes=None, quick=False):
    kit = Path(kit) if kit else ROOT
    sim = sim_override(kit)
    ram_used = ram_total = None
    if ram_percent is None and sim.get("ram_percent") is not None:
        ram_percent = int(sim["ram_percent"])
    if cpu_percent is None and sim.get("cpu_percent") is not None:
        cpu_percent = int(sim["cpu_percent"])
        sample_cpu = False
    if ram_percent is None:
        ram_percent, ram_used, ram_total = _win_ram_percent()
    if cpu_percent is None and sample_cpu and os.environ.get("CCGS_LOAD_SKIP_CPU") != "1":
        cpu_percent = _win_cpu_percent()
    if live is None:
        live = live_steps(kit)
    skip_host = quick or bool(sim) or os.environ.get("CCGS_LOAD_SKIP_HOST") == "1"
    if gpu is None and not skip_host:
        gpu = _gpu_nvidia()
    if unreal_processes is None and not skip_host:
        unreal_processes = _count_processes(("UnrealEditor.exe", "UnrealEditor-Cmd.exe", "UnrealBuildTool.exe"))
    editors = unreal_processes
    age = heartbeat_age_s(kit)
    verdict = "OK"
    reasons = []
    if ram_percent is not None and ram_percent >= RAM_OVER:
        verdict = "OVERLOAD"
        reasons.append("RAM %s%% >= %s%%" % (ram_percent, RAM_OVER))
    if cpu_percent is not None and cpu_percent >= CPU_OVER:
        if verdict != "OVERLOAD":
            verdict = "OVERLOAD"
        reasons.append("CPU %s%% >= %s%%" % (cpu_percent, CPU_OVER))
    if len(live) >= MAX_LIVE + 2:
        verdict = "OVERLOAD"
        reasons.append("%s live agent steps (cap %s)" % (len(live), MAX_LIVE))
    elif len(live) >= MAX_LIVE:
        if verdict == "OK":
            verdict = "DEGRADED"
        reasons.append("%s live agent steps (cap %s)" % (len(live), MAX_LIVE))
    if ram_percent is not None and ram_percent >= 80 and verdict == "OK":
        verdict = "DEGRADED"
        reasons.append("RAM %s%%" % ram_percent)
    if age is not None and age > HEARTBEAT_STALE_S:
        if verdict != "OVERLOAD":
            verdict = "STALL"
        reasons.append("desk heartbeat stale %.0fs" % age)
    if not reasons:
        reasons.append("host has headroom for another CCGS step")
    return {
        "ok": verdict in ("OK", "DEGRADED"),
        "verdict": verdict,
        "cpu_percent": cpu_percent,
        "ram_percent": ram_percent,
        "ram_used_bytes": ram_used,
        "ram_total_bytes": ram_total,
        "gpu": gpu or {"util_percent": None, "source": "NOT ASSESSED"},
        "unreal_processes": editors,
        "live_steps": live,
        "live_count": len(live),
        "max_live_steps": MAX_LIVE,
        "heartbeat_age_s": age,
        "reasons": reasons,
        "message": "; ".join(reasons),
        "at": stamp(),
        "note": (
            "Does not cap Unreal Editor or UBT. Extra CCGS agents and heavy desk jobs wait. "
            "GPU is optional (nvidia-smi)."
        ),
    }


def allow_work(kit=None, **kwargs):
    data = probe(kit, **kwargs)
    if data["verdict"] in ("OVERLOAD", "STALL"):
        return 3, data
    return 0, data


def write_heartbeat(kit, extra=None):
    kit = Path(kit)
    data = probe(kit, sample_cpu=True)
    data["monotonic"] = time.monotonic()
    data["pid"] = os.getpid()
    if extra:
        data.update(extra)
    path = health_path(kit)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("probe")
    chk = sub.add_parser("check")
    chk.add_argument("--agent")
    hb = sub.add_parser("heartbeat")
    args = p.parse_args(argv)
    kit = args.root
    if args.cmd == "probe":
        out = probe(kit)
        print(json.dumps(out, indent=2))
        return 0 if out["ok"] else 3
    if args.cmd == "check":
        code, out = allow_work(kit)
        if args.agent:
            out["agent"] = args.agent
        print(json.dumps(out, indent=2))
        return code
    if args.cmd == "heartbeat":
        out = write_heartbeat(kit or ROOT)
        print(json.dumps(out, indent=2))
        return 0 if out["ok"] else 3
    return 2


if __name__ == "__main__":
    sys.exit(main())

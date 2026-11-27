#!/usr/bin/env python3
"""ue_ubt_guard.py - machine-wide single-UnrealBuildTool guard for the CCGS Unreal pipeline (stdlib only).

Why: two UBT runs for different projects at the same time (one with -WaitMutex) left an editor setup step waiting
forever behind `UnrealBuildTool -Mode=QueryTargets` (the editor runs it at startup when <project>/Intermediate/
TargetInfo.json is missing or older than the Target.cs files: FDesktopPlatformBase::GetTargetsForProject in
Engine/Source/Developer/DesktopPlatform/Private/DesktopPlatformBase.cpp, same in 5.7.4 and 5.8.4; the mode is
ToolModeOptions.SingleInstance and no command-line switch of the editor skips it).

The guard is one lock file `ccgs_ubt.lock` (JSON: pid, host, start time, purpose) in the lock directory:
CCGS_UBT_LOCK_DIR, else CCGS_SCRATCH_ROOT, else the first existing `_SCRATCH_AI` folder on drive D or C, else the
temp folder. Every agent/tool that starts UBT, Build.bat, RunUAT or an editor that may query targets should hold it.
- stale lock: the owner PID is dead, or the lock is older than CCGS_UBT_LOCK_MAX_AGE seconds (default 14400), or the
  file is unreadable and older than 60 s; a stale lock is moved aside (ccgs_ubt.lock.stale-<stamp>), never deleted
- foreign UBT: while an UnrealBuildTool process that is not ours runs (another agent not using the guard), we wait
  too (CCGS_UBT_FOREIGN=ignore turns this off)
- waiting prints a clear message (who holds it, since when, how long we waited) at most once per 30 s
- CCGS_UBT_WAIT seconds (default 3600) bound the wait; then GuardTimeout (the caller exits non-zero, nothing hangs)
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

LOCK_NAME = "ccgs_ubt.lock"
DEFAULT_WAIT = 3600
DEFAULT_MAX_AGE = 14400


class GuardTimeout(Exception):
    pass


def lock_dir():
    for k in ("CCGS_UBT_LOCK_DIR", "CCGS_SCRATCH_ROOT"):
        if os.environ.get(k):
            return Path(os.environ[k])
    if os.name == "nt":
        for letter in "DC":
            p = Path("%s:\\" % letter) / "_SCRATCH_AI"
            if p.is_dir():
                return p
    return Path(tempfile.gettempdir())


def _env_int(name, default):
    try:
        return int(os.environ.get(name) or default)
    except ValueError:
        return default


def pid_alive(pid):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ctypes.GetLastError() == 5  # access denied: it exists
        try:
            code = ctypes.c_ulong()
            if not k.GetExitCodeProcess(h, ctypes.byref(code)):
                return True
            return code.value == 259  # STILL_ACTIVE
        finally:
            k.CloseHandle(h)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def ubt_processes():
    """PIDs of running UnrealBuildTool processes (Windows; [] elsewhere or on error)."""
    if os.name != "nt":
        return []
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq UnrealBuildTool.exe", "/FO", "CSV", "/NH"],
                             capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    pids = []
    for line in out.splitlines():
        parts = [x.strip('"') for x in line.split('","')]
        if len(parts) > 1 and parts[0].lower().startswith("unrealbuildtool") and parts[1].isdigit():
            pids.append(int(parts[1]))
    return pids


class UbtGuard:
    """with UbtGuard("build SzkieletAaaEditor"): ... - holds the machine-wide UBT lock for the block."""

    def __init__(self, purpose, wait=None, directory=None, poll=2.0, max_age=None, foreign=None, log=None):
        self.purpose = purpose
        self.wait = wait if wait is not None else _env_int("CCGS_UBT_WAIT", DEFAULT_WAIT)
        self.dir = Path(directory) if directory else lock_dir()
        self.path = self.dir / LOCK_NAME
        self.poll = poll
        self.max_age = max_age if max_age is not None else _env_int("CCGS_UBT_LOCK_MAX_AGE", DEFAULT_MAX_AGE)
        if foreign is None:
            foreign = ubt_processes if os.environ.get("CCGS_UBT_FOREIGN", "wait").lower() != "ignore" else (lambda: [])
        self.foreign = foreign
        self.log = log or (lambda m: print(m, file=sys.stderr, flush=True))
        self.token = None
        self.waited = 0.0

    # ---------------------------------------------------------------- lock file
    def _read(self):
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def stale_reason(self, info, mtime):
        now = time.time()
        if info is None:
            return "unreadable lock file" if now - mtime > 60 else None
        if not pid_alive(info.get("pid")):
            return "owner pid %s is not running" % info.get("pid")
        started = float(info.get("started") or mtime)
        if now - started > self.max_age:
            return "lock older than %ss (pid %s, %s)" % (self.max_age, info.get("pid"), info.get("purpose"))
        return None

    def _move_aside(self, reason):
        dst = self.path.with_name("%s.stale-%s-%d" % (LOCK_NAME, time.strftime("%Y%m%d-%H%M%S"), os.getpid()))
        try:
            os.replace(self.path, dst)
            self.log("CCGS_UBT_GUARD stale lock moved aside (%s): %s" % (reason, dst))
        except OSError:
            pass  # another process moved it first

    def _try_create(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        token = "%d-%d-%s" % (os.getpid(), int(time.time() * 1000), socket.gethostname())
        info = {"pid": os.getpid(), "host": socket.gethostname(), "started": time.time(),
                "started_local": time.strftime("%Y-%m-%d %H:%M:%S"), "purpose": self.purpose, "token": token,
                "argv": sys.argv[:6]}
        try:
            fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return False
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(info, fh)
        self.token = token
        return True

    # ---------------------------------------------------------------- public
    def acquire(self):
        t0 = time.time()
        last_msg = -1e9
        while True:
            holder = None
            if self._try_create():
                others = [p for p in self.foreign() if p != os.getpid()]
                if not others:
                    self.waited = time.time() - t0
                    if self.waited > 1:
                        self.log("CCGS_UBT_GUARD acquired after %.0fs: %s" % (self.waited, self.purpose))
                    return self
                self._release_file()
                holder = "UnrealBuildTool process(es) %s not started through the guard" % others
            else:
                try:
                    mtime = self.path.stat().st_mtime
                except OSError:
                    continue  # released meanwhile
                info = self._read()
                reason = self.stale_reason(info, mtime)
                if reason:
                    self._move_aside(reason)
                    continue
                holder = ("pid %s (%s) since %s" % (info.get("pid"), info.get("purpose"), info.get("started_local"))
                          if info else "an unreadable lock")
            waited = time.time() - t0
            if waited >= self.wait:
                raise GuardTimeout("CCGS_UBT_GUARD timeout after %.0fs waiting for the UBT lock %s held by %s (purpose: %s); "
                                   "set CCGS_UBT_WAIT to wait longer" % (waited, self.path, holder, self.purpose))
            if waited - last_msg >= 30:
                self.log("CCGS_UBT_GUARD waiting for UBT lock %s held by %s; waited %.0fs of %ss (%s)"
                         % (self.path, holder, waited, self.wait, self.purpose))
                last_msg = waited
            time.sleep(min(self.poll, max(0.01, self.wait - waited)))

    def _release_file(self):
        info = self._read()
        if info and info.get("token") == self.token:
            try:  # keep the last record for diagnosis instead of deleting it
                os.replace(self.path, self.path.with_name(LOCK_NAME + ".last"))
            except OSError:
                pass
        self.token = None

    def release(self):
        if self.token:
            self._release_file()

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *exc):
        self.release()
        return False


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="CCGS machine-wide UBT guard")
    ap.add_argument("cmd", choices=["status", "run"])
    ap.add_argument("--purpose", default="manual")
    ap.add_argument("rest", nargs=argparse.REMAINDER, help="run: command to execute while holding the lock (after --)")
    a = ap.parse_args(argv)
    g = UbtGuard(a.purpose)
    if a.cmd == "status":
        info = g._read()
        print(json.dumps({"lock": str(g.path), "holder": info, "ubt_processes": ubt_processes()}, indent=1))
        return 0
    cmd = [x for x in a.rest if x != "--"]
    if not cmd:
        ap.error("run needs a command after --")
    try:
        with g:
            return subprocess.call(cmd)
    except GuardTimeout as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Local CCGS desk: serve studio-gui on 127.0.0.1 and import GDD/scenario from a PC folder.

  python tools/ccgs_desk.py [--root DIR] [--port 8765] [--no-browser]

Stdlib only. Binds loopback. Writes only under design/gdd, design/scenario,
design/quick-specs and production/session-state/doc-intake.json (gitignored).
VS Code attach: GET/POST /api/vscode (python tools/vsc_attach.py).
WGL training DB: GET /api/wgl (status); POST /api/wgl {"action":"sync"} snapshots allowlisted overlap.
Host load: GET /api/health (python tools/ccgs_load.py). Heavy jobs (chain, WGL sync, VS Code+UE) take one lock and refuse OVERLOAD.
Does not estimate token counts. Exit 0 running until Ctrl+C; 2 usage; 3 no kit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

TEXT_EXT = {".md", ".txt", ".markdown"}
MAX_BYTES = 2_000_000
MAX_FILES = 80
SKIP_DIR = {".git", "__pycache__", "node_modules", "_DO_USUNIECIA"}
SAFE_NAME = re.compile(r"[^a-z0-9._-]+")

ROLE_AGENT = {
    "gdd": "game-designer",
    "scenario": "user",
    "extra": "game-designer",
}
ROLE_READERS = {
    "gdd": ["game-designer", "creative-director", "systems-designer"],
    "scenario": ["user", "narrative-director", "game-designer", "creative-director"],
    "extra": ["game-designer", "creative-director", "narrative-director"],
}

COST_NOTE = (
    "Each new written document lengthens studio work. Agents must read it, "
    "reconcile it with the GDD and the scenario, and re-check the project. "
    "Token use rises with every extra page. This is a warning, not a measured cost."
)
CONSEQUENCES = [
    "game-designer must re-read design/gdd/ against the new file.",
    "narrative-director and game-designer must re-check the scenario; they do not approve it.",
    "python tools/team.py scenario check may stay INCOMPLETE until the author fills SCN sections.",
    "creative-director cross-reviews design/. Work time lengthens. Token use rises (not measured).",
]


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "project.yaml").is_file() or (p / ".claude").is_dir():
            return p
        return None
    cur = Path(__file__).resolve().parent.parent
    if (cur / "project.yaml").is_file() or (cur / ".claude").is_dir():
        return cur
    return None


def classify(rel):
    p = rel.replace("\\", "/").lower()
    base = Path(p).name
    if "scenario" in p or "scenariusz" in p:
        return "scenario"
    if re.search(r"(^|/)gdd(/|$)", p) or "game-design" in p or "game_design" in p:
        return "gdd"
    if base in ("game-brief.md", "game-concept.md") or base.endswith("-system.md"):
        return "gdd"
    if base.startswith("gdd"):
        return "gdd"
    return "extra"


def safe_filename(name):
    stem = Path(name).stem.lower()
    ext = Path(name).suffix.lower()
    if ext not in TEXT_EXT:
        ext = ".md"
    stem = SAFE_NAME.sub("-", stem).strip("-._") or "doc"
    return stem[:80] + ext


def dest_for(role, filename, used):
    name = safe_filename(filename)
    if role == "gdd":
        folder = "design/gdd"
    elif role == "scenario":
        folder = "design/scenario"
        if "design/scenario/scenario.md" not in used:
            name = "scenario.md"
    else:
        folder = "design/quick-specs"
    dest = "%s/%s" % (folder, name)
    n = 2
    while dest in used:
        dest = "%s/%s-%d%s" % (folder, Path(name).stem, n, Path(name).suffix)
        n += 1
    used.add(dest)
    return dest


def pick_folder():
    if os.name == "nt":
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$d = New-Object System.Windows.Forms.FolderBrowserDialog; "
            "$d.Description = 'Folder with GDD and Scenario (and other game writing)'; "
            "$d.ShowNewFolderButton = $false; "
            "if ($d.ShowDialog() -eq 'OK') { [Console]::Out.Write($d.SelectedPath) }"
        )
        r = subprocess.run(
            ["powershell", "-NoProfile", "-STA", "-Command", ps],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        path = (r.stdout or "").strip()
        return path or None
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askdirectory(title="Folder with GDD and Scenario")
        root.destroy()
        return path or None
    except Exception:
        return None


def scan_folder(folder):
    root = Path(folder)
    found = []
    used = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR and not d.startswith(".")]
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix.lower() not in TEXT_EXT:
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size > MAX_BYTES or size == 0:
                continue
            rel = path.relative_to(root).as_posix()
            role = classify(rel)
            dest = dest_for(role, path.name, used)
            found.append({
                "rel": rel,
                "src": str(path),
                "role": role,
                "dest": dest,
                "agent": ROLE_AGENT[role],
                "readers": ROLE_READERS[role],
                "bytes": size,
                "approved": False,
            })
            if len(found) >= MAX_FILES:
                return found
    return found


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def intake_path(kit):
    return kit / "production" / "session-state" / "doc-intake.json"


def load_intake(kit):
    p = intake_path(kit)
    if not p.is_file():
        return {"source_dir": None, "files": [], "copied": False, "cost_note": COST_NOTE}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"source_dir": None, "files": [], "copied": False, "cost_note": COST_NOTE}


def save_intake(kit, data):
    p = intake_path(kit)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def ready_state(data):
    files = data.get("files") or []
    unapproved = [f["dest"] for f in files if not f.get("approved")]
    roles = {f["role"] for f in files if f.get("approved")}
    if unapproved:
        return False, "Every introduced document must be approved before START.", unapproved
    return True, "ok", []


def write_active(kit, command):
    p = kit / "production" / "session-state" / "active.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    from datetime import datetime, timezone
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    line = "- %s menu %s\n" % (stamp, command or "desk")
    prev = p.read_text(encoding="utf-8") if p.is_file() else "# Session checkpoint\n\n"
    if not prev.endswith("\n"):
        prev += "\n"
    p.write_text(prev + line, encoding="utf-8")
    return str(p.as_posix())


def make_handoffs(kit, data):
    """Create task cards after copy. Inputs must exist (team.py rule)."""
    out = []
    files = [f for f in (data.get("files") or []) if f.get("approved")]
    gdds = [f["dest"] for f in files if f["role"] == "gdd"]
    scns = [f["dest"] for f in files if f["role"] == "scenario"]
    extras = [f["dest"] for f in files if f["role"] == "extra"]
    py = sys.executable
    team = str(Path(__file__).resolve().parent / "team.py")

    def run_ho(to, slug, goal, inputs, outputs, hand_to, extra_scope):
        if not inputs:
            return None
        cmd = [
            py, team, "--root", str(kit), "handoff", "new",
            "--from", "user", "--to", to, "--slug", slug,
            "--goal", goal,
            "--inputs", ", ".join(inputs),
            "--outputs", ", ".join(outputs or inputs),
            "--done-when", inputs[0] + " exists in the kit",
            "--out-of-scope", extra_scope,
            "--hand-to", hand_to,
            "--budget", "2",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        msg = (r.stdout or r.stderr or "").strip().splitlines()
        out.append({"to": to, "code": r.returncode, "message": msg[-1] if msg else ""})
        return r.returncode

    run_ho(
        "game-designer", "intake-gdd",
        "Read imported GDD files and complement the approved scenario without inventing mechanics.",
        gdds, gdds, "creative-director",
        "Do not edit design/scenario. Do not invent mechanics or assets.",
    )
    run_ho(
        "narrative-director", "intake-scenario",
        "Read the imported scenario as read-only and align narrative docs; do not approve the scenario.",
        scns, ["design/narrative/canon.md"] if (kit / "design" / "narrative" / "canon.md").is_file() else scns,
        "creative-director",
        "Do not approve or edit design/scenario. Only the author approves the scenario.",
    )
    if extras:
        run_ho(
            "game-designer", "intake-extra",
            "Read extra game-writing files and note gaps against GDD and scenario.",
            extras, extras, "creative-director",
            "Do not invent systems. Flag contradictions as gaps.",
        )
    return out


def copy_approved(kit, data):
    n = 0
    for item in data.get("files") or []:
        if not item.get("approved"):
            continue
        src = Path(item["src"])
        dest = (kit / item["dest"]).resolve()
        allowed = (kit / "design").resolve()
        if allowed not in dest.parents and dest != allowed:
            raise ValueError("refusing dest outside design/: %s" % item["dest"])
        if not src.is_file():
            raise ValueError("source missing: %s" % item["rel"])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(src.read_bytes())
        item["sha256"] = sha256_file(dest)
        n += 1
    data["copied"] = True
    return n


class Handler(BaseHTTPRequestHandler):
    kit = None
    gui = None
    heavy = threading.BoundedSemaphore(1)
    cache = {"health": None, "at": 0.0}
    cache_lock = threading.Lock()
    stop_wd = threading.Event()

    def log_message(self, fmt, *args):
        sys.stderr.write("ccgs_desk: " + (fmt % args) + "\n")

    def _health(self, sample_cpu=False):
        import ccgs_load as CL
        now = time.monotonic()
        sim_on = bool(CL.sim_override(self.kit))
        with self.cache_lock:
            hit = self.cache["health"]
            if hit and not sim_on and now - self.cache["at"] < 2.0:
                return hit
        data = None
        path = CL.health_path(self.kit)
        if path.is_file() and not sim_on:
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                age = now - float(raw.get("monotonic") or 0)
                if 0 <= age < 12:
                    data = raw
            except (OSError, ValueError, TypeError):
                data = None
        if data is None:
            data = CL.probe(self.kit, sample_cpu=sample_cpu, quick=True)
        with self.cache_lock:
            self.cache["health"] = data
            self.cache["at"] = now
        return data

    def _refuse_heavy(self):
        data = self._health(sample_cpu=False)
        if data.get("verdict") in ("OVERLOAD", "STALL"):
            self._json(503, {
                "ok": False,
                "verdict": data["verdict"],
                "message": "Host overloaded or desk stalled. Extra CCGS jobs wait; Unreal may keep running. " + data.get("message", ""),
                "load": data,
            })
            return True
        if not Handler.heavy.acquire(blocking=False):
            self._json(503, {
                "ok": False,
                "verdict": "BUSY",
                "message": "Another heavy desk job is already running (chain, WGL sync, or VS Code+UE).",
            })
            return True
        return False

    def _json(self, code, obj):
        raw = json.dumps(obj, ensure_ascii=True).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _bytes(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            target = self.gui / "index.html"
        elif path.startswith("/") and ".." not in path:
            target = (self.gui / path.lstrip("/")).resolve()
            if self.gui.resolve() not in target.parents and target != self.gui.resolve():
                self.send_error(403)
                return
        else:
            self.send_error(404)
            return
        if path == "/api/td-launch":
            import td_launch as TD
            self._json(200, TD.load(self.kit))
            return
        if path == "/api/health":
            self._json(200, self._health(sample_cpu=False))
            return
        if path == "/api/wgl":
            import wgl_bridge as WGL
            code, out = WGL.status(self.kit)
            out["exit"] = code
            self._json(200, out)
            return
        if path == "/api/vscode":
            import vsc_attach as VA
            self._json(200, VA.probe(self.kit))
            return
        if path == "/api/status":
            import studio_status as SS
            data = load_intake(self.kit)
            ok, reason, unapproved = ready_state(data)
            status = SS.measure(self.kit)
            status["start_ok"] = ok
            status["start_reason"] = reason
            status["unapproved"] = unapproved
            status["cost_note"] = COST_NOTE
            status["consequences"] = CONSEQUENCES
            self._json(200, status)
            return
        if path == "/api/algorithms":
            p = self.kit / "production" / "team" / "algorithm-seats.json"
            if not p.is_file():
                self._json(404, {"ok": False, "error": "algorithm-seats.json missing"})
                return
            self._json(200, json.loads(p.read_text(encoding="utf-8")))
            return
        if path == "/api/intake":
            data = load_intake(self.kit)
            ok, reason, unapproved = ready_state(data)
            data["start_ok"] = ok
            data["start_reason"] = reason
            data["unapproved"] = unapproved
            data["cost_note"] = COST_NOTE
            self._json(200, data)
            return
        if path == "/api/pick":
            folder = pick_folder()
            if not folder:
                self._json(200, {"ok": False, "cancelled": True, "cost_note": COST_NOTE})
                return
            files = scan_folder(folder)
            had = load_intake(self.kit)
            adding = bool(had.get("copied") or had.get("files"))
            data = {
                "ok": True,
                "source_dir": folder,
                "files": files,
                "copied": False,
                "adding_to_existing": adding,
                "cost_note": COST_NOTE,
                "consequences": CONSEQUENCES if adding or any(f["role"] == "extra" for f in files) else [],
            }
            save_intake(self.kit, data)
            self._json(200, data)
            return
        if not target.is_file():
            self.send_error(404)
            return
        ctype = {
            ".html": "text/html; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".json": "application/json",
            ".svg": "image/svg+xml",
        }.get(target.suffix.lower(), "application/octet-stream")
        self._bytes(200, target.read_bytes(), ctype)

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        if length > 200_000:
            self._json(413, {"ok": False, "error": "body too large"})
            return
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except ValueError:
            self._json(400, {"ok": False, "error": "invalid json"})
            return
        data = load_intake(self.kit)
        if path == "/api/approve":
            dests = set(body.get("dests") or [])
            extra_ack = bool(body.get("extra_ack"))
            extras = [f for f in data.get("files") or [] if f.get("role") == "extra" or data.get("adding_to_existing")]
            if extras and not extra_ack:
                self._json(400, {
                    "ok": False,
                    "error": "extra_ack_required",
                    "cost_note": COST_NOTE,
                })
                return
            for item in data.get("files") or []:
                if item["dest"] in dests:
                    item["approved"] = True
                    item["approved_by"] = "user"
            save_intake(self.kit, data)
            ok, reason, unapproved = ready_state(data)
            self._json(200, {"ok": True, "start_ok": ok, "start_reason": reason, "unapproved": unapproved, "files": data["files"]})
            return
        if path == "/api/commit":
            if not all(f.get("approved") for f in data.get("files") or []):
                self._json(400, {"ok": False, "error": "approve every document first", "cost_note": COST_NOTE})
                return
            try:
                n = copy_approved(self.kit, data)
            except ValueError as err:
                self._json(400, {"ok": False, "error": str(err)})
                return
            save_intake(self.kit, data)
            cards = make_handoffs(self.kit, data)
            data["handoffs"] = cards
            save_intake(self.kit, data)
            self._json(200, {
                "ok": True, "copied": n, "files": data["files"],
                "handoffs": cards, "cost_note": COST_NOTE, "consequences": CONSEQUENCES,
            })
            return
        if path == "/api/session":
            cmd = (body.get("command") or "desk")[:40]
            path_out = write_active(self.kit, cmd)
            self._json(200, {"ok": True, "active": path_out, "command": cmd})
            return
        if path == "/api/chain":
            if self._refuse_heavy():
                return
            try:
                argv = [sys.executable, str(Path(__file__).resolve().parent / "ue_run.py"), "--json", "chain", "--dry-run"]
                r = subprocess.run(
                    argv, cwd=str(self.kit), capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=45,
                )
                try:
                    payload = json.loads(r.stdout.strip().splitlines()[-1])
                except (ValueError, IndexError):
                    payload = {"ok": False, "message": (r.stderr or r.stdout or "chain failed")[:500]}
                self._json(200, payload)
            except subprocess.TimeoutExpired:
                self._json(504, {"ok": False, "verdict": "TIMEOUT", "message": "Unreal chain dry-run exceeded 45s; process ended."})
            finally:
                Handler.heavy.release()
            return
        if path == "/api/wgl":
            import wgl_bridge as WGL
            action = (body.get("action") or "").strip().lower()
            if action == "sync":
                if self._refuse_heavy():
                    return
                try:
                    code, out = WGL.sync(self.kit, dry_run=bool(body.get("dry_run")))
                    out["exit"] = code
                    self._json(200, out)
                finally:
                    Handler.heavy.release()
                return
            self._json(400, {"ok": False, "error": "action must be sync"})
            return
        if path == "/api/vscode":
            import vsc_attach as VA
            consent = (body.get("consent") or body.get("answer") or "").strip().lower()
            if consent in ("yes", "no"):
                payload = VA.set_consent(self.kit, consent, by="user")
                payload.update(VA.probe(self.kit))
                payload["ok"] = True
                self._json(200, payload)
                return
            if not VA.allowed(self.kit):
                self._json(200, {
                    "ok": False,
                    "verdict": "NEED_USER",
                    "consent": VA.load_consent(self.kit),
                    "message": VA.load_consent(self.kit)["message"],
                })
                return
            if body.get("ue") and self._refuse_heavy():
                return
            argv = [sys.executable, str(Path(__file__).resolve().parent / "vsc_attach.py"), "--json", "--root", str(self.kit)]
            if body.get("ue"):
                argv.append("--ue")
            if body.get("no_open"):
                argv.append("--no-open")
            try:
                r = subprocess.run(
                    argv, cwd=str(self.kit), capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=300 if body.get("ue") else 60,
                )
                try:
                    payload = json.loads(r.stdout.strip().splitlines()[-1])
                except (ValueError, IndexError):
                    payload = {"ok": False, "message": (r.stderr or r.stdout or "vscode attach failed")[:800]}
                payload["exit_code"] = r.returncode
                self._json(200, payload)
            except subprocess.TimeoutExpired:
                self._json(504, {"ok": False, "verdict": "TIMEOUT", "message": "VS Code attach exceeded its timeout."})
            finally:
                if body.get("ue"):
                    Handler.heavy.release()
            return
        self.send_error(404)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=None)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args(argv)
    kit = find_root(args.root)
    if kit is None:
        print("ERROR: kit root not found", file=sys.stderr)
        return 3
    gui = kit / "studio-gui"
    if not (gui / "index.html").is_file():
        print("ERROR: studio-gui/index.html missing", file=sys.stderr)
        return 3
    Handler.kit = kit
    Handler.gui = gui
    Handler.stop_wd.clear()

    def _watchdog():
        import ccgs_load as CL
        while not Handler.stop_wd.wait(8):
            try:
                CL.write_heartbeat(kit)
            except Exception as exc:
                sys.stderr.write("ccgs_desk watchdog: %s\n" % exc)

    threading.Thread(target=_watchdog, name="ccgs-desk-watchdog", daemon=True).start()
    url = "http://127.0.0.1:%s/" % args.port
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        print("ccgs_desk: port %s already in use; opening %s" % (args.port, url))
        if not args.no_browser:
            webbrowser.open(url)
        return 0
    url = "http://127.0.0.1:%s/" % args.port
    print("ccgs_desk: %s  (Ctrl+C to stop)" % url)
    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nccgs_desk: stop")
    Handler.stop_wd.set()
    httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

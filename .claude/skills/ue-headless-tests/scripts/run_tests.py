#!/usr/bin/env python3
"""Run Unreal automation / functional / Gauntlet tests headless on UE 5.7.4 and/or 5.8.4 and print one JSON verdict per engine.

Usage:
  python .claude/skills/ue-headless-tests/scripts/run_tests.py --engine 5.7|5.8|all
         --mode boot|automation|functional|gauntlet|target [--filter F] [--timeout SEC]
         [--uproject PATH] [--no-build] [--config project.yaml]
         [--build PATH --platform P --device D]   (target mode: packaged build)
         [--resume-on-crash [--accept-resumed-crash]] [--gauntlet-test "MyTest(foo,bar='x')"]

Modes: boot = RunUAT RunUnreal -test=UE.EditorBootTest (editor starts and quits; first gate);
automation/functional = UnrealEditor-Cmd with -ExecCmds="Automation RunTests <f>" -TestExit="Automation Test Queue Empty";
gauntlet = RunUnreal -test=UE.EditorAutomation; target = RunUnreal -test=UE.TargetAutomation -build=<packaged build>.

Engine roots: UE_ROOT_5_7 / UE_ROOT_5_8, then engine.path_5_7 / engine.path_5_8 in the gitignored
project.local.yaml, then project.yaml (tools/ue_cmd_common.py rules; UE_ROOT is used only if its
Build.version matches the requested line). Project per engine: --uproject (single engine only), then
engine.project_5_7 / engine.project_5_8 in project.local.yaml (single quotes or forward slashes).

Verdicts: PASS | FAIL | CRASH | TIMEOUT | NO_TESTS | ENV_BLOCKED. Only PASS is success.
Exit code: 0 only if every engine is PASS; 1 otherwise; 2 = usage error.
Output: <project>/Saved/AgentTests/<engine_version>-<mode>-<timestamp>/ (editor.log, report/, result.json).
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve()
REPO = next((p for p in HERE.parents if (p / "project.yaml").is_file() and (p / "tools").is_dir()), HERE.parents[4])
sys.path.insert(0, str(REPO / "tools"))
try:
    import ue_cmd_common as common  # noqa: E402
except ImportError:  # the skill can still parse fixtures without the repo helpers
    common = None

PINS = {"5.7": "5.7.4", "5.8": "5.8.4"}
DEFAULT_FILTER = {"automation": "Project", "functional": "Project.Functional Tests", "gauntlet": "Project", "target": "Project", "boot": ""}
GAUNTLET_TEST = {"boot": "UE.EditorBootTest", "gauntlet": "UE.EditorAutomation", "target": "UE.TargetAutomation"}
# Gauntlet log lines (UE.Automation.cs / Gauntlet.TestExecutor.cs, 5.7.4 and 5.8.4)
RESUME_RE = re.compile(r"requested retry|resume on critical failure", re.I)
EXIT_PHRASE = "Automation Test Queue Empty"
CRASH_MARKERS = ("=== Critical error: ===", "Fatal error:", "Unhandled Exception:")
RESULT_RE = re.compile(r"Test Completed\. Result=\{(?P<state>[^}]*)\} Name=\{(?P<name>[^}]*)\} Path=\{(?P<path>[^}]*)\}")
QUEUE_RE = re.compile(r"Automation Test Queue Empty (?P<n>\d+) tests performed")
# UBT strings from Engine/Source/Programs/UnrealBuildTool/Platform/Windows (5.7.4 and 5.8.4), plus a generic SDK error shape.
SDK_BLOCK_RE = re.compile(r"No available Windows SDKs found|Cannot get default Windows Sdk directory|"
                          r"Windows SDK[^\n]{0,80}(?:not (?:installed|found)|could not be found|is required)", re.I)
# UBT rules assembly failure: two ModuleRules classes with one name across Engine/Plugins (seen on 5.7.4 after a
# plugin port left duplicates). Not an SDK problem: FAIL "UBT RulesError" with the duplicate names.
RULES_ERROR_RE = re.compile(r"Result: Failed \(RulesError\)|error CS0101: The namespace '<global namespace>' already contains a definition for '(\w+)'")
RULES_DUP_RE = re.compile(r"error CS0101: The namespace '<global namespace>' already contains a definition for '(\w+)'")
SDK_FILES = ("Include/{v}/um/Windows.h", "Include/{v}/ucrt/stdio.h", "Include/{v}/shared/sdkddkver.h",
             "Lib/{v}/um/x64/kernel32.lib", "Lib/{v}/ucrt/x64/ucrt.lib")
PASSED_STATES = {"success", "succeeded", "passed"}
FAILED_STATES = {"fail", "failed", "failure"}
SKIPPED_STATES = {"skipped", "notrun", "not run", "skip"}


# ---------------------------------------------------------------- parsing (pure, unit-tested)

def _event_is_error(entry):
    ev = entry.get("event", entry) if isinstance(entry, dict) else {}
    t = ev.get("type")
    return t == 2 or (isinstance(t, str) and t.lower() == "error")


def _event_message(entry):
    ev = entry.get("event", entry) if isinstance(entry, dict) else {}
    return str(ev.get("message", ""))


def parse_report(report_dir):
    """Tests from <report>/index.json (FAutomatedTestPassResults via FJsonObjectConverter), or None."""
    p = Path(report_dir) / "index.json"
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    tests = []
    for t in data.get("tests", []) or []:
        state = str(t.get("state", "")).strip()
        errors = [_event_message(e) for e in t.get("entries", []) or [] if _event_is_error(e)]
        tests.append(dict(path=t.get("fullTestPath") or t.get("testDisplayName") or "?", state=state, errors=errors))
    return tests


def parse_log_results(text):
    return [dict(path=m.group("path") or m.group("name"), state=m.group("state"), errors=[])
            for m in RESULT_RE.finditer(text or "")]


def crash_lines(text):
    return [ln.strip() for ln in (text or "").splitlines() if any(k in ln for k in CRASH_MARKERS)]


def resumes(text):
    return len(RESUME_RE.findall(text or ""))


def decide(tests, log_text, exit_code, timed_out, mode="automation", accept_resumed_crash=False):
    """Return (verdict, total, passed, failed[], reason). tests may be None (no report).

    A crash is CRASH even when Gauntlet resumed the pass, unless the caller opted in with
    accept_resumed_crash (then the tests decide, and the reason still names the crash).
    """
    if timed_out:
        return "TIMEOUT", len(tests or []), 0, [], "process killed after the timeout"
    crashes = crash_lines(log_text)
    note = ""
    if crashes:
        if not (accept_resumed_crash and resumes(log_text)):
            return "CRASH", len(tests or []), 0, [], crashes[0][:300]
        note = "; crash resumed by Gauntlet (%d resume line(s)): %s" % (resumes(log_text), crashes[0][:200])
    if mode == "boot":
        if exit_code == 0:
            return "PASS", 1, 1, [], "editor booted and quit" + note
        return "FAIL", 1, 0, [dict(path="UE.EditorBootTest", first_error="RunUAT exit code %s" % exit_code)], "boot test failed" + note
    from_report = bool(tests)
    if not from_report:
        tests = parse_log_results(log_text)
    if not tests:
        q = QUEUE_RE.search(log_text or "")
        if q is None and exit_code not in (0, None):
            return "FAIL", 0, 0, [], "editor exit code %s before '%s'" % (exit_code, EXIT_PHRASE)
        if q is None:
            return "FAIL", 0, 0, [], "run did not reach '%s' and wrote no results" % EXIT_PHRASE
        return "NO_TESTS", 0, 0, [], "no tests matched the filter"
    passed = [t for t in tests if t["state"].lower() in PASSED_STATES and not t["errors"]]
    failed = [t for t in tests if t["state"].lower() in FAILED_STATES or t["errors"]]
    failed_out = [dict(path=t["path"], first_error=(t["errors"][0][:300] if t["errors"] else "")) for t in failed]
    running = [t for t in tests if t["state"].lower() == "inprocess"]
    if running and not failed:
        return "FAIL", len(tests), len(passed), [dict(path=t["path"], first_error="state InProcess: run was cut off") for t in running], "%d test(s) never finished" % len(running)
    if failed:
        return "FAIL", len(tests), len(passed), failed_out, "%d failed test(s)" % len(failed)
    if not passed:
        return "NO_TESTS", len(tests), 0, [], "every matched test was skipped or not run"
    if exit_code not in (0, None):
        return "FAIL", len(tests), len(passed), [], "exit code %s with no failed test" % exit_code + note
    return "PASS", len(tests), len(passed), [], note.lstrip("; ")


# ---------------------------------------------------------------- environment

def build_version(root):
    try:
        d = json.loads((Path(root) / "Engine/Build/Build.version").read_text(encoding="utf-8-sig"))
        return "%d.%d.%d" % (d["MajorVersion"], d["MinorVersion"], d["PatchVersion"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _local_value(config, key):
    """engine.<key> from project.local.yaml next to config (literal values only, no YAML loader)."""
    p = Path(config).with_name("project.local.yaml")
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError:
        return None
    in_engine = False
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_engine = line.split(":", 1)[0] == "engine"
            continue
        m = re.fullmatch(r"  %s:[ ]*(.*)" % re.escape(key), line)
        if in_engine and m:
            v = re.split(r"\s+#", m.group(1).strip(), maxsplit=1)[0].strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = v[1:-1]
            return v or None
    return None


def engine_root(version, config):
    env = os.environ.get("UE_ROOT_" + version.replace(".", "_"))
    if env:
        return Path(env)
    generic = os.environ.get("UE_ROOT")
    if generic and (build_version(generic) or "").startswith(version + "."):
        return Path(generic)
    if common is not None:
        saved = os.environ.pop("UE_ROOT", None)
        try:
            local = Path(config).with_name("project.local.yaml")
            found = common.engine_root(None, local, version)
            return found if found is not None else common.engine_root(None, config, version)
        except (ValueError, OSError):
            return None
        finally:
            if saved is not None:
                os.environ["UE_ROOT"] = saved
    v = _local_value(config, "path_" + version.replace(".", "_"))
    return Path(v) if v else None


def windows_sdk_status(engine, kits_root=None):
    """Complete installed Windows SDKs vs Engine/Config/Windows/Windows_SDK.json MainVersion."""
    kits = Path(kits_root or r"C:\Program Files (x86)\Windows Kits\10")
    main = None
    try:
        main = json.loads((Path(engine) / "Engine/Config/Windows/Windows_SDK.json").read_text(encoding="utf-8-sig")).get("MainVersion")
    except (OSError, ValueError):
        pass
    complete, partial = [], []
    inc = kits / "Include"
    if inc.is_dir():
        for d in sorted(inc.iterdir()):
            if not re.fullmatch(r"10\.0\.\d+\.\d+", d.name):
                continue
            ok = all((kits / f.format(v=d.name)).is_file() for f in SDK_FILES)
            (complete if ok else partial).append(d.name)
    key = lambda v: tuple(int(x) for x in v.split("."))
    meets = bool(main) and any(key(v) >= key(main) for v in complete)
    return dict(required=main, complete=complete, incomplete=partial, meets_required=meets)


def project_modules(uproject):
    try:
        return [m.get("Name") for m in json.loads(Path(uproject).read_text(encoding="utf-8-sig")).get("Modules", []) or []]
    except (OSError, ValueError, AttributeError):
        return []


def association(uproject):
    try:
        return str(json.loads(Path(uproject).read_text(encoding="utf-8-sig")).get("EngineAssociation") or "")
    except (OSError, ValueError, AttributeError):
        return ""


# ---------------------------------------------------------------- commands

def automation_cmd(engine, uproject, flt, out, render=True, version=None):
    """Editor automation run. Always -RenderOffScreen -muteaudio: -nullrhi crashes the 5.7.4 editor
    ("Null assigned to TNotNull") and skips rendering, so the runner never passes it on either pin.
    `render` and `version` stay in the signature for callers written against the older interface."""
    return [str(Path(engine) / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"), str(uproject),
            '-ExecCmds=Automation RunTests %s' % flt, '-TestExit=%s' % EXIT_PHRASE,
            "-unattended", "-RenderOffScreen", "-muteaudio", "-nosplash", "-nopause", "-stdout", "-UTF8Output",
            "-ReportExportPath=%s" % (Path(out) / "report"), "-abslog=%s" % (Path(out) / "editor.log")]


def gauntlet_cmd(engine, uproject, flt, out, mode="gauntlet", build=None, platform=None, device=None,
                 resume=False, test=None):
    """RunUAT RunUnreal for boot / gauntlet (editor automation) / target (packaged build) modes."""
    cmd = [str(Path(engine) / "Engine/Build/BatchFiles/RunUAT.bat"), "RunUnreal", "-project=%s" % uproject,
           "-test=%s" % (test or GAUNTLET_TEST[mode]), "-build=%s" % (build if mode == "target" else "editor")]
    if platform:
        cmd.append("-platform=%s" % platform)
    if device:
        cmd.append("-device=%s" % device)
    if mode != "boot":
        cmd += ["-runtest=%s" % flt, "-ReportExportPath=%s" % (Path(out) / "report")]
        if resume:
            cmd.append("-ResumeOnCriticalFailure")
    return cmd


def build_cmd(engine, uproject, modules):
    target = Path(uproject).stem + "Editor"
    return [str(Path(engine) / "Engine/Build/BatchFiles/Build.bat"), target, "Win64", "Development",
            "-Project=%s" % uproject, "-WaitMutex"]


def run(cmd, log_path, timeout):
    """Run cmd, tee stdout to log_path; return (exit_code, timed_out)."""
    with open(log_path, "w", encoding="utf-8", errors="replace") as fh:
        try:
            p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT)
        except OSError as exc:
            fh.write("launch failed: %s\n" % exc)
            return 127, False
        try:
            return p.wait(timeout=timeout), False
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.call(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                p.kill()
            p.wait()
            return None, True


def read(p):
    try:
        return Path(p).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def tail(text, n=40):
    return "\n".join((text or "").splitlines()[-n:])


def one_engine(version, a):
    res = dict(engine=version, engine_version=None, mode=a.mode, filter=a.filter or DEFAULT_FILTER[a.mode],
               verdict="ENV_BLOCKED", exit_code=None, total=0, passed=0, failed=[], reason="", log=None, log_tail="",
               uproject=None, engine_root=None, out_dir=None, windows_sdk=None)
    root = engine_root(version, a.config)
    if root is None or build_version(root) is None:
        res["reason"] = "no engine for %s: set UE_ROOT_%s or engine.path_%s in project.local.yaml" % ((version,) + (version.replace(".", "_"),) * 2)
        return res
    res.update(engine_root=str(root), engine_version=build_version(root))
    if not res["engine_version"].startswith(version + "."):
        res["reason"] = "engine at %s is %s, not %s" % (root, res["engine_version"], version)
        return res
    up = a.uproject if a.engine != "all" and a.uproject else _local_value(a.config, "project_" + version.replace(".", "_"))
    if not up or not Path(up).is_file():
        res["reason"] = "no .uproject for %s: pass --uproject or set engine.project_%s in project.local.yaml" % (version, version.replace(".", "_"))
        return res
    res["uproject"] = str(up)
    assoc = association(up)
    if assoc and not assoc.startswith("{") and assoc != version:
        res["reason"] = ".uproject EngineAssociation %s does not match engine %s (assets saved in 5.8 do not open in 5.7)" % (assoc, version)
        return res
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = Path(up).parent / "Saved" / "AgentTests" / ("%s-%s-%s" % (res["engine_version"], a.mode, stamp))
    out.mkdir(parents=True, exist_ok=True)
    res["out_dir"] = str(out)
    modules = project_modules(up)
    if modules and not a.no_build:
        if os.name == "nt":
            res["windows_sdk"] = windows_sdk_status(root)
        blog = out / "build.log"
        code, to = run(build_cmd(root, up, modules), blog, a.timeout)
        btext = read(blog)
        if to or code != 0:
            sdk = res["windows_sdk"] or {}
            if RULES_ERROR_RE.search(btext):
                dups = sorted(set(RULES_DUP_RE.findall(btext)))
                res.update(verdict="FAIL", exit_code=code, log=str(blog), log_tail=tail(btext),
                           reason="UBT RulesError: duplicate ModuleRules classes in engine plugins%s; move the duplicate "
                                  "plugin copies out of Engine/Plugins (outside the project) and rebuild"
                           % ((" (" + ", ".join(dups[:12]) + ")") if dups else ""))
            elif SDK_BLOCK_RE.search(btext):
                res.update(verdict="ENV_BLOCKED", exit_code=code, log=str(blog), log_tail=tail(btext),
                           reason="Windows SDK: editor build failed and no complete SDK >= %s is installed (complete: %s; incomplete: %s)"
                           % (sdk.get("required"), sdk.get("complete"), sdk.get("incomplete")))
            else:
                res.update(verdict="FAIL" if not to else "TIMEOUT", exit_code=code, log=str(blog), log_tail=tail(btext),
                           reason="editor module build failed (Build.bat)")
            return res
    flt = res["filter"]
    if a.mode in GAUNTLET_TEST:
        if a.mode == "target" and not a.build:
            res.update(verdict="ENV_BLOCKED", reason="target mode needs --build <packaged build folder> (see ue-build-package)")
            return res
        cmd = gauntlet_cmd(root, up, flt, out, a.mode, a.build, a.platform, a.device, a.resume_on_crash, a.gauntlet_test)
        log = out / "uat.log"
    else:
        cmd = automation_cmd(root, up, flt, out, a.render, version)
        log = out / "editor.log"
    console = out / "console.log"
    code, timed_out = run(cmd, console, a.timeout)
    gauntlet = a.mode in GAUNTLET_TEST
    text = read(console) if gauntlet or not log.is_file() else read(log)
    if gauntlet or not log.is_file():
        log = console
    tests = None if a.mode == "boot" else parse_report(out / "report")
    verdict, total, passed, failed, reason = decide(tests, text, code, timed_out, a.mode, a.accept_resumed_crash)
    res["resumed_after_crash"] = resumes(text) if gauntlet else 0
    res["crash_lines"] = crash_lines(text)[:5]
    res.update(verdict=verdict, exit_code=code, total=total, passed=passed, failed=failed, reason=reason,
               log=str(log), log_tail=tail(text))
    (out / "result.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--engine", choices=["5.7", "5.8", "all"], required=True)
    ap.add_argument("--mode", choices=["boot", "automation", "functional", "gauntlet", "target"], required=True)
    ap.add_argument("--build", help="target mode: path to the packaged build")
    ap.add_argument("--platform")
    ap.add_argument("--device")
    ap.add_argument("--resume-on-crash", action="store_true", help="pass -ResumeOnCriticalFailure (gauntlet/target)")
    ap.add_argument("--accept-resumed-crash", action="store_true", help="let tests decide after a resumed crash (default: CRASH)")
    ap.add_argument("--gauntlet-test", help="project Gauntlet test, e.g. \"MyTest(foo,bar='x')\"")
    ap.add_argument("--filter")
    ap.add_argument("--render", action="store_true", help="kept for compatibility: -RenderOffScreen -muteaudio is always used (never -nullrhi)")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--uproject")
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--config", default=str(REPO / "project.yaml"))
    a = ap.parse_args(argv)
    if a.filter is None and a.mode == "boot":
        a.filter = ""
    versions = ["5.7", "5.8"] if a.engine == "all" else [a.engine]
    if a.engine == "all":
        p57, p58 = (_local_value(a.config, "project_5_7"), _local_value(a.config, "project_5_8"))
        if p57 and p58 and os.path.normcase(os.path.abspath(p57)) == os.path.normcase(os.path.abspath(p58)):
            print(json.dumps([dict(engine="all", verdict="ENV_BLOCKED", reason="5.7 and 5.8 point at the same project; use one copy per engine")]))
            return 1
    results = [one_engine(v, a) for v in versions]
    print(json.dumps(results, indent=2))
    return 0 if results and all(r["verdict"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())

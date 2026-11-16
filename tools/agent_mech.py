#!/usr/bin/env python3
"""agent_mech.py - the mechanical duties of eight agents as deterministic commands (stdlib only, read-only, no network).
Spec: docs/TEAM-SYSTEM-SPEC.md section 23. The agent runs the command first and keeps only the judgment step.
It never writes a file, never decides a verdict the agent owns, and never guesses missing data.

  route --agent A                 the scripts agent A runs first (existing .claude/scripts/*.sh and tools/*.py included)
                                  and what stays with the agent; agents: release-manager, qa-lead, qa-tester,
                                  devops-engineer, localization-lead, performance-analyst, security-engineer, producer
  release-version [--bump major|minor|patch] [--build N]
                                  the project version (Config/DefaultGame.ini ProjectVersion, else VERSION), validated as
                                  MAJOR.MINOR.PATCH[.BUILD]; --bump computes the next one and refuses a version already
                                  released (CHANGELOG.md heading or a production/releases/ file name): a version is never reused
  release-changelog --version V   is there a CHANGELOG.md heading for V; the headings found
  release-checklist --version V [--launch YYYY-MM-DD --cert-days N] [--today YYYY-MM-DD]
                                  the release pipeline order and the release-day checklist (release-manager.md), the evidence
                                  commands, and with a launch date + cert lead time the latest first submission (one cert
                                  iteration allowed) and the remaining buffer
  release-rollback --version V [--previous P]
                                  the hotfix process (release-manager.md) for the release tag of V and the rollback target
                                  (the release before V in CHANGELOG.md, or --previous)
  qa-gate [--type T] [--smoke]    effective evidence requirement and gate level per story type from qa.level (else
                                  modes.rigor) and testing.strict.* (project.local.yaml, project.yaml, legacy bool, defaults)
  bug-next-id                     next BUG-NNNN in production/qa/bugs/ (one past the highest, four digits)
  regression-checklist --bug BUG-NNNN [--date YYYY-MM-DD]
                                  label "Regression: [BUG-ID] - [system] - [date]" and the item skeleton (qa-tester.md)
  ci-check                        local tests (no GitHub, docs/standards/local-only-vcs.md): the local test command
                                  (commands.test of project.yaml, else python -m unittest over tools/test_*.py) and the test
                                  files found; .github/workflows/ci.yml is reported as an unused template, never required
  loc-check --dir D [--base L]    string tables (JSON: D/<locale>/*.json, D/<locale>.json, D/*-<locale>.json, D/*_<locale>.json;
                                  gettext: D/**/<locale>/*.po): keys missing or extra against the base locale, empty values,
                                  values equal to their key, key naming (dot notation), ICU plural messages without `other`
  loc-extract [--src DIR]         LOCTEXT / NSLOCTEXT entries in C++ (namespace, key, text), keys reused with another text,
                                  and FText::FromString / AsCultureInvariant over a string literal (hardcoded-text candidates)
  perf-compare --metrics FILE [--previous FILE]
                                  measured values (JSON: fps, frame_ms, draw_calls, memory_mb) against performance.* budgets of
                                  project.yaml -> OK / OVER / NOT_ASSESSED (an unset budget is never a pass); with --previous the
                                  change per metric and REGRESSED rows; performance.enforce is reported, not applied
  third-party                     tools/third_party_check.py (licence file + inventory entry per plugin) in the JSON envelope

Global: --root DIR (also after the sub-command), --json (also before it): one object {"ok","code","message","data"}.
Exit codes (as step.py / gate_precheck.py / ask.py): 0 ok | 1 refused or finding (OVER, missing entry, violation) |
2 bad argument or data | 3 not ready: data missing -> data.questions [{section, check, question, why}], ask the producer
via tools/ask.py, never guess.
"""
import datetime
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import step as S  # noqa: E402  (envelope, exit codes, parser)

ENC = "utf-8"

# ---------------------------------------------------------------- routes (what is scripted, what stays with the agent)
ROUTES = {
    "release-manager": {
        "first": ["python tools/agent_mech.py release-version [--bump patch]",
                  "python tools/agent_mech.py release-changelog --version V",
                  "python tools/agent_mech.py release-checklist --version V [--launch D --cert-days N]",
                  "python tools/agent_mech.py release-rollback --version V",
                  "python tools/build_release.py --verify",
                  "python tools/gate_precheck.py phase release",
                  "bash .claude/scripts/bug-stats.sh"],
        "decides": "MAJOR/MINOR/PATCH class of the change, changelog wording, go/no-go, platform and cert items, the rollback plan text."},
    "qa-lead": {
        "first": ["python tools/agent_mech.py qa-gate",
                  "bash .claude/scripts/story-facts.sh --sprint --lint",
                  "bash .claude/scripts/bug-stats.sh",
                  "bash .claude/scripts/flaky-stats.sh"],
        "decides": "story type when unclassified, severity in triage, testability of criteria, sign-off and gate verdicts."},
    "qa-tester": {
        "first": ["bash .claude/scripts/test-run.sh unreal",
                  "bash .claude/scripts/test-scaffold.sh unreal --dry-run",
                  "python tools/agent_mech.py bug-next-id",
                  "python tools/agent_mech.py regression-checklist --bug BUG-NNNN",
                  "bash .claude/scripts/flaky-stats.sh",
                  "bash .claude/scripts/bug-stats.sh"],
        "decides": "test case content (steps, expected result, pass criteria), the edge cases and downstream systems in a regression checklist, bug report text."},
    "devops-engineer": {
        "first": ["python tools/agent_mech.py ci-check",
                  "python tools/toolchain.py require --agent devops-engineer --category version-control"],
        "decides": "the diagnosis of a failing step (capability, real failure, flake), the fix and its trade-off, the branching rules."},
    "localization-lead": {
        "first": ["python tools/agent_mech.py loc-extract",
                  "python tools/agent_mech.py loc-check --dir <string table dir> --base <locale>"],
        "decides": "fallback chains, context notes and character limits for translators, cultural review, how to fix a locale gap."},
    "performance-analyst": {
        "first": ["python tools/agent_mech.py perf-compare --metrics FILE [--previous FILE]"],
        "decides": "the profile capture to take, bottleneck causes, prioritised recommendations and their owners."},
    "security-engineer": {
        "first": ["python tools/agent_mech.py third-party", "python tools/third_party_check.py"],
        "decides": "severity of every finding, the audit itself, remediation and the sweep for a pattern."},
    "producer": {
        "first": ["bash .claude/scripts/project-state.sh",
                  "bash .claude/scripts/story-status.sh",
                  "bash .claude/scripts/content-count.sh registry",
                  "bash .claude/scripts/plan-math.sh progress",
                  "bash .claude/scripts/bug-stats.sh",
                  "python tools/team.py status"],
        "decides": "scope, priorities, risks and their mitigation, the options and the recommendation, gate verdicts."},
}

PIPELINE = ["Build", "Test", "Cert", "Submit", "Verify", "Launch"]
RELEASE_DAY = ["Build is live on all target storefronts", "Store pages display correctly (pricing, descriptions, media)",
               "Download and install works on all platforms", "Day-one patch deployed (if applicable)",
               "Analytics and telemetry are receiving data", "Crash reporting is active and dashboard is monitored",
               "Community channels have launch announcements posted", "Social media posts scheduled or published",
               "Support team briefed on known issues and FAQ", "On-call team confirmed and reachable",
               "Press/influencer keys distributed"]
HOTFIX = ["Branch from the release tag {tag}", "Apply minimal fix, no feature work", "QA verifies fix and regression",
          "Fast-track certification if required", "Deploy with patch notes",
          "Merge the fix to `main` (the trunk) as well, so the next release has it"]
STORY_TYPES = ("logic", "integration", "visual", "ui", "config")
STRICT_DEFAULT = {"logic": True, "integration": True, "visual": True, "ui": True, "config": False}
EVIDENCE = {"logic": "Automated unit test in tests/unit/[system]/", "integration": "Integration test OR documented playtest",
            "visual": "Retained screenshot + lead sign-off in production/qa/evidence/",
            "ui": "Retained screenshot of each screen touched", "config": "Smoke check pass"}
REQUIRED = {"minimal": {"logic": "no", "integration": "no", "visual": "yes", "ui": "yes", "config": "no"},
            "standard": {"logic": "yes", "integration": "yes", "visual": "yes", "ui": "yes", "config": "advisory"},
            "full": {"logic": "yes", "integration": "yes", "visual": "yes", "ui": "yes", "config": "yes"}}
BUDGETS = (("target_framerate", "fps", "min"), ("frame_budget_ms", "frame_ms", "max"),
           ("draw_call_limit", "draw_calls", "max"), ("memory_ceiling_mb", "memory_mb", "max"))


# ---------------------------------------------------------------- helpers
def q(section, check, question, why):
    return {"section": section, "check": check, "question": question, "why": why}


def not_ready(message, questions, data=None):
    d = {"reason": "not_ready", "questions": questions}
    d.update(data or {})
    lines = ["QUESTION for producer [%s]: %s" % (x["section"], x["question"]) for x in questions]
    lines.append("  check the register first: python tools/ask.py find \"<words>\"; record: python tools/ask.py ask --section <s> --question \"...\" --by <you> --why \"...\"")
    return S.Res(False, S.EXIT_NOT_READY, message, d, lines)


def read(root, rel):
    fp = os.path.join(root, *rel.split("/"))
    if not os.path.isfile(fp):
        return None
    with open(fp, "rb") as f:
        raw = f.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        return raw.decode(ENC)
    except UnicodeDecodeError:
        raise S.Bad("%s is not UTF-8" % rel)


def parse_date(s, what):
    try:
        return datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        raise S.Bad("%s must be YYYY-MM-DD, got %r" % (what, s))


def today(a):
    return parse_date(a.today, "--today") if getattr(a, "today", None) else datetime.date.today()


def yaml_map(text):
    """Indentation-based reader for the mapping/scalar subset of project.yaml (lists and flow values are skipped)."""
    out = {}
    stack = [(-1, out)]
    for ln in (text or "").splitlines():
        if not ln.strip() or ln.lstrip().startswith(("#", "-")):
            continue
        m = re.match(r"^( *)([A-Za-z0-9_.-]+):(?:[ \t]+(.*))?$", ln.rstrip())
        if not m:
            continue
        ind, key, val = len(m.group(1)), m.group(2), (m.group(3) or "")
        val = re.sub(r"[ \t]+#.*$", "", val).strip() if not val.startswith(("'", '"')) else val.strip()
        if val[:1] in ("'", '"'):
            mq = re.match(r"^(['\"])(.*?)\1", val)
            val = mq.group(2) if mq else val.strip("'\"")
        while stack and stack[-1][0] >= ind:
            stack.pop()
        parent = stack[-1][1] if stack else out
        if not isinstance(parent, dict):
            continue
        if val == "" or val.startswith("#"):
            parent[key] = {}
            stack.append((ind, parent[key]))
        else:
            parent[key] = val
    return out


def yget(d, dotted):
    cur = d
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def config(root):
    return yaml_map(read(root, "project.local.yaml")), yaml_map(read(root, "project.yaml"))


def as_bool(v, key):
    if isinstance(v, str) and v.lower() in ("true", "yes", "on"):
        return True
    if isinstance(v, str) and v.lower() in ("false", "no", "off"):
        return False
    raise S.Bad("%s must be true or false, got %r" % (key, v))


VER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:\.(\d+))?$")


def project_version(root):
    ini = read(root, "Config/DefaultGame.ini")
    if ini:
        m = re.search(r"(?m)^\s*ProjectVersion\s*=\s*(\S+)\s*$", ini)
        if m:
            return m.group(1), "Config/DefaultGame.ini ProjectVersion"
    v = read(root, "VERSION")
    if v and v.strip():
        return v.strip().splitlines()[0].strip(), "VERSION"
    return None, None


def changelog_versions(text):
    """Versions named by CHANGELOG.md headings (`## [1.2.0]`, `## 1.2.0`, `## v1.2.0 - date`), in file order."""
    out = []
    for m in re.finditer(r"(?m)^#{1,3}\s+\[?v?(\d+\.\d+\.\d+(?:\.\d+)?)\]?", text or ""):
        if m.group(1) not in out:
            out.append(m.group(1))
    return out


def released(root, ver):
    hits = []
    if ver in changelog_versions(read(root, "CHANGELOG.md")):
        hits.append("CHANGELOG.md")
    rel = os.path.join(root, "production", "releases")
    if os.path.isdir(rel):
        for f in sorted(os.listdir(rel)):
            if re.search(r"(?<![\d.])v?%s(?![\d])" % re.escape(ver), f):
                hits.append("production/releases/" + f)
    return hits


# ---------------------------------------------------------------- route
def cmd_route(a, root):
    ag = a.agent
    if not ag:
        raise S.Bad("--agent required (one of: %s)" % ", ".join(sorted(ROUTES)))
    if ag not in ROUTES:
        raise S.Bad("no mechanical route for %r (agents: %s)" % (ag, ", ".join(sorted(ROUTES))))
    r = ROUTES[ag]
    lines = ["run first:"] + ["  " + c for c in r["first"]] + ["the agent decides: " + r["decides"]]
    return S.good("route for %s" % ag, {"agent": ag, "first": r["first"], "agent_decides": r["decides"]}, lines)


# ---------------------------------------------------------------- release-manager
def cmd_release_version(a, root):
    ver, src = project_version(root)
    if not ver:
        return not_ready("no project version found", [q("release", "version", "What version number is this release working to? (no ProjectVersion in Config/DefaultGame.ini and no VERSION file)", "versioning and the release checklist need the current version")])
    m = VER_RE.match(ver)
    if not m:
        raise S.Bad("version %r from %s is not MAJOR.MINOR.PATCH[.BUILD]" % (ver, src))
    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    data = {"version": ver, "source": src, "semver": "%d.%d.%d" % (major, minor, patch), "build": int(m.group(4)) if m.group(4) else None,
            "released_in": released(root, "%d.%d.%d" % (major, minor, patch))}
    lines = ["version %s (%s)" % (ver, src)]
    if a.bump:
        if a.bump not in ("major", "minor", "patch"):
            raise S.Bad("--bump must be major, minor or patch")
        nxt = {"major": (major + 1, 0, 0), "minor": (major, minor + 1, 0), "patch": (major, minor, patch + 1)}[a.bump]
        nv = "%d.%d.%d" % nxt
        data.update({"bump": a.bump, "next": nv})
        hits = released(root, nv)
        if hits:
            data["next_released_in"] = hits
            return S.refuse("version_reused", "REFUSED: %s is already released (%s); a version names exactly one build" % (nv, ", ".join(hits)), data)
        lines.append("next (%s): %s" % (a.bump, nv))
    if a.build is not None:
        if not re.match(r"^\d+$", a.build):
            raise S.Bad("--build must be a non-negative integer")
        base = data.get("next") or data["semver"]
        data["internal"] = "%s.%d" % (base, int(a.build))
        lines.append("internal build number: " + data["internal"])
    return S.good(lines[-1], data, lines[:-1])


def cmd_release_changelog(a, root):
    if not a.version:
        return not_ready("--version missing", [q("release", "version", "Which version is the changelog for?", "the changelog entry is looked up by version")])
    text = read(root, "CHANGELOG.md")
    if text is None:
        return not_ready("no CHANGELOG.md", [q("release", "changelog", "Where is the project changelog kept? (no CHANGELOG.md in the root)", "the changelog check needs the file")])
    vers = changelog_versions(text)
    data = {"version": a.version, "headings": vers, "unreleased_section": bool(re.search(r"(?mi)^#{1,3}\s+\[?unreleased", text))}
    if a.version.lstrip("v") in vers:
        return S.good("CHANGELOG.md has an entry for %s" % a.version, data)
    return S.refuse("no_changelog_entry", "MISSING: CHANGELOG.md has no heading for %s" % a.version, data)


def cmd_release_checklist(a, root):
    if not a.version:
        return not_ready("--version missing", [q("release", "version", "What version number and target date are we working to?", "the release checklist is per version")])
    data = {"version": a.version, "pipeline": PIPELINE, "release_day": RELEASE_DAY,
            "evidence_commands": ["python tools/build_release.py --verify", "python tools/gate_precheck.py phase release",
                                  "bash .claude/scripts/bug-stats.sh", "python tools/agent_mech.py release-changelog --version %s" % a.version]}
    lines = ["Release pipeline (strict order): " + " -> ".join(PIPELINE), "Release-day checklist:"] + ["- [ ] " + x for x in RELEASE_DAY]
    if a.launch or a.cert_days:
        if not (a.launch and a.cert_days):
            return not_ready("launch date and cert lead time go together", [q("release", "schedule", "What is the launch date and the certification lead time (days)?", "the submission window is worked back from both")])
        launch = parse_date(a.launch, "--launch")
        if not re.match(r"^\d+$", a.cert_days) or int(a.cert_days) <= 0:
            raise S.Bad("--cert-days must be a positive integer")
        n, t = int(a.cert_days), today(a)
        latest = launch - datetime.timedelta(days=2 * n)
        buffer_days = (latest - t).days
        data["schedule"] = {"launch": launch.isoformat(), "cert_days": n, "today": t.isoformat(),
                            "latest_first_submission": latest.isoformat(), "buffer_days": buffer_days,
                            "rejection_consumes_buffer": buffer_days < 0,
                            "rule": "latest first submission = launch - 2 x cert lead time (one cert iteration allowed)"}
        lines.append("latest first submission %s (buffer %d days)%s" % (latest.isoformat(), buffer_days, "; a rejection would consume the remaining buffer" if buffer_days < 0 else ""))
    lines.append("evidence: " + "; ".join(data["evidence_commands"]))
    return S.good("release checklist for %s" % a.version, data, lines)


def cmd_release_rollback(a, root):
    if not a.version:
        return not_ready("--version missing", [q("release", "version", "Which released version needs the hotfix or rollback?", "the process starts from that release tag")])
    prev = a.previous
    if not prev:
        vers = changelog_versions(read(root, "CHANGELOG.md"))
        v = a.version.lstrip("v")
        if v in vers and vers.index(v) + 1 < len(vers):
            prev = vers[vers.index(v) + 1]
    tag = "v" + a.version.lstrip("v")
    steps = [s.format(tag=tag) for s in HOTFIX]
    data = {"version": a.version, "release_tag": tag, "hotfix_steps": steps, "rollback_target": prev}
    if not prev:
        return not_ready("no earlier release found for %s" % a.version, [q("release", "rollback", "Which earlier release is the rollback target for %s? (none below it in CHANGELOG.md)" % a.version, "a rollback plan needs a known-good build")], data)
    lines = ["hotfix process from %s:" % tag] + ["  %d. %s" % (i + 1, s) for i, s in enumerate(steps)] + ["rollback target: %s" % prev]
    return S.good("rollback target %s" % prev, data, lines)


# ---------------------------------------------------------------- qa-lead / qa-tester
def strict_for(local, proj, t, smoke):
    for cfg, src in ((local, "project.local.yaml"), (proj, "project.yaml")):
        v = yget(cfg, "testing.strict." + t)
        if v is not None and not isinstance(v, dict):
            return as_bool(v, "testing.strict." + t), src
        legacy = yget(cfg, "testing.strict")
        if isinstance(legacy, str):
            return as_bool(legacy, "testing.strict"), src + " (legacy bool)"
    if smoke and t == "config":
        return True, "default (smoke-check: build-health gate)"
    return STRICT_DEFAULT[t], "default"


def cmd_qa_gate(a, root):
    local, proj = config(root)
    level, src = yget(proj, "qa.level"), "project.yaml qa.level"
    if not isinstance(level, str):
        rigor = yget(local, "modes.rigor") if isinstance(yget(local, "modes.rigor"), str) else yget(proj, "modes.rigor")
        level, src = rigor, "modes.rigor"
    if not isinstance(level, str) or not level:
        return not_ready("qa.level not resolvable", [q("qa", "qa.level", "Which qa.level applies (minimal, standard or full)? Neither qa.level nor modes.rigor is set in project.yaml.", "the evidence requirement per story type depends on it")])
    level = level.lower()
    if level not in REQUIRED:
        raise S.Bad("qa.level %r is not minimal, standard or full" % level)
    types = STORY_TYPES
    if a.type:
        if a.type.lower() not in STORY_TYPES:
            raise S.Bad("--type must be one of %s" % ", ".join(STORY_TYPES))
        types = (a.type.lower(),)
    rows, lines = [], ["qa.level %s (%s)" % (level, src)]
    for t in types:
        st, ssrc = strict_for(local, proj, t, a.smoke)
        req = REQUIRED[level][t]
        gate = "WAIVED" if req == "no" else ("ADVISORY" if req == "advisory" else ("BLOCKING" if st else "ADVISORY"))
        rows.append({"type": t, "evidence": EVIDENCE[t], "required": req, "strict": st, "strict_source": ssrc, "gate": gate})
        lines.append("  %-11s %-8s required=%-8s strict=%s (%s)" % (t, gate, req, st, ssrc))
    cov = yget(proj, "qa.coverage_minimum")
    data = {"qa_level": level, "qa_level_source": src, "types": rows, "smoke_context": bool(a.smoke),
            "coverage_minimum": cov if level == "full" else None}
    if level != "full" and isinstance(cov, str) and cov.lower() not in ("null", "~", ""):
        lines.append("  note: qa.coverage_minimum is set but qa.level is not full - not enforced")
    return S.good("gate levels at qa.level %s" % level, data, lines)


def bug_files(root):
    d = os.path.join(root, "production", "qa", "bugs")
    return d, (sorted(f for f in os.listdir(d) if re.match(r"^BUG-\d+\.md$", f)) if os.path.isdir(d) else [])


def cmd_bug_next_id(a, root):
    d, fs = bug_files(root)
    nums = [int(re.match(r"^BUG-(\d+)", f).group(1)) for f in fs]
    nxt = "BUG-%04d" % ((max(nums) if nums else 0) + 1)
    return S.good(nxt, {"next": nxt, "path": "production/qa/bugs/%s.md" % nxt, "existing": len(fs), "highest": max(nums) if nums else None})


def field(text, name):
    m = re.search(r"(?mi)^\s*(?:-\s*)?\*\*%s\*\*\s*:\s*(.+?)\s*$" % re.escape(name), text)
    v = m.group(1).strip() if m else None
    return None if not v or (v.startswith("[") and v.endswith("]")) else v


def cmd_regression_checklist(a, root):
    if not a.bug or not re.match(r"^BUG-\d+$", a.bug):
        raise S.Bad("--bug BUG-NNNN required")
    text = read(root, "production/qa/bugs/%s.md" % a.bug)
    if text is None:
        raise S.Bad("no production/qa/bugs/%s.md" % a.bug)
    system = field(text, "System")
    data = {"bug": a.bug, "title": field(text, "Title"), "severity": field(text, "Severity"), "status": field(text, "Status"), "system": system}
    if not system:
        return not_ready("%s names no System" % a.bug, [q("qa", "system", "Which system does the fix for %s touch? (no `- **System**:` line)" % a.bug, "a regression checklist is scoped to the systems the fix touches")], data)
    d = a.date or datetime.date.today().isoformat()
    parse_date(d, "--date")
    label = "Regression: %s - %s - %s" % (a.bug, system, d)
    items = [{"area": "the specific bug scenario (must not recur)", "what": None, "how_verified": None, "failure_looks_like": None},
             {"area": "related edge cases in %s" % system, "what": None, "how_verified": None, "failure_looks_like": None},
             {"area": "downstream systems that consume the fixed code path", "what": None, "how_verified": None, "failure_looks_like": None}]
    data.update({"label": label, "scope": "targeted (not a full-game pass)", "items": items,
                 "agent_fills": "what / how_verified / failure_looks_like per item, and which downstream systems"})
    md = ["## " + label] + ["- [ ] %s: what=__ ; verified by=__ ; failure looks like=__" % i["area"] for i in items]
    data["markdown"] = "\n".join(md) + "\n"
    return S.good(label, data, md)


# ---------------------------------------------------------------- devops-engineer
LOCAL_TEST_CMD = 'python -m unittest discover -s tools -p "test_*.py"'


def cmd_ci_check(a, root):
    """Local-only tests (owner decision, docs/standards/local-only-vcs.md): no GitHub workflow is expected."""
    local, proj = config(root)
    cmds = {"build": yget(proj, "commands.build"), "test": yget(proj, "commands.test")}
    files = sorted(os.path.relpath(p, root).replace(os.sep, "/") for p in
                   glob.glob(os.path.join(root, "tools", "test_*.py")) + [x for x in glob.glob(os.path.join(root, "tests", "**", "*"), recursive=True) if os.path.isfile(x)])
    command = cmds["test"] or (LOCAL_TEST_CMD if any(f.startswith("tools/") for f in files) else None)
    ci_yml = ".github/workflows/ci.yml"
    data = {"mode": "local", "test_command": command, "test_files": files[:50], "test_file_count": len(files),
            "workflow_required": False, "ci_yml": ("present, unused by owner decision" if os.path.isfile(os.path.join(root, *ci_yml.split("/"))) else "absent"),
            "commands": {k: (v if v is not None else "unset (engine-typical default)") for k, v in cmds.items()},
            "note": "tests run locally before a local merge; the agent runs the command and reads the result"}
    if not command:
        return not_ready("no local tests: no tools/test_*.py and no commands.test", [q("release", "ci", "Which local test command does the project use? (commands.test in project.yaml; no GitHub workflow)", "tests must run locally before every local merge")], data)
    lines = ["local test command: %s" % command, "test files: %d" % len(files), "%s: %s" % (ci_yml, data["ci_yml"]),
             "project.yaml commands.build: %s; commands.test: %s" % (data["commands"]["build"], data["commands"]["test"])]
    return S.good("local tests defined: %s (%d test file(s)); no GitHub workflow required" % (command, len(files)), data, lines)


# ---------------------------------------------------------------- localization-lead
KEY_RE = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)+$")
LOC_RE = re.compile(r"^[a-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*$")


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = "%s.%s" % (prefix, k) if prefix else str(k)
        if isinstance(v, dict):
            out.update(flatten(v, key))
        else:
            out[key] = v
    return out


def load_json_table(fp):
    with open(fp, "rb") as f:
        raw = f.read()
    try:
        obj = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as e:
        raise S.Bad("%s: not valid UTF-8 JSON (%s)" % (fp, e))
    if not isinstance(obj, dict):
        raise S.Bad("%s: top level is not an object" % fp)
    return flatten(obj)


def load_po(fp):
    out, ctx, mid, mstr, cur = {}, None, None, None, None
    with open(fp, encoding="utf-8-sig", errors="replace") as f:
        lines = f.read().splitlines() + [""]

    def flush():
        if mid is not None and (mid or ctx):
            out[ctx if ctx else mid] = mstr or ""
    for ln in lines:
        s = ln.strip()
        m = re.match(r'^(msgctxt|msgid|msgstr)\s+"(.*)"$', s)
        if m:
            if m.group(1) == "msgctxt" or (m.group(1) == "msgid" and cur == "msgstr"):
                flush()
                if m.group(1) == "msgctxt":
                    ctx, mid, mstr = None, None, None
                else:
                    ctx, mstr = None, None
            if m.group(1) == "msgctxt":
                ctx = m.group(2)
            elif m.group(1) == "msgid":
                mid = m.group(2)
            else:
                mstr = m.group(2)
            cur = m.group(1)
        elif s.startswith('"') and s.endswith('"') and cur:
            val = s[1:-1]
            if cur == "msgctxt":
                ctx = (ctx or "") + val
            elif cur == "msgid":
                mid = (mid or "") + val
            else:
                mstr = (mstr or "") + val
        elif not s:
            flush()
            ctx, mid, mstr, cur = None, None, None, None
    return out


def discover_tables(base):
    tables = {}  # locale -> {key: value}; files per locale

    def add(loc, ns, entries, fp):
        t = tables.setdefault(loc, {"entries": {}, "files": []})
        t["files"].append(os.path.relpath(fp, base).replace(os.sep, "/"))
        for k, v in entries.items():
            t["entries"][("%s:%s" % (ns, k)) if ns else k] = v
    for fp in sorted(glob.glob(os.path.join(base, "*", "*.json"))):
        loc = os.path.basename(os.path.dirname(fp))
        if LOC_RE.match(loc):
            add(loc, os.path.splitext(os.path.basename(fp))[0], load_json_table(fp), fp)
    for fp in sorted(glob.glob(os.path.join(base, "*.json"))):
        name = os.path.splitext(os.path.basename(fp))[0]
        m = re.match(r"^(?:.+[-_])?([a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)$", name)
        if m and LOC_RE.match(m.group(1)):
            add(m.group(1), "", load_json_table(fp), fp)
    for fp in sorted(glob.glob(os.path.join(base, "**", "*.po"), recursive=True)):
        loc = os.path.basename(os.path.dirname(fp))
        if LOC_RE.match(loc):
            add(loc, os.path.splitext(os.path.basename(fp))[0], load_po(fp), fp)
    return tables


def plural_without_other(v):
    return isinstance(v, str) and re.search(r"\{\s*\w+\s*,\s*(plural|selectordinal)\s*,", v) and not re.search(r"\bother\s*\{", v)


def cmd_loc_check(a, root):
    if not a.dir:
        return not_ready("--dir missing", [q("narrative", "string_tables", "Where are the string tables (locale files) kept?", "the locale check compares every locale with the base one")])
    base_dir = os.path.join(root, a.dir) if not os.path.isabs(a.dir) else a.dir
    if not os.path.isdir(base_dir):
        raise S.Bad("no directory %s" % a.dir)
    tables = discover_tables(base_dir)
    if not tables:
        return not_ready("no string tables found under %s" % a.dir, [q("narrative", "string_tables", "Which files under %s are the string tables, and in which format?" % a.dir, "no JSON or .po locale files were recognised")])
    if not a.base:
        return not_ready("--base missing", [q("narrative", "base_locale", "Which locale is the base (source) locale? Found: %s" % ", ".join(sorted(tables)), "missing and extra keys are counted against the base locale")], {"locales": sorted(tables)})
    if a.base not in tables:
        raise S.Bad("base locale %r not found (found: %s)" % (a.base, ", ".join(sorted(tables))))
    base = tables[a.base]["entries"]
    issues, per = [], {}
    for k, v in sorted(base.items()):
        short = k.split(":", 1)[-1]
        if not KEY_RE.match(short):
            issues.append({"locale": a.base, "key": k, "issue": "key_not_dot_notation"})
        if plural_without_other(v):
            issues.append({"locale": a.base, "key": k, "issue": "plural_without_other"})
    for loc in sorted(tables):
        ent = tables[loc]["entries"]
        miss = sorted(set(base) - set(ent))
        extra = sorted(set(ent) - set(base))
        empty = sorted(k for k, v in ent.items() if v is None or (isinstance(v, str) and not v.strip()))
        raw = sorted(k for k, v in ent.items() if isinstance(v, str) and v.strip() == k.split(":", 1)[-1])
        plural = sorted(k for k, v in ent.items() if loc != a.base and plural_without_other(v))
        per[loc] = {"files": tables[loc]["files"], "keys": len(ent), "missing": miss, "extra": extra, "empty": empty, "value_is_key": raw, "plural_without_other": plural}
        for kind, ks in (("missing", miss), ("extra", extra), ("empty", empty), ("value_is_key", raw), ("plural_without_other", plural)):
            for k in ks:
                issues.append({"locale": loc, "key": k, "issue": kind})
    data = {"dir": a.dir, "base": a.base, "locales": per, "issues": issues, "issue_count": len(issues)}
    lines = ["%-8s keys=%d missing=%d extra=%d empty=%d value_is_key=%d plural_without_other=%d" % (l, p["keys"], len(p["missing"]), len(p["extra"]), len(p["empty"]), len(p["value_is_key"]), len(p["plural_without_other"])) for l, p in per.items()]
    if issues:
        return S.refuse("locale_issues", "%d locale issue(s)" % len(issues), data, lines=lines)
    return S.good("all %d locale(s) match the base %s" % (len(per), a.base), data, lines)


LOCTEXT = re.compile(r'\bLOCTEXT\s*\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)')
NSLOCTEXT = re.compile(r'\bNSLOCTEXT\s*\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)')
NS_DEF = re.compile(r'^\s*#\s*define\s+LOCTEXT_NAMESPACE\s+"([^"]*)"')
NS_UNDEF = re.compile(r'^\s*#\s*undef\s+LOCTEXT_NAMESPACE')
HARD = re.compile(r'\bFText::(FromString|AsCultureInvariant)\s*\(\s*(?:TEXT\s*\(\s*)?"((?:[^"\\]|\\.)*)"')


def cmd_loc_extract(a, root):
    src = a.src or "Source"
    sd = os.path.join(root, src) if not os.path.isabs(src) else src
    if not os.path.isdir(sd):
        return not_ready("no %s directory" % src, [q("code", "source_dir", "Where is the C++ source to scan for localized text? (no %s/)" % src, "string extraction reads LOCTEXT/NSLOCTEXT from the source")])
    entries, hard = [], []
    for dp, ds, fs in os.walk(sd):
        ds[:] = sorted(d for d in ds if d not in ("ThirdParty", "Intermediate", "Binaries"))
        for fn in sorted(fs):
            if not fn.endswith((".cpp", ".h", ".hpp", ".inl")):
                continue
            fp = os.path.join(dp, fn)
            rel = os.path.relpath(fp, root).replace(os.sep, "/")
            ns = None
            with open(fp, encoding="utf-8-sig", errors="replace") as f:
                for i, ln in enumerate(f, 1):
                    m = NS_DEF.match(ln)
                    if m:
                        ns = m.group(1)
                        continue
                    if NS_UNDEF.match(ln):
                        ns = None
                        continue
                    if ln.lstrip().startswith("//"):
                        continue
                    for m in NSLOCTEXT.finditer(ln):
                        entries.append({"namespace": m.group(1), "key": m.group(2), "text": m.group(3), "file": rel, "line": i})
                    for m in LOCTEXT.finditer(ln):
                        entries.append({"namespace": ns, "key": m.group(1), "text": m.group(2), "file": rel, "line": i, **({"no_namespace": True} if ns is None else {})})
                    for m in HARD.finditer(ln):
                        if m.group(2):
                            hard.append({"call": "FText::" + m.group(1), "text": m.group(2), "file": rel, "line": i})
    seen, conflicts = {}, []
    for e in entries:
        k = (e["namespace"], e["key"])
        if k in seen and seen[k]["text"] != e["text"]:
            conflicts.append({"namespace": e["namespace"], "key": e["key"], "first": "%s:%d" % (seen[k]["file"], seen[k]["line"]), "second": "%s:%d" % (e["file"], e["line"])})
        seen.setdefault(k, e)
    data = {"src": src, "entries": entries, "count": len(entries), "key_conflicts": conflicts, "hardcoded_candidates": hard,
            "without_namespace": [e for e in entries if e.get("no_namespace")],
            "note": "candidates are observations; whether a string is player-facing is the agent's call"}
    lines = ["%d LOCTEXT/NSLOCTEXT entries, %d key conflict(s), %d hardcoded-text candidate(s), %d LOCTEXT without LOCTEXT_NAMESPACE" % (len(entries), len(conflicts), len(hard), len(data["without_namespace"]))]
    lines += ["  hardcoded? %s:%d %s(\"%s\")" % (h["file"], h["line"], h["call"], h["text"]) for h in hard[:50]]
    return S.good(lines[0], data, lines[1:])


# ---------------------------------------------------------------- performance-analyst
def num(v, what):
    try:
        return float(v)
    except (TypeError, ValueError):
        raise S.Bad("%s must be a number, got %r" % (what, v))


def load_metrics(root, path):
    fp = path if os.path.isabs(path) else os.path.join(root, path)
    if not os.path.isfile(fp):
        raise S.Bad("no metrics file %s" % path)
    try:
        with open(fp, "rb") as f:
            obj = json.loads(f.read().decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as e:
        raise S.Bad("%s: not valid UTF-8 JSON (%s)" % (path, e))
    if not isinstance(obj, dict):
        raise S.Bad("%s: top level is not an object" % path)
    return obj


def cmd_perf_compare(a, root):
    if not a.metrics:
        return not_ready("--metrics missing", [q("architecture", "metrics", "Which build and scene should the profile come from? Provide the measured values as JSON (fps, frame_ms, draw_calls, memory_mb).", "budgets are compared with measured values only - never with guesses")])
    m = load_metrics(root, a.metrics)
    prev = load_metrics(root, a.previous) if a.previous else None
    local, proj = config(root)
    enforce = yget(local, "performance.enforce") or yget(proj, "performance.enforce") or "warn"
    rows, qs, over, regressed = [], [], 0, 0
    for bkey, mkey, kind in BUDGETS:
        b = yget(proj, "performance." + bkey)
        b = None if (b is None or isinstance(b, dict) or str(b).lower() in ("", "null", "~")) else num(b, "performance." + bkey)
        v = m.get(mkey)
        v = None if v is None else num(v, mkey)
        row = {"budget_key": "performance." + bkey, "metric": mkey, "budget": b, "actual": v, "rule": "actual >= budget" if kind == "min" else "actual <= budget"}
        if b is None:
            row["status"] = "NOT_ASSESSED"
            row["why"] = "no committed budget"
            qs.append(q("architecture", "performance." + bkey, "What is the committed budget for performance.%s? (unset in project.yaml)" % bkey, "an unset budget is reported NOT_ASSESSED, never as met"))
        elif v is None:
            row["status"] = "NOT_ASSESSED"
            row["why"] = "no measured value"
            qs.append(q("architecture", mkey, "Which profile capture provides %s for this build?" % mkey, "a budget cannot be checked without a measurement"))
        else:
            ok = v >= b if kind == "min" else v <= b
            row["status"] = "OK" if ok else "OVER"
            over += 0 if ok else 1
        if prev is not None and v is not None and prev.get(mkey) is not None:
            pv = num(prev.get(mkey), "previous " + mkey)
            row["previous"] = pv
            row["delta"] = round(v - pv, 6)
            row["regressed"] = (v < pv) if kind == "min" else (v > pv)
            regressed += 1 if row["regressed"] else 0
        rows.append(row)
    data = {"metrics_file": a.metrics, "build": m.get("build"), "previous_file": a.previous, "enforce": enforce, "rows": rows,
            "over": over, "regressed": regressed, "note": "performance.enforce (warn|block|off) is applied by the caller, not here"}
    lines = ["%-26s budget=%-8s actual=%-8s %s%s" % (r["budget_key"], r["budget"], r["actual"], r["status"], " REGRESSED" if r.get("regressed") else "") for r in rows]
    lines.append("performance.enforce: %s" % enforce)
    if over:
        if qs:
            data["questions"] = qs
        return S.refuse("over_budget", "%d metric(s) over budget" % over, data, lines=lines)
    if qs:
        res = not_ready("%d metric(s) NOT_ASSESSED" % len(qs), qs, data)
        res.lines = lines + res.lines
        return res
    return S.good("all budgets met (%d regression(s) since previous)" % regressed, data, lines)


# ---------------------------------------------------------------- security-engineer
def cmd_third_party(a, root):
    try:
        import third_party_check as TP
    except ImportError:
        return not_ready("tools/third_party_check.py not found", [q("code", "third_party_check", "tools/third_party_check.py is missing in this project; should it be installed?", "the third-party inventory check is that script")])
    errs = TP.check(root)
    data = {"violations": errs, "count": len(errs), "inventory": "docs/THIRD_PARTY_INVENTORY.md"}
    if errs:
        return S.refuse("third_party_violations", "%d third-party violation(s)" % len(errs), data, lines=errs)
    return S.good("third-party inventory OK", data)


def register(add):
    add("route", cmd_route, ("--agent", {}))
    add("release-version", cmd_release_version, ("--bump", {}), ("--build", {}))
    add("release-changelog", cmd_release_changelog, ("--version", {}))
    add("release-checklist", cmd_release_checklist, ("--version", {}), ("--launch", {}), ("--cert-days", {}), ("--today", {}))
    add("release-rollback", cmd_release_rollback, ("--version", {}), ("--previous", {}))
    add("qa-gate", cmd_qa_gate, ("--type", {}), ("--smoke", {"action": "store_true"}))
    add("bug-next-id", cmd_bug_next_id)
    add("regression-checklist", cmd_regression_checklist, ("--bug", {}), ("--date", {}))
    add("ci-check", cmd_ci_check)
    add("loc-check", cmd_loc_check, ("--dir", {}), ("--base", {}))
    add("loc-extract", cmd_loc_extract, ("--src", {}))
    add("perf-compare", cmd_perf_compare, ("--metrics", {}), ("--previous", {}))
    add("third-party", cmd_third_party)


def main(argv=None):
    return S.cli_main("agent_mech.py", __doc__, register, argv)


if __name__ == "__main__":
    sys.exit(main())

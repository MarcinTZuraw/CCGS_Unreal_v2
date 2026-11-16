#!/usr/bin/env python3
"""gate_precheck.py - scripted evidence before a step or a phase gate (stdlib only, read-only, no network).
Spec: docs/TEAM-SYSTEM-SPEC.md section 21 (v1.3.0 draft). Same file name and interface as the Godot variant.

  phase <phase> [--profile P]     evidence table for /gate-check: systems-design | technical-setup | pre-production |
                                  production | polish | release (the TARGET phase, as in /gate-check). Baseline = the `full`
                                  checklist of the gate files; the caller (the model) applies the workflow-tier reductions.
  step --agent A [--category C] [--paths p1,p2] [--require-file f1,f2] [--gdd g1,g2] [--checkpoint ID] [--profile P]
                                  precheck before starting a step: STOP absent, toolchain ready for the category, lock held on
                                  the paths, required files exist, GDD sections present, checkpoint open and owned
  gdd <file>[,<file>...] [--profile P]
                                  GDD section presence (same rules as .claude/scripts/gdd-structure-check.sh)
  list                            the phases and their check ids

Statuses per check: PASS | FAIL (artifact missing / refused) | NOT_READY (toolchain or login) | NOT_ASSESSED (cannot be decided
by a script: never reported as PASS) | INFO (advisory, does not change the exit code). It never judges quality or content.
--profile full|standard|minimal selects the GDD section set (default: modes.rigor of project.local.yaml / project.yaml, else standard).
Global: --root DIR (also after the sub-command), --json (also before it): one JSON object {"ok","code","message","data"}.
Exit codes: 0 no FAIL and nothing unassessed | 1 at least one FAIL (refused) | 2 bad argument or data | 3 no FAIL but NOT_READY or NOT_ASSESSED present.
"""
import fnmatch
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locks as L  # noqa: E402
import step as S  # noqa: E402
import team as T  # noqa: E402
import toolchain as TC  # noqa: E402

PASS, FAIL, NOT_READY, NOT_ASSESSED, INFO = "PASS", "FAIL", "NOT_READY", "NOT_ASSESSED", "INFO"
PHASES = ("systems-design", "technical-setup", "pre-production", "production", "polish", "release")
PROFILES = ("full", "standard", "minimal")
RIGOR_TO_PROFILE = {"minimal": "minimal", "standard": "standard", "full": "full"}

# Same eight sections and the same heading rule as gdd-structure-check.sh (the shell script stays the reference).
GDD_SECTIONS = (("Overview", "Overview"), ("Player Fantasy", "Player Fantasy"), ("Detailed Rules", "Detailed (Rules|Design)"),
                ("Formulas", "Formulas"), ("Edge Cases", "Edge Cases"), ("Dependencies", "Dependencies"),
                ("Tuning Knobs", "Tuning Knobs"), ("Acceptance Criteria", "Acceptance Criteria"))
GDD_REQUIRED = {"full": [s[0] for s in GDD_SECTIONS],
                "standard": ["Overview", "Detailed Rules", "Edge Cases", "Dependencies", "Acceptance Criteria"],  # Formulas: only if the system defines numeric rules (model decides)
                "minimal": []}
NOT_A_SYSTEM_GDD = ("game-concept.md", "systems-index.md", "game-pillars.md", "gameplay-tags.md", "fixture-swap-ledger.md", "entity-registry.md", "sound-bible.md")
CODE_EXT = (".cpp", ".h", ".hpp", ".cc", ".inl", ".cs")


def item(cid, status, message, **extra):
    d = {"id": cid, "status": status, "message": message}
    d.update(extra)
    return d


# ---------------------------------------------------------------- file helpers
def rel_fp(root, rel):
    return os.path.join(root, *rel.split("/"))


def read_text(root, rel):
    fp = rel_fp(root, rel)
    if not os.path.isfile(fp):
        return None
    txt = TC._read_text(fp)
    return txt


def gl(root, pattern):
    """Sorted repo-relative POSIX paths of FILES matching a glob (forward slashes, ** allowed)."""
    out = []
    for p in glob.glob(os.path.join(root, *pattern.split("/")), recursive=True):
        if os.path.isfile(p):
            out.append(L.fix_path(os.path.relpath(p, root)))
    return sorted(out)


def content_lines(txt):
    return [ln for ln in (txt or "").splitlines() if ln.strip()]


def yaml_block_value(txt, block, key):
    """Tiny reader for `block:` / `  key: value` pairs of project.yaml (no full YAML)."""
    m = re.search(r"(?ms)^%s:[ \t]*\r?\n((?:[ \t]+[^\r\n]*(?:\r?\n|\Z)|[ \t]*(?:\r?\n))*)" % re.escape(block), txt or "")
    if not m:
        return None
    k = re.search(r"(?m)^[ \t]+%s:[ \t]*\"?([^\"#\r\n]*?)\"?[ \t]*(?:#.*)?$" % re.escape(key), m.group(1))
    return k.group(1).strip() if k else None


def project_value(root, block, key):
    for rel in ("project.local.yaml", "project.yaml"):
        v = yaml_block_value(read_text(root, rel), block, key)
        if v:
            return v, rel
    return None, None


def resolve_profile(root, flag):
    if flag:
        if flag not in PROFILES:
            raise S.Bad("unknown profile %r (allowed: %s)" % (flag, ", ".join(PROFILES)))
        return flag, "flag"
    v, src = project_value(root, "modes", "rigor")
    if v and v.lower() in RIGOR_TO_PROFILE:
        return RIGOR_TO_PROFILE[v.lower()], src
    return "standard", "default"


# ---------------------------------------------------------------- reusable checks
def check_stop(root):
    stop = S.read_stop(root)
    if stop:
        return item("stop", FAIL, "STOP active: " + S.stop_text(stop), stop=stop)
    return item("stop", PASS, "no production/STOP")


def check_toolchain(root, agent, category):
    try:
        data = TC.load(root)
    except ValueError as e:
        raise S.Bad("production/toolchain.json is invalid: %s" % e)
    ok, reason, e = TC.evaluate(data, agent, category)
    if ok:
        return item("toolchain", PASS, "%s ready in category %s (program %s)" % (agent, category, e.get("program")), category=category)
    return item("toolchain", NOT_READY, "not ready for category %s (%s); STOP working, log a gap, ask the producer (toolchain-protocol)" % (category, reason),
                category=category, reason=reason, detail=TC.block_message(agent, category, reason, e))


def lock_covers(lock_path, rel):
    a, b = L.fix_path(lock_path).lower(), L.fix_path(rel).lower()
    return a == b or (a.endswith("/") and b.startswith(a))


def check_lock(root, agent, rel):
    cid = "lock:" + rel
    low = rel.lower()
    if any(low.startswith(x) for x in L.EXEMPT_PREFIXES):
        return item(cid, INFO, "%s is lock-exempt team state (no lock needed)" % rel)
    now = L.utcnow()
    mine, others = [], []
    for fp, d in L.all_locks(root):
        if d is None or L.is_expired(d, now):
            continue
        if L.overlaps(d["path"], rel):
            (mine if d["owner"] == agent else others).append(d)
    held = [d for d in mine if lock_covers(d["path"], rel)]
    if others:
        d = others[0]
        return item(cid, FAIL, "%s is locked by %s (task %s) until %s" % (rel, d["owner"], d.get("task"), d.get("expires")), holder=d["owner"])
    if held:
        return item(cid, PASS, "%s locked by %s until %s" % (rel, agent, held[0].get("expires")))
    return item(cid, FAIL, "no lock held by %s on %s; run: python tools/locks.py acquire %s --owner %s --task <id>" % (agent, rel, rel, agent))


def check_file(root, rel):
    cid = "file:" + rel
    fp = rel_fp(root, rel.rstrip("/"))
    if not os.path.exists(fp):
        return item(cid, FAIL, "%s does not exist" % rel)
    if os.path.isfile(fp) and os.path.getsize(fp) == 0:
        return item(cid, FAIL, "%s exists but is empty" % rel)
    return item(cid, PASS, "%s exists" % rel)


def gdd_sections_present(txt):
    present = []
    for label, pat in GDD_SECTIONS:
        if re.search(r"(?im)^##+[ \t]+([0-9]+[.)]?[ \t]*)?" + pat, txt):
            present.append(label)
    return present


def check_gdd(root, rel, profile):
    cid = "gdd:" + rel
    txt = read_text(root, rel)
    if txt is None:
        return item(cid, FAIL, "%s does not exist" % rel)
    present = gdd_sections_present(txt)
    absent = [s[0] for s in GDD_SECTIONS if s[0] not in present]
    need = GDD_REQUIRED[profile]
    missing = [s for s in need if s not in present]
    advisory = [s for s in absent if s not in need]
    ev = {"present": present, "absent": absent, "required_missing": missing, "advisory_absent": advisory, "profile": profile}
    if profile == "minimal":
        return item(cid, PASS, "%s exists (profile minimal: sections not enforced; %d/8 present)" % (rel, len(present)), **ev)
    if missing:
        return item(cid, FAIL, "%s lacks required section(s) for profile %s: %s" % (rel, profile, ", ".join(missing)), **ev)
    note = ("; Formulas absent: required only if the system defines numeric rules (the model decides)" if "Formulas" in absent and profile == "standard" else "")
    return item(cid, PASS, "%s has all %d required sections for profile %s%s" % (rel, len(need), profile, note), **ev)


def check_checkpoint(root, agent, cid_):
    cid = "checkpoint:" + cid_
    cp = S.load_cp(root, T.check_name(cid_, "checkpoint id"))
    if cp is None:
        return item(cid, FAIL, "no checkpoint %s (start with: python tools/step.py begin)" % cid_)
    if cp["status"] != "open":
        return item(cid, FAIL, "checkpoint %s is %s" % (cid_, cp["status"]), gap=cp.get("gap"))
    if agent and cp["agent"] != agent:
        return item(cid, FAIL, "checkpoint %s belongs to %s, not %s" % (cid_, cp["agent"], agent))
    st = S.cur_step(cp)
    return item(cid, PASS, "checkpoint %s open%s" % (cid_, (", step %d attempts %d/%d" % (st["n"], len(st["attempts"]), S.MAX_ATTEMPTS)) if st else ""))


def step_checks(root, agent, category=None, paths=(), require_files=(), gdds=(), profile="standard", checkpoint=None, with_stop=True):
    out = []
    if with_stop:
        out.append(check_stop(root))
    if category:
        out.append(check_toolchain(root, agent, category))
    for p in paths:
        out.append(check_lock(root, agent, p))
    for f in require_files:
        out.append(check_file(root, f))
    for g in gdds:
        out.append(check_gdd(root, g, profile))
    if checkpoint:
        out.append(check_checkpoint(root, agent, checkpoint))
    return out


# ---------------------------------------------------------------- phase evidence
def need_file(cid, rel, why=""):
    def run(root, ctx):
        r = check_file(root, rel)
        txt = read_text(root, rel)
        if r["status"] == PASS and len(content_lines(txt)) < 2:
            return item(cid, FAIL, "%s has no content (fewer than 2 non-blank lines)" % rel)
        return item(cid, r["status"], r["message"] + ((" - " + why) if why else ""))
    return (cid, run)


LOCAL_TEST_CMD = 'python -m unittest discover -s tools -p "test_*.py"'


def c_local_tests(root, ctx):
    """Local tests replace a CI workflow file (docs/standards/local-only-vcs.md): PASS when local test files exist."""
    hits = gl(root, "tools/test_*.py") + gl(root, "tests/**/*")
    if hits:
        return item("ci-tests-workflow", PASS, "local tests: %d test file(s); run `%s` before a local merge - no .github workflow "
                    "required, .github/workflows/ci.yml is an unused template (local-only-vcs)" % (len(hits), LOCAL_TEST_CMD), files=hits[:20])
    return item("ci-tests-workflow", FAIL, "no local tests (tools/test_*.py or tests/**) - a .github workflow is not accepted instead (local-only-vcs)")


def need_glob(cid, pattern, n=1, level="req"):
    def run(root, ctx):
        hits = gl(root, pattern)
        if len(hits) >= n:
            return item(cid, PASS, "%d file(s) match %s (need %d)" % (len(hits), pattern, n), files=hits[:20])
        return item(cid, FAIL if level == "req" else INFO, "%d file(s) match %s (need %d)%s" % (len(hits), pattern, n, "" if level == "req" else " - recommended, not blocking"))
    return (cid, run)


def need_pattern(cid, rel, regex, desc):
    def run(root, ctx):
        txt = read_text(root, rel)
        if txt is None:
            return item(cid, FAIL, "%s does not exist (%s)" % (rel, desc))
        if re.search(regex, txt):
            return item(cid, PASS, "%s: %s found" % (rel, desc))
        return item(cid, FAIL, "%s: %s not found" % (rel, desc))
    return (cid, run)


def system_gdds(root):
    return [p for p in gl(root, "design/gdd/*.md") if os.path.basename(p) not in NOT_A_SYSTEM_GDD
            and not fnmatch.fnmatch(os.path.basename(p), "gdd-cross-review-*.md")]


def c_engine(root, ctx):
    name, _ = project_value(root, "engine", "name")
    if not name:
        return item("engine-chosen", FAIL, "project.yaml engine.name is not set")
    if name.lower() != "unreal":
        return item("engine-chosen", FAIL, "engine.name is %r; this variant (CCGS for UE) expects Unreal" % name)
    return item("engine-chosen", PASS, "engine.name is Unreal")


def c_engine_version(root, ctx):
    ver, _ = project_value(root, "engine", "version")
    if not ver:
        return item("engine-version", FAIL, "project.yaml engine.version is not set")
    ref = read_text(root, "docs/engine-reference/unreal/VERSION.md")
    if ref is None:
        return item("engine-version", FAIL, "engine.version is %s but docs/engine-reference/unreal/VERSION.md does not exist" % ver)
    if ver in ref:
        return item("engine-version", PASS, "engine.version %s appears in docs/engine-reference/unreal/VERSION.md" % ver)
    return item("engine-version", FAIL, "engine.version %s does not appear in docs/engine-reference/unreal/VERSION.md (stale reference docs?)" % ver)


def c_systems_gdds(root, ctx):
    g = system_gdds(root)
    if not g:
        return item("system-gdds", FAIL, "no system GDD in design/gdd/")
    return item("system-gdds", PASS, "%d system GDD(s) in design/gdd/" % len(g), files=g[:50])


def c_gdd_sections(root, ctx):
    g = system_gdds(root)
    if not g:
        return item("gdd-sections", NOT_ASSESSED, "no system GDD to check")
    rs = [check_gdd(root, p, ctx["profile"]) for p in g]
    bad = [r for r in rs if r["status"] != PASS]
    ev = {"profile": ctx["profile"], "checked": len(rs), "failing": [{"id": r["id"][4:], "required_missing": r.get("required_missing", [])} for r in bad]}
    if bad:
        return item("gdd-sections", FAIL, "%d of %d GDD(s) lack required sections (profile %s): %s" % (len(bad), len(rs), ctx["profile"], "; ".join(
            "%s: %s" % (b["id"][4:], ", ".join(b.get("required_missing", [])) or b["message"]) for b in bad[:10])), **ev)
    return item("gdd-sections", PASS, "all %d GDD(s) have the required sections (profile %s)" % (len(rs), ctx["profile"]), **ev)


def c_mvp_defined(root, ctx):
    txt = read_text(root, "design/gdd/systems-index.md")
    if txt is None:
        return item("mvp-tier", FAIL, "design/gdd/systems-index.md does not exist")
    return item("mvp-tier", PASS if re.search(r"\bMVP\b", txt) else FAIL, "MVP tier %s in systems-index.md" % ("mentioned" if re.search(r"\bMVP\b", txt) else "not mentioned"))


def c_art_bible(root, ctx):
    txt = read_text(root, "design/art/art-bible.md")
    if txt is None:
        return item("art-bible", FAIL, "design/art/art-bible.md does not exist")
    n = len(re.findall(r"(?m)^##[ \t]+", txt))
    return item("art-bible", PASS if n >= 4 else FAIL, "art bible has %d section heading(s) (need at least 4)" % n)


def adr_files(root):
    return gl(root, "docs/architecture/adr-*.md")


def c_adr_sections(root, ctx):
    a = adr_files(root)
    if not a:
        return item("adr-sections", NOT_ASSESSED, "no ADR to check")
    need = ("Engine Compatibility", "ADR Dependencies", "GDD Requirements Addressed")
    bad = {}
    for p in a:
        txt = read_text(root, p) or ""
        miss = [s for s in need if not re.search(r"(?im)^##+[ \t]+%s" % re.escape(s), txt)]
        if miss:
            bad[p] = miss
    if bad:
        return item("adr-sections", FAIL, "%d of %d ADR(s) lack sections: %s" % (len(bad), len(a), "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in list(bad.items())[:8])), failing=bad)
    return item("adr-sections", PASS, "all %d ADR(s) have Engine Compatibility, ADR Dependencies and GDD Requirements Addressed" % len(a))


def adr_status(txt):
    m = re.search(r"(?im)^##[ \t]+Status[ \t]*\r?\n+[ \t]*[*_`]*([A-Za-z]+)", txt) or re.search(r"(?im)^[*_ ]*Status[*_ ]*:[ \t]*[*_`]*([A-Za-z]+)", txt)
    return m.group(1).capitalize() if m else None


def c_adr_accepted(root, ctx):
    a = adr_files(root)
    if not a:
        return item("adr-accepted", NOT_ASSESSED, "no ADR to check")
    st = {p: adr_status(read_text(root, p) or "") for p in a}
    notacc = sorted(p for p, s in st.items() if s != "Accepted")
    if not notacc:
        return item("adr-accepted", PASS, "all %d ADR(s) are Accepted" % len(a))
    return item("adr-accepted", INFO, "%d of %d ADR(s) are not Accepted (%s); whether they are Foundation/Core layer is for the model" % (
        len(notacc), len(a), ", ".join("%s=%s" % (os.path.basename(p), st[p] or "no status") for p in notacc[:10])), not_accepted=notacc)


def ue_code(root):
    out = []
    base = os.path.join(root, "Source")
    for d, ds, fs in os.walk(base):
        for f in fs:
            if f.lower().endswith(CODE_EXT):
                out.append(L.fix_path(os.path.relpath(os.path.join(d, f), root)))
    return sorted(out)


def ue_tests(root):
    return [p for p in gl(root, "Source/*/Private/Tests/**/*") if p.lower().endswith((".cpp", ".h"))]


def c_ue_tests(root, ctx):
    t = ue_tests(root)
    if t:
        return item("ue-test-root", PASS, "%d test source file(s) under Source/<Module>/Private/Tests/" % len(t), files=t[:20])
    return item("ue-test-root", FAIL, "no test source under Source/<Module>/Private/Tests/ (UE test root, directory-structure.md)")


def c_ue_code(root, ctx):
    c = [p for p in ue_code(root) if "/Private/Tests/" not in p]
    mods = sorted({p.split("/")[1] for p in c if p.count("/") >= 2})
    if c:
        return item("ue-code-root", PASS, "%d source file(s) in %d module(s) under Source/" % (len(c), len(mods)), modules=mods)
    return item("ue-code-root", FAIL, "no C++/C# source under Source/<Module>/ (UE code root)")


def c_uproject(root, ctx):
    u = [os.path.basename(p) for p in gl(root, "*.uproject")]
    lvl = FAIL if ctx["phase"] in ("production", "polish", "release") else INFO
    if u:
        return item("ue-uproject", PASS, "found %s" % ", ".join(u))
    return item("ue-uproject", lvl, "no *.uproject at the project root%s" % ("" if lvl == FAIL else " (not required yet)"))


ALL_VERDICTS = ("PASS WITH WARNINGS", "PASS", "FAIL", "NOT ASSESSED", "APPROVED WITH CONDITIONS", "APPROVED", "NOT APPROVED", "REJECTED")


def newest_verdict(root, pattern, accepted, cid, label):
    hits = gl(root, pattern)
    if not hits:
        return item(cid, FAIL, "no %s report (%s)" % (label, pattern))
    p = max(hits, key=lambda x: os.path.getmtime(rel_fp(root, x)))
    txt = read_text(root, p) or ""
    alt = "|".join(re.escape(v).replace("\\ ", "[ \\t]+") for v in sorted(ALL_VERDICTS, key=len, reverse=True))
    m = re.search(r"(?im)verdict[*_ ]*:?[*_ ]*\**[ \t]*(%s)\b" % alt, txt)
    if not m:
        return item(cid, NOT_ASSESSED, "%s: no readable verdict line (expected one of: %s)" % (p, ", ".join(accepted)), file=p)
    v = " ".join(m.group(1).upper().split())
    return item(cid, PASS if v in accepted else FAIL, "%s: verdict %s" % (p, v), file=p, verdict=v)


def c_smoke(root, ctx):
    return newest_verdict(root, "production/qa/smoke-*.md", ("PASS WITH WARNINGS", "PASS") if ctx["phase"] == "polish" else ("PASS",), "smoke-check", "smoke check")


def c_signoff(root, ctx):
    return newest_verdict(root, "production/qa/qa-signoff-*.md", ("APPROVED WITH CONDITIONS", "APPROVED"), "qa-signoff", "QA sign-off")


def c_open_bugs(sevs):
    def run(root, ctx):
        d = "production/qa/bugs"
        if not os.path.isdir(rel_fp(root, d)):
            return item("open-bugs", NOT_ASSESSED, "no %s/ directory: no bug tracker to read" % d)
        bad = []
        for p in gl(root, d + "/*.md"):
            t = read_text(root, p) or ""
            sev = re.search(r"(?im)^[*_ ]*severity[*_ ]*:[ \t]*[*_ ]*(S[0-9])", t)
            stat = re.search(r"(?im)^[*_ ]*status[*_ ]*:[ \t]*[*_ ]*([A-Za-z -]+)", t)
            if sev and sev.group(1).upper() in sevs and not (stat and re.match(r"(closed|fixed|resolved|verified|wontfix|duplicate)", stat.group(1).strip(), re.I)):
                bad.append("%s (%s)" % (p, sev.group(1).upper()))
        if bad:
            return item("open-bugs", FAIL, "%d open %s bug report(s): %s" % (len(bad), "/".join(sorted(sevs)), ", ".join(bad[:10])), bugs=bad)
        return item("open-bugs", PASS, "no open %s bug report found in %s/ (format-based; unparsable reports are not counted)" % ("/".join(sorted(sevs)), d))
    return ("open-bugs", run)


def c_security(root, ctx):
    hits = gl(root, "production/security/security-audit-*.md")
    full = [p for p in hits if re.search(r"(?im)^[*_ ]*scope[*_ ]*:[ \t]*[*_ ]*full", read_text(root, p) or "")]
    if full:
        return item("security-audit", INFO, "full-scope audit report(s) exist: %s; open CRITICAL/HIGH findings are for the model to read" % ", ".join(full[-3:]))
    return item("security-audit", NOT_ASSESSED, "no full-scope security audit report (%d other report(s)); cannot be passed by a script" % len(hits))


def c_loc(root, ctx):
    hits = gl(root, "production/localization/loc-qa-*.md")
    if hits:
        return item("localization-qa", INFO, "%d loc-qa report(s); verdicts per locale are for the model" % len(hits))
    return item("localization-qa", NOT_ASSESSED, "no loc-qa report; if only the source locale ships this is N/A (the model decides)")


def c_toolchain_registry(root, ctx):
    try:
        data = TC.load(root)
    except ValueError as e:
        raise S.Bad("production/toolchain.json is invalid: %s" % e)
    if data is None:
        return item("toolchain-registry", NOT_ASSESSED, "production/toolchain.json does not exist")
    err, warn = TC.validate_data(data, root)
    if err:
        return item("toolchain-registry", FAIL, "toolchain registry has %d error(s): %s" % (len(err), "; ".join(err[:3])))
    ready = [e["id"] for e in data["entries"] if e.get("status") == "ready"]
    return item("toolchain-registry", INFO, "registry valid; %d of %d entries ready" % (len(ready), len(data["entries"])), ready=ready)


def c_gaps(root, ctx):
    open_ = [(f[:-3], fm.get("title", "")) for f, fm, _ in T.list_docs(T.P(root, "production", "gaps"), "GAP-") if fm.get("status") in ("open", "assigned")]
    return item("open-gaps", INFO, "%d open gap(s)%s" % (len(open_), (": " + "; ".join("%s %s" % x for x in open_[:8])) if open_ else ""), gaps=[x[0] for x in open_])


def c_stop(root, ctx):
    return check_stop(root)


def c_unassessable(cid, text):
    return (cid, lambda root, ctx: item(cid, NOT_ASSESSED, text))


def c_wgl_report(root, ctx):
    """Advisory: the newest local bridge reports (tools/wgl.py, production/qa/wgl/). Only a top-severity pulapki report blocks polish."""
    files = gl(root, "production/qa/wgl/wgl-*.json")
    if not files:
        return item("wgl-report", INFO, "no local bridge reports in production/qa/wgl/ (advisory; python tools/wgl.py)")
    newest = {}
    for rel in files:
        cmd = re.sub(r"-\d{8}-\d{6}(-\d+)?\.json$", "", rel.rsplit("/", 1)[-1])[4:]
        key = (os.path.getmtime(rel_fp(root, rel)), rel)
        if cmd not in newest or key > newest[cmd][0]:
            newest[cmd] = (key, rel)
    newest = {k: v[1] for k, v in newest.items()}
    import json as _json
    info, block = [], None
    for cmd in sorted(newest):
        try:
            d = _json.loads(read_text(root, newest[cmd]) or "{}")
        except ValueError:
            d = {}
        info.append("%s: %s (%s)" % (cmd, newest[cmd], d.get("gate_policy") or "?"))
        if cmd == "pulapki" and d.get("blocks_polish"):
            block = newest[cmd]
    if block and ctx["phase"] == "polish":
        return item("wgl-report", FAIL, "top-severity local bridge pulapki block polish: %s" % block, detail="\n".join(info))
    return item("wgl-report", INFO, "%d local bridge report kind(s); advisory (5.7.x playtests feed the gates via smoke/playtest records)" % len(newest), detail="\n".join(info))


PHASE_CHECKS = {
    "systems-design": [
        need_file("concept-doc", "design/gdd/game-concept.md", "has content"),
        need_pattern("pillars", "design/gdd/game-concept.md", r"(?im)^#+[ \t]+.*pillars?|pillars?[ \t]*:", "game pillars (heading or 'Pillars:' in the concept; or design/gdd/game-pillars.md)"),
        need_pattern("visual-anchor", "design/gdd/game-concept.md", r"(?im)^#+[ \t]+.*Visual Identity Anchor", "Visual Identity Anchor section"),
        need_glob("prototype-report", "prototypes/*/REPORT.md", 1, "rec"),
        c_unassessable("concept-reviewed", "design-review verdict of the concept is not machine-readable here"),
    ],
    "technical-setup": [
        need_file("systems-index", "design/gdd/systems-index.md"),
        ("mvp-tier", c_mvp_defined), ("system-gdds", c_systems_gdds), ("gdd-sections", c_gdd_sections),
        need_glob("cross-gdd-review", "design/gdd/gdd-cross-review-*.md"),
        c_unassessable("cross-review-verdict", "the verdict of /review-all-gdds must be read by the model"),
    ],
    "pre-production": [
        ("engine-chosen", c_engine), ("engine-version", c_engine_version),
        need_file("engine-reference", "docs/engine-reference/unreal/VERSION.md"),
        ("art-bible", c_art_bible),
        need_glob("adr-count", "docs/architecture/adr-*.md", 3),
        ("adr-sections", c_adr_sections),
        need_file("architecture-doc", "docs/architecture/architecture.md"),
        need_file("traceability-index", "docs/architecture/requirements-traceability.md"),
        need_glob("architecture-review", "docs/architecture/architecture-review-*.md"),
        need_file("accessibility-doc", "design/accessibility-requirements.md"),
        need_file("interaction-patterns", "design/ux/interaction-patterns.md"),
        ("ci-tests-workflow", c_local_tests),
        ("ue-test-root", c_ue_tests), ("ue-uproject", c_uproject),
    ],
    "production": [
        need_glob("sprint-plan", "production/sprints/sprint-*.md"),
        need_pattern("art-bible-signoff", "design/art/art-bible.md", r"AD-ART-BIBLE", "AD-ART-BIBLE sign-off (or SKIPPED) line"),
        need_file("architecture-doc", "docs/architecture/architecture.md"),
        need_glob("adr-count", "docs/architecture/adr-*.md", 3),
        ("adr-accepted", c_adr_accepted),
        need_file("control-manifest", "docs/architecture/control-manifest.md"),
        need_glob("epics", "production/epics/*/EPIC.md"),
        need_glob("stories", "production/epics/*/story-*.md"),
        need_glob("ux-specs", "design/ux/*.md"),
        need_glob("hud-design", "design/ux/hud.md", 1, "rec"),
        need_glob("vertical-slice-report", "prototypes/*-vertical-slice/REPORT.md", 1, "rec"),
        need_glob("slice-playtest", "production/qa/playtests/*.md", 1, "rec"),
        ("ue-uproject", c_uproject), ("wgl-report", c_wgl_report),
    ],
    "polish": [
        ("ue-code-root", c_ue_code), ("ue-test-root", c_ue_tests), ("ue-uproject", c_uproject),
        ("smoke-check", c_smoke),
        need_glob("qa-plan", "production/qa/qa-plan-*.md"),
        ("qa-signoff", c_signoff),
        need_glob("playtests", "production/qa/playtests/*.md", 3),
        c_open_bugs({"S1"}),
        c_unassessable("tests-passing", "test results are produced by running the suite (/smoke-check), not by this script"),
        ("wgl-report", c_wgl_report),
    ],
    "release": [
        need_glob("qa-plan", "production/qa/qa-plan-*.md"),
        ("qa-signoff", c_signoff), ("smoke-check", c_smoke),
        need_glob("balance-check", "design/balance/balance-check-*.md"),
        need_glob("release-checklist", "production/releases/release-checklist-*.md"),
        need_file("changelog", "CHANGELOG.md"),
        ("ue-uproject", c_uproject), ("ue-code-root", c_ue_code),
        c_open_bugs({"S1", "S2", "S3"}),
        ("security-audit", c_security), ("localization-qa", c_loc),
        c_unassessable("build-packages", "build and packaging are verified by running the UE build, not by this script"),
        ("wgl-report", c_wgl_report),
    ],
}
COMMON_CHECKS = [("toolchain-registry", c_toolchain_registry), ("open-gaps", c_gaps), ("stop", c_stop)]


# ---------------------------------------------------------------- result mapping
def tally(checks):
    c = {}
    for x in checks:
        c[x["status"]] = c.get(x["status"], 0) + 1
    return {k: c.get(k, 0) for k in (PASS, FAIL, NOT_READY, NOT_ASSESSED, INFO)}


def verdict(checks):
    t = tally(checks)
    if t[FAIL]:
        return S.EXIT_REFUSED, False
    if t[NOT_READY] or t[NOT_ASSESSED]:
        return S.EXIT_NOT_READY, False
    return S.EXIT_OK, True


def render(checks):
    lines = []
    for x in checks:
        lines.append("  [%-12s] %s: %s" % (x["status"], x["id"], x["message"]))
        if x.get("detail"):
            lines += ["      " + ln for ln in x["detail"].splitlines()]
    return lines


def question_section(cid):
    """Section of production/questions/ for a check id (tools/ask.py SECTIONS)."""
    kind, _, rel = cid.partition(":")
    if kind in ("lock", "gdd", "file") and rel:
        try:
            import ask
            return ask.section_for_path(rel) or "production"
        except ImportError:
            return "production"
    return {"toolchain": "team", "tests": "qa", "stage": "production", "stop": "production"}.get(kind, "production")


def suggested_questions(checks):
    """Exit 3 = data missing: one concrete question per NOT_READY / NOT_ASSESSED check, ready for `tools/ask.py ask`
    (check production/questions first: the same question may already have an answer)."""
    out = []
    for x in checks:
        if x["status"] in (NOT_READY, NOT_ASSESSED):
            out.append({"section": question_section(x["id"]), "check": x["id"],
                        "question": "%s could not be decided (%s). What is missing, and how should it be provided?" % (x["id"], x["message"]),
                        "why": "gate_precheck reports %s for %s; the gate cannot pass without it" % (x["status"], x["id"])})
    return out


def to_res(head, checks, extra):
    code, ok = verdict(checks)
    t = tally(checks)
    msg = "%s: %d PASS, %d FAIL, %d NOT_READY, %d NOT_ASSESSED, %d INFO" % (head, t[PASS], t[FAIL], t[NOT_READY], t[NOT_ASSESSED], t[INFO])
    data = {"counts": t, "checks": checks}
    data.update(extra)
    if ok:
        return S.Res(True, S.EXIT_OK, msg, data, render(checks))
    data["reason"] = "fail" if code == S.EXIT_REFUSED else "not_ready_or_not_assessed"
    lines = render(checks)
    if code == S.EXIT_NOT_READY:  # v1.3.0 draft: questions instead of guessing (same shape as the Godot edition)
        data["questions"] = suggested_questions(checks)
        for q in data["questions"]:
            lines.append("QUESTION for producer [%s]: %s" % (q["section"], q["question"]))
        lines.append("  check the register first: python tools/ask.py find \"<words>\"; record: python tools/ask.py ask --section <s> --question \"...\" --by <you> --why \"...\"")
    return S.Res(False, code, msg, data, lines)


# ---------------------------------------------------------------- commands
def cmd_phase(a, root):
    if a.phase not in PHASES:
        raise S.Bad("unknown phase %r (allowed: %s)" % (a.phase, ", ".join(PHASES)))
    profile, src = resolve_profile(root, a.profile)
    ctx = {"profile": profile, "phase": a.phase}
    checks = [fn(root, ctx) for cid, fn in PHASE_CHECKS[a.phase] + COMMON_CHECKS]
    return to_res("gate precheck %s" % a.phase, checks, {"phase": a.phase, "baseline": "full", "profile": profile, "profile_source": src,
                                                           "note": "evidence against the full baseline; the model applies the workflow-tier reductions and judges content"})


def cmd_step(a, root):
    agent = S.resolve_agent(a)
    category = a.category
    if category and category not in TC.CATEGORIES:
        raise S.Bad("unknown category %r (allowed: %s)" % (category, ", ".join(TC.CATEGORIES)))
    paths = S.parse_paths(root, a.paths)
    files = S.parse_paths(root, a.require_file)
    gdds = S.parse_paths(root, a.gdd)
    profile, src = resolve_profile(root, a.profile)
    checks = step_checks(root, agent, category, paths, files, gdds, profile, a.checkpoint)
    return to_res("step precheck for %s" % agent, checks, {"agent": agent, "profile": profile, "profile_source": src})


def cmd_gdd(a, root):
    gdds = S.parse_paths(root, a.files)
    if not gdds:
        raise S.Bad("give at least one GDD file")
    profile, src = resolve_profile(root, a.profile)
    checks = [check_gdd(root, g, profile) for g in gdds]
    return to_res("gdd sections", checks, {"profile": profile, "profile_source": src})


def cmd_list(a, root):
    data = {p: [cid for cid, fn in PHASE_CHECKS[p] + COMMON_CHECKS] for p in PHASES}
    return S.good("%d phases" % len(PHASES), {"phases": data}, ["  %-15s %s" % (p, ", ".join(v)) for p, v in data.items()])


def register(add):
    add("phase", cmd_phase, ("phase", {}), ("--profile", {}))
    add("step", cmd_step, ("--agent", {}), ("--category", {}), ("--paths", {}), ("--require-file", {}), ("--gdd", {}), ("--checkpoint", {}), ("--profile", {}))
    add("gdd", cmd_gdd, ("files", {}), ("--profile", {}))
    add("list", cmd_list)


def main(argv=None):
    return S.cli_main("gate_precheck.py", __doc__, register, argv)


if __name__ == "__main__":
    sys.exit(main())

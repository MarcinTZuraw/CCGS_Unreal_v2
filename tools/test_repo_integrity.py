#!/usr/bin/env python3
"""Regression tests for repository integrity (frontmatter, catalog, JSON/YAML-ish files, encodings, hooks, secrets, links).
Read-only: never writes to the repo. Usage: python tools/test_repo_integrity.py"""
import glob
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FW = os.path.join(ROOT, "CCGS Skill Testing Framework")
# _DO_USUNIECIA = parked files; third_party/ and Plugins/ = vendored upstream code under its own licence (optional, untracked)
SKIP = re.compile(r"[\\/](\.git|_wylaczone[^\\/]*|_DO_USUNIECIA|third_party|Plugins|__pycache__|node_modules)([\\/]|$)")
BASH = shutil.which("bash")
if os.name == "nt" and os.path.isfile(r"C:\Program Files\Git\bin\bash.exe"):
    BASH = r"C:\Program Files\Git\bin\bash.exe"

SKILL_KEYS = {"name", "description", "when_to_use", "argument-hint", "arguments", "disable-model-invocation", "user-invocable",
              "allowed-tools", "disallowed-tools", "model", "effort", "context", "agent", "background", "hooks", "paths",
              "shell", "metadata", "license", "compatibility"}  # Claude Code skills docs, checked 2026-10-18
# Keys Claude Code ignores; used only by this repo's tooling for imported knowledge skills (same list as tests/lint/test_repo_lint.py).
SKILL_KEYS |= {"owners", "source", "copyright", "upstream-name", "engine-pin", "aliases"}
AGENT_KEYS = {"name", "description", "tools", "disallowedTools", "model", "permissionMode", "maxTurns", "autoCompactWindow", "skills",
              "mcpServers", "hooks", "memory", "background", "omitClaudeMd", "effort", "isolation", "color", "initialPrompt", "experimental"}


def files(*exts):
    for d, ds, fs in os.walk(ROOT):
        if SKIP.search(d + os.sep):
            continue
        for f in fs:
            if not exts or os.path.splitext(f)[1].lower() in exts:
                yield os.path.join(d, f)


def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def frontmatter(t):
    m = re.match(r"---\r?\n(.*?)\r?\n---", t, re.S)
    return m.group(1) if m else None


def top_keys(fm):
    return re.findall(r"(?m)^([A-Za-z][\w-]*):", fm)


class Frontmatter(unittest.TestCase):
    def test_skills(self):
        problems = []
        dirs = sorted(os.listdir(os.path.join(ROOT, ".claude", "skills")))
        self.assertGreaterEqual(len(dirs), 100)
        for n in dirs:
            p = os.path.join(ROOT, ".claude", "skills", n, "SKILL.md")
            if not os.path.isfile(p):
                problems.append("%s: no SKILL.md" % n)
                continue
            fm = frontmatter(rd(p))
            if fm is None:
                problems.append("%s: no frontmatter on line 1" % n)
                continue
            keys = top_keys(fm)
            if re.search(r"(?m)^name:\s*\"?%s\"?\s*$" % re.escape(n), fm) is None:
                problems.append("%s: name != directory" % n)
            if "description" not in keys:
                problems.append("%s: no description" % n)
            for k in keys:
                if k not in SKILL_KEYS:
                    problems.append("%s: unknown key %s" % (n, k))
                if keys.count(k) > 1:
                    problems.append("%s: duplicate key %s" % (n, k))
            d = re.search(r"(?m)^description:\s*(.*)$", fm)
            # Skills imported verbatim from upstream (frontmatter `upstream-name`, licence header kept) keep their
            # upstream description; they are held to the hard 1536-character cap instead of this repo's 250 budget.
            limit = 1536 if "upstream-name" in keys else 250
            if d and len(d.group(1).strip('"')) > limit:
                problems.append("%s: description > %d chars (framework budget)" % (n, limit))
            m = re.search(r"(?m)^model:\s*(\S+)", fm)
            if m and m.group(1) not in ("sonnet", "opus", "haiku", "inherit", "fable") and not m.group(1).startswith("claude-"):
                problems.append("%s: model %s" % (n, m.group(1)))
        self.assertEqual(problems, [])

    def test_agents(self):
        problems = []
        for p in sorted(glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md"))):
            n = os.path.basename(p)[:-3]
            fm = frontmatter(rd(p))
            if fm is None:
                problems.append("%s: no frontmatter" % n)
                continue
            keys = top_keys(fm)
            for k in ("name", "description"):
                if k not in keys:
                    problems.append("%s: no %s" % (n, k))
            nm = re.search(r"(?m)^name:\s*(.+)$", fm)
            if nm and (nm.group(1).strip() != n or ":" in nm.group(1) or len(nm.group(1)) > 256):
                problems.append("%s: bad name %r" % (n, nm.group(1)))
            for k in keys:
                if k not in AGENT_KEYS:
                    problems.append("%s: unknown key %s" % (n, k))
        self.assertEqual(problems, [])

    def test_skill_allowed_tools_scripts_exist_and_permitted(self):
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f:
            allow = json.load(f)["permissions"]["allow"]
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")):
            for script in set(re.findall(r"Bash\((?:python3?|py) tools/([\w.-]+\.py) \*\)", rd(p))):
                self.assertTrue(os.path.isfile(os.path.join(HERE, script)), "%s references missing tools/%s" % (p, script))
        for script in ("team.py", "locks.py", "toolchain.py", "step.py", "gate_precheck.py", "ask.py"):
            for launcher in ("python", "py"):
                self.assertIn("Bash(%s tools/%s *)" % (launcher, script), allow, "settings.json permissions.allow lacks %s %s" % (launcher, script))


class Catalog(unittest.TestCase):
    def test_catalog_matches_disk(self):
        cat = rd(os.path.join(FW, "catalog.yaml"))
        sk_part, ag_part = re.split(r"\r?\nagents:", cat)
        sk = re.findall(r"(?m)^  - name: (\S+)\r?\n    spec: (.*?)\r?$", sk_part)
        ag = re.findall(r"(?m)^  - name: (\S+)\r?\n    spec: (.*?)\r?$", ag_part)
        disk_s = sorted(os.listdir(os.path.join(ROOT, ".claude", "skills")))
        disk_a = sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md")))
        self.assertEqual(sorted(n for n, _ in sk), disk_s)
        self.assertEqual(sorted(n for n, _ in ag), disk_a)
        self.assertEqual(len(set(n for n, _ in sk)), len(sk), "duplicate skill entries")
        for _, spec in sk + ag:
            spec = spec.strip().strip('"')
            if spec:
                self.assertTrue(os.path.isfile(os.path.join(ROOT, *spec.split("/"))), spec)
        self.assertEqual([n for n, s in sk if not s.strip().strip('"')], [])

    def test_counters_in_framework_docs(self):
        n = len(os.listdir(os.path.join(ROOT, ".claude", "skills")))
        a = len(glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md")))
        for f in ("README.md", "CLAUDE.md"):
            t = rd(os.path.join(FW, f))
            self.assertIn("%d skills" % n, t, f)
            self.assertNotRegex(t, r"\b98 skills\b", f)
        self.assertIn("%d agents" % a, rd(os.path.join(FW, "CLAUDE.md")))

    def test_every_skill_has_a_spec_file_on_disk(self):
        # Knowledge skills share one spec file (skills/reference/ue-knowledge-skills.md),
        # so the check is two-way by path, not by count: every catalogued skill
        # except 'settings' names an existing spec, and every spec file on disk
        # is named by at least one catalog entry.
        cat = rd(os.path.join(FW, "catalog.yaml"))
        named = set(s.strip().strip('"') for s in re.findall(r"(?m)^    spec: (.*?)\r?$", cat))
        named.discard("")
        specs = glob.glob(os.path.join(FW, "skills", "**", "*.md"), recursive=True)
        rel = set(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in specs)
        self.assertEqual(sorted(rel - named), [], "spec files no catalog entry names")
        skill_specs = set(s for s in named if s.startswith("CCGS Skill Testing Framework/skills/"))
        self.assertEqual(sorted(skill_specs - rel), [], "catalog names a missing spec")


class FilesAndEncoding(unittest.TestCase):
    def test_json_valid(self):
        for p in files(".json"):
            with open(p, encoding="utf-8-sig") as f:
                try:
                    json.load(f)
                except ValueError as e:
                    self.fail("%s: %s" % (p, e))

    def test_python_compiles(self):
        tmp = tempfile.mkdtemp()
        try:
            for p in files(".py"):
                # Synthetic evidence placeholders under tools/fixtures (e.g. creation.py) are not source.
                rel = os.path.relpath(p, ROOT).replace("\\", "/")
                if "/fixtures/" in ("/" + rel):
                    continue
                py_compile.compile(p, cfile=os.path.join(tmp, "x.pyc"), doraise=True)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_text_files_utf8_no_bom_no_mojibake(self):
        moj = re.compile("\u00e2\u20ac|\u00c3[\u0080-\u00bf]|\u00c5[\u0080-\u00bf]|\u00e2\u0080|\ufffd")
        bad = []
        for p in files(".md", ".json", ".yaml", ".yml", ".py", ".sh", ".txt"):
            b = open(p, "rb").read()
            if b.startswith(b"\xef\xbb\xbf"):
                bad.append("BOM " + p)
            try:
                s = b.decode("utf-8")
            except UnicodeDecodeError:
                bad.append("not utf-8 " + p)
                continue
            if moj.search(s):
                bad.append("mojibake " + p)
        self.assertEqual(bad, [])

    def test_lf_endings_where_required(self):  # .gitattributes: *.sh and .claude/**/*.md are eol=lf
        bad = []
        for p in files(".sh", ".md"):
            if p.endswith(".sh") or (os.sep + ".claude" + os.sep) in p:
                if b"\r\n" in open(p, "rb").read():
                    bad.append(p)
        self.assertEqual(bad, [])

    @unittest.skipUnless(BASH, "bash not available")
    def test_bash_syntax(self):
        for p in files(".sh"):
            r = subprocess.run([BASH, "-n", p], capture_output=True)
            self.assertEqual(r.returncode, 0, "%s: %s" % (p, r.stderr.decode("utf-8", "replace")))


class Hygiene(unittest.TestCase):
    PERSONAL = re.compile(r"(?-i:\bE:[\\/])|\bWGL\b|\bPROTEUSZ\b|\\Desktop\\|\b[A-Za-z]:\\Users\\(?![<%{$]|Public\\|Default\\)[\w.-]+\\|(?<![\w.])/Users/(?![<%{$]|Shared/)[\w.-]+/", re.I)  # any real user profile path

    # The local bridge integration (spec 24, approved by the owner) may name local bridge; wgl.py and its test may also name the refused project.
    WGL_FILES = {"tools/wgl.py", "tools/test_wgl.py", "tools/fx_import.py", "tools/test_fx_import.py", "tools/gate_precheck.py", "tools/team-init.py", "tools/test_gate_precheck.py",
                 ".claude/settings.json", "production/toolchain.json", "docs/TEAM-SYSTEM-SPEC.md", "CHANGELOG.md", ".github/workflows/ci.yml"} | \
        {".claude/agents/%s.md" % a for a in ("qa-lead", "qa-tester", "performance-analyst", "lead-programmer", "gameplay-programmer",
                                              "technical-artist", "narrative-director", "devops-engineer", "release-manager")} | \
        {".claude/skills/%s/SKILL.md" % s for s in ("smoke-check", "playtest-report", "regression-suite", "soak-test", "test-flakiness",
                                                    "bug-triage", "asset-audit", "content-audit", "code-review", "gate-check", "release-checklist")}
    WGL_NAME_FILES = {"tools/wgl.py", "tools/test_wgl.py"}

    def personal_hit(self, rel, line):
        if rel in self.WGL_FILES:
            line = re.sub(r"(?i)\bWGL\b", "", line)
            if rel in self.WGL_NAME_FILES:
                line = re.sub(r"(?i)\bPROTEUSZ\b", "", line)
        return self.PERSONAL.search(line)

    def test_no_personal_paths_projects_or_drives(self):
        me = os.path.abspath(__file__)
        # the generic personal-path lint holds sample drive strings for its own self-test
        lint = os.path.abspath(os.path.join(ROOT, "tests", "lint", "test_no_personal_refs.py"))
        bad = []
        for p in files(".md", ".json", ".yaml", ".yml", ".py", ".sh", ".txt", ".cfg"):
            if os.path.abspath(p) in (me, lint):
                continue
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            for i, line in enumerate(rd(p).splitlines(), 1):
                if "Never use drive" in line or self.personal_hit(rel, line):
                    bad.append("%s:%d" % (os.path.relpath(p, ROOT), i))
        self.assertEqual(bad, [])

    def test_no_secrets(self):
        pat = re.compile(r"sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
        bad = [p for p in files() if os.path.getsize(p) < 2_000_000 and pat.search(open(p, "rb").read().decode("utf-8", "ignore"))]
        self.assertEqual(bad, [])

    def test_toolchain_registry_has_no_secret_like_keys_and_validates(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "toolchain.py"), "--root", ROOT, "validate"], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace"))

    def test_hierarchy_valid(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "team.py"), "--root", ROOT, "validate"], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace"))

    def test_internal_markdown_links_resolve(self):
        bad = []
        for p in files(".md"):
            rel = os.path.relpath(p, ROOT)
            if not (rel.startswith("docs") or rel in ("README_WARIANT.md", "CLAUDE.md", "README.md", "CHANGELOG.md")):
                continue
            for m in re.finditer(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", rd(p)):
                u = m.group(1)
                if re.match(r"[a-z]+:", u):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), u))):
                    bad.append((rel, u))
        self.assertEqual(bad, [])

    def test_documented_repo_paths_exist(self):
        docs = ["docs/TEAM-SYSTEM.md", "docs/TEAM-SYSTEM-SPEC.md", ".claude/rules/toolchain-protocol.md", ".claude/rules/pro-standards.md"] + \
               glob.glob(os.path.join(ROOT, "docs", "standards", "*.md"))
        runtime = ("production/journal/", "production/locks/", "production/qa/", "production/STOP", "production/checkpoints/", "production/toolchain.json.lck", ".claude/agent-memory/", "docs/engine-reference/godot",
                   "production/memory/", "production/impacts/")  # day-start memory and the impact board are written at run time
        miss = []
        for d in docs:
            p = d if os.path.isabs(d) else os.path.join(ROOT, d)
            for m in re.finditer(r"`((?:docs|tools|production|\.claude|\.github)/[A-Za-z0-9_./-]+)`", rd(p)):
                x = m.group(1).rstrip(".,")
                if any(x.startswith(r) for r in runtime) or "YYYY" in x or "RRRR" in x or "NNNN" in x:
                    continue
                if not os.path.exists(os.path.join(ROOT, *x.split("/"))):
                    miss.append((os.path.relpath(p, ROOT), x))
        self.assertEqual(miss, [])

    def test_team_start_hook_is_fast_and_fail_open(self):
        if not BASH:
            self.skipTest("bash not available")
        env = dict(os.environ, CLAUDE_PROJECT_DIR=tempfile.mkdtemp(prefix="empty-"))
        try:
            r = subprocess.run([BASH, os.path.join(ROOT, ".claude", "hooks", "team-start.sh")], capture_output=True, env=env, timeout=20)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(r.stdout, b"")  # no tools/team.py in that root -> silent
        finally:
            shutil.rmtree(env["CLAUDE_PROJECT_DIR"], ignore_errors=True)


# ---------------------------------------------------------------------------
# Regression tests added in the PRO hardening pass (permissions syntax, CI pinning, PowerShell 5.1, bash quoting, doc links).
# Sources: Claude Code permissions docs (code.claude.com/docs/en/permissions), GitHub Actions security hardening, PowerShell 5.1 encoding.
# ---------------------------------------------------------------------------
RULE_RE = re.compile(r"\b(Bash|PowerShell)\(([^)]*)\)")
HISTORY_DOCS = ("UPGRADING.md", "CHANGELOG.md", os.path.join("docs", "PRO-AUDIT-UNREAL.md"))


def loose_allow_rules(text):
    """Allow rules whose trailing * has no space before it: Bash(git status*) also matches `git statusx` (docs: 'The space before a trailing * is part of the rule')."""
    return [m.group(0) for m in RULE_RE.finditer(text) if m.group(2).endswith("*") and len(m.group(2)) > 1 and not m.group(2).endswith(" *") and m.group(2) != "*"]


class V130Tools(unittest.TestCase):
    """step.py / gate_precheck.py (spec 21, v1.3.0 draft): shipped, permitted, documented, read-only on the live project."""

    def test_tools_and_tests_exist_and_ship_in_the_kit(self):
        init = rd(os.path.join(HERE, "team-init.py"))
        for f in ("step.py", "gate_precheck.py", "test_step.py", "test_gate_precheck.py"):
            self.assertTrue(os.path.isfile(os.path.join(HERE, f)), f)
            self.assertIn('"tools/%s"' % f, init, "team-init KIT_FILES lacks tools/" + f)
        for launcher in ("python", "py"):
            for tool in ("step.py", "gate_precheck.py", "ask.py"):
                self.assertIn('"Bash(%s tools/%s *)"' % (launcher, tool), init, "team-init ALLOW lacks %s %s" % (launcher, tool))

    def test_gitignore_covers_checkpoint_runtime_state(self):
        gi = rd(os.path.join(ROOT, ".gitignore")).splitlines()
        for line in ("production/checkpoints/*.tmp", "production/checkpoints/*.lck", "production/STOP"):
            self.assertIn(line, gi)

    def test_spec_changelog_and_user_docs_describe_the_new_tools(self):
        spec = rd(os.path.join(ROOT, "docs", "TEAM-SYSTEM-SPEC.md"))
        self.assertRegex(spec, r"(?m)^## 21\. .*v1\.3\.0")
        self.assertRegex(spec, r"(?m)^## 22\. Changes v1\.2\.1 -> v1\.3\.0")
        for needle in ("tools/step.py", "tools/gate_precheck.py", "production/STOP", "NOT_ASSESSED", '{"ok"'):
            self.assertIn(needle, spec)
        self.assertIn("step.py", rd(os.path.join(ROOT, "CHANGELOG.md")))
        self.assertIn("gate_precheck.py", rd(os.path.join(ROOT, "CHANGELOG.md")))
        for doc in ("docs/TEAM-SYSTEM.md", ".claude/rules/team-protocol.md", "CLAUDE.md", "README.md"):
            self.assertIn("step.py", rd(os.path.join(ROOT, *doc.split("/"))), doc)

    def test_live_project_validates_without_writing(self):
        before = sorted(os.listdir(os.path.join(ROOT, "production")))
        for args in (("step.py", "validate"), ("gate_precheck.py", "list")):
            r = subprocess.run([sys.executable, os.path.join(HERE, args[0]), "--root", ROOT, args[1], "--json"], capture_output=True)
            out = json.loads(r.stdout.decode("utf-8"))
            self.assertEqual(r.returncode, 0, out)
            self.assertEqual(sorted(out), ["code", "data", "message", "ok"])
        self.assertEqual(sorted(os.listdir(os.path.join(ROOT, "production"))), before)


class PermissionRuleSyntax(unittest.TestCase):
    def test_detector_flags_the_loose_form_and_accepts_the_spaced_form(self):
        self.assertEqual(loose_allow_rules("Bash(git status*) Bash(git status *) Bash(*) Bash(ls *)"), ["Bash(git status*)"])

    def test_settings_allow_rules_use_word_boundary_form(self):
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f:
            allow = json.load(f)["permissions"]["allow"]
        self.assertEqual([r for r in allow if loose_allow_rules(r)], [])

    def test_skill_allowed_tools_use_word_boundary_form(self):
        bad = []
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")):
            fm = frontmatter(rd(p)) or ""
            m = re.search(r"(?m)^allowed-tools:\s*(.*)$", fm)
            if m and loose_allow_rules(m.group(1)):
                bad.append((os.path.relpath(p, ROOT), loose_allow_rules(m.group(1))))
        self.assertEqual(bad, [])

    def test_docs_do_not_recommend_loose_allow_rules(self):
        bad = []
        for p in files(".md", ".json", ".yaml", ".yml"):
            rel = os.path.relpath(p, ROOT)
            if rel in HISTORY_DOCS or os.path.basename(p) == "settings.json":
                continue
            if loose_allow_rules(rd(p)):
                bad.append(rel)
        self.assertEqual(bad, [])


class CiWorkflowHardening(unittest.TestCase):
    CI = os.path.join(ROOT, ".github", "workflows", "ci.yml")

    def test_every_action_pinned_to_full_sha_with_version_comment(self):
        t = rd(self.CI)
        uses = re.findall(r"(?m)^\s*-?\s*uses:\s*(\S+)(.*)$", t)
        self.assertGreaterEqual(len(uses), 3)
        for ref, rest in uses:
            if ref.startswith("./"):
                continue
            self.assertRegex(ref, r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$", "not pinned to a full commit SHA: " + ref)
            self.assertRegex(rest, r"#\s*v\d+(\.\d+)*", "missing version comment: " + ref)

    def test_checkout_does_not_persist_credentials(self):
        t = rd(self.CI)
        steps = re.split(r"(?m)^\s*- (?=uses:|name:)", t)
        n = 0
        for st in steps:
            if "actions/checkout@" in st:
                n += 1
                self.assertRegex(st, r"persist-credentials:\s*false")
        self.assertGreaterEqual(n, 2)

    def test_minimal_permissions_and_no_expression_injection_in_run(self):
        t = rd(self.CI)
        top = re.search(r"(?m)^permissions:\s*\n((?:[ \t]+.*\n)+)", t)
        self.assertIsNotNone(top, "no top-level permissions block")
        self.assertEqual(re.findall(r"(\w[\w-]*):\s*(\w+)", top.group(1)), [("contents", "read")])
        for block in re.findall(r"(?ms)^\s*run:\s*\|?\s*\n?(.*?)(?=^\s*- |\Z)", t):
            self.assertNotRegex(block, r"\$\{\{\s*(vars|github\.event|inputs|secrets)\.", "expression interpolated into a script; pass it through env:")


PS_EXT = (".ps1", ".psm1", ".psd1")


def ps_encoding_problem(b):
    """Windows PowerShell 5.1 reads a BOM-less file as the ANSI code page: only ASCII or UTF-8 with BOM is safe."""
    if b.startswith(b"\xef\xbb\xbf"):
        return None
    return "non-ASCII without UTF-8 BOM" if any(c > 127 for c in b) else None


class PowerShellScripts(unittest.TestCase):
    def test_checker_semantics(self):
        self.assertIsNone(ps_encoding_problem(b"Write-Host 'ok'"))
        self.assertIsNone(ps_encoding_problem(b"\xef\xbb\xbfWrite-Host '\xc5\xbc'"))
        self.assertIsNotNone(ps_encoding_problem("Write-Host '\u017c'".encode("utf-8")))

    def test_all_powershell_files_are_ascii_or_utf8_bom(self):
        bad = []
        for d, ds, fs in os.walk(ROOT):  # includes parked folders: a parked script must still be safe when restored
            if re.search(r"[\\/](\.git|__pycache__)([\\/]|$)", d + os.sep):
                continue
            for f in fs:
                if f.lower().endswith(PS_EXT):
                    pr = ps_encoding_problem(open(os.path.join(d, f), "rb").read())
                    if pr:
                        bad.append((os.path.relpath(os.path.join(d, f), ROOT), pr))
        self.assertEqual(bad, [])

    def test_active_launchers_probe_every_python_candidate_and_version(self):
        for p in files(*PS_EXT):
            t = rd(p)
            if re.search(r"(?i)\bpython3?\b|\bpy\b", t):
                self.assertRegex(t, r"foreach\s*\(", p)
                self.assertRegex(t, r"python3", p + ": python3 candidate missing")
                self.assertRegex(t, r"3\s*,\s*8|3\.8", p + ": no >=3.8 version check")


class BashQuoting(unittest.TestCase):
    def test_no_word_split_command_substitution_over_find(self):
        bad = []
        for p in files(".sh"):
            for i, line in enumerate(rd(p).splitlines(), 1):
                code = line.split("#", 1)[0] if not line.lstrip().startswith("#") else ""
                if re.search(r"\bfor\s+\w+\s+in\s+\$\(", code) or re.search(r"[\w/'\"-]\s+\$\((?:find|ls)\s", code):
                    bad.append("%s:%d" % (os.path.relpath(p, ROOT), i))
        self.assertEqual(bad, [])

    def test_hook_python_probe_requires_3_8(self):
        for h in ("lock-guard.sh", "team-start.sh"):
            t = rd(os.path.join(ROOT, ".claude", "hooks", h))
            self.assertRegex(t, r"sys\.version_info\s*>=\s*\(3,\s*8\)", h)

    def _project(self):
        base = tempfile.mkdtemp(prefix="ccgs M\u00f3j projekt ")
        proj = os.path.join(base, "gra \u017c\u00f3\u0142w")
        for d in ("design/gdd", "prototypes/Proto \u017c\u00f3\u0142w", "src/uk\u0142ad gry", "production/sprints"):
            os.makedirs(os.path.join(proj, *d.split("/")))
        return base, proj

    @unittest.skipUnless(BASH, "bash not available")
    def test_hooks_survive_spaces_polish_names_and_crlf(self):
        base, proj = self._project()
        try:
            with open(os.path.join(proj, "design", "gdd", "Uk\u0142ad gry.md"), "w", encoding="utf-8", newline="") as f:
                f.write("# Uk\u0142ad\r\n\r\n## Overview\r\nTODO uzupe\u0142ni\u0107\r\n")
            with open(os.path.join(proj, "src", "uk\u0142ad gry", "dane \u0105.json"), "w", encoding="utf-8", newline="") as f:
                f.write('{"a": 1}\r\n')
            with open(os.path.join(proj, "project.yaml"), "w", encoding="utf-8", newline="") as f:
                f.write("engine:\r\n  name: unreal\r\n")
            os.makedirs(os.path.join(proj, ".claude", "hooks"))
            shutil.copy(os.path.join(ROOT, ".claude", "hooks", "yaml-helper.sh"), os.path.join(proj, ".claude", "hooks"))
            with open(os.path.join(proj, "src", "uk\u0142ad gry", "kod \u0105.cpp"), "w", encoding="utf-8") as f:
                f.write("int x;\n")
            env = dict(os.environ, CLAUDE_PROJECT_DIR=proj, PYTHONUTF8="1")
            r = subprocess.run([BASH, "-c", "source .claude/hooks/yaml-helper.sh; get_yaml_key project.yaml engine.name"], capture_output=True, env=env, cwd=proj, timeout=60)
            self.assertEqual(r.stdout.strip(), b"unreal", "CRLF project.yaml value must not keep a trailing CR")
            out = {}
            for h in ("session-start", "detect-gaps", "pre-compact", "team-start", "session-stop"):
                r = subprocess.run([BASH, os.path.join(ROOT, ".claude", "hooks", h + ".sh")], input=b"{}", capture_output=True, env=env, cwd=proj, timeout=60)
                self.assertEqual(r.returncode, 0, "%s rc=%s %s" % (h, r.returncode, r.stderr.decode("utf-8", "replace")))
                out[h] = r.stdout.decode("utf-8", "replace")
            self.assertIn("Proto \u017c\u00f3\u0142w", out["detect-gaps"])  # path with space + Polish letters survives find|while read
            self.assertIn("Uk\u0142ad gry.md", out["pre-compact"])  # CRLF doc with TODO is still detected
            ja = json.dumps({"tool_input": {"file_path": os.path.join(proj, "src", "uk\u0142ad gry", "dane \u0105.json").replace("\\", "/")}}).encode("utf-8")
            r = subprocess.run([BASH, os.path.join(ROOT, ".claude", "hooks", "validate-assets.sh")], input=ja, capture_output=True, env=env, cwd=proj, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
            self.assertNotIn("INVALID", r.stderr.decode("utf-8", "replace").upper().replace("UNCHECKED", ""))
        finally:
            shutil.rmtree(base, ignore_errors=True)

    @unittest.skipUnless(BASH, "bash not available")
    def test_project_coherence_finds_2d_nodes_in_paths_with_spaces(self):
        base, proj = self._project()
        try:
            with open(os.path.join(proj, "project.yaml"), "w", encoding="utf-8", newline="") as f:
                f.write("engine:\n  name: godot\n  physics: Jolt\n")
            open(os.path.join(proj, "project.godot"), "w").write("config_version=5\n")
            with open(os.path.join(proj, "src", "uk\u0142ad gry", "w\u0119ze\u0142 2d.gd"), "w", encoding="utf-8") as f:
                f.write("extends Node2D\n")
            env = dict(os.environ, CLAUDE_PROJECT_DIR=proj, PYTHONUTF8="1")
            r = subprocess.run([BASH, os.path.join(ROOT, ".claude", "scripts", "project-coherence.sh")], capture_output=True, env=env, cwd=proj, timeout=60)
            o = r.stdout.decode("utf-8", "replace")
            self.assertIn("2D nodes were found under src/", o, o)
        finally:
            shutil.rmtree(base, ignore_errors=True)


class DocLinks(unittest.TestCase):
    def test_no_legacy_or_unversioned_engine_doc_links(self):
        legacy, unversioned = [], []
        me = os.path.abspath(__file__)
        for p in files(".md", ".json", ".yaml", ".yml", ".txt", ".sh", ".py"):
            if os.path.abspath(p) == me:
                continue
            rel = os.path.relpath(p, ROOT)
            if rel in HISTORY_DOCS:
                continue
            for m in re.finditer(r"https?://[^\s)>\"'`]+", rd(p)):
                u = m.group(0).rstrip(".,;")
                if "docs.unrealengine.com" in u or re.search(r"/(stable|latest|current)(/|$)", u):
                    legacy.append((rel, u))
                elif "dev.epicgames.com/documentation/en-us/unreal-engine" in u and not re.search(r"application_version=5\.[78]\b", u):
                    unversioned.append((rel, u))
        self.assertEqual(legacy, [])
        self.assertEqual(unversioned, [])


class EngineLines(unittest.TestCase):
    """The kit supports exactly two engine lines: UE 5.7.4 and 5.8.4 (docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md)."""

    def test_compatibility_doc_lists_both_lines_and_sources(self):
        t = rd(os.path.join(ROOT, "docs", "engine-reference", "unreal", "ENGINE-COMPATIBILITY.md"))
        for s in ("5.7.4", "5.8.4", "Visual Studio", "Target.cs", "application_version=5.7", "application_version=5.8"):
            self.assertIn(s, t)

    def test_version_md_names_both_lines_so_gate_precheck_accepts_either(self):
        t = rd(os.path.join(ROOT, "docs", "engine-reference", "unreal", "VERSION.md"))
        for s in ("5.7.4", "5.8.4", '"5.7"', '"5.8"', "ENGINE-COMPATIBILITY.md"):
            self.assertIn(s, t)

    def test_project_yaml_version_is_a_supported_line(self):
        m = re.search(r'^\s+version:\s*"([^"]+)"', rd(os.path.join(ROOT, "project.yaml")), re.M)
        self.assertIsNotNone(m)
        self.assertIn(m.group(1), ("5.7", "5.8"))

    def test_ci_ue_version_is_a_supported_line(self):
        m = re.search(r'UE_VERSION:\s*"([^"]+)"', rd(os.path.join(ROOT, ".github", "workflows", "ci.yml")))
        self.assertIsNotNone(m)
        self.assertIn(m.group(1), ("5.7", "5.8"))

    def test_ue_skills_do_not_claim_58_verification(self):
        for p in sorted(glob.glob(os.path.join(ROOT, ".claude", "skills", "ue-*", "SKILL.md"))):
            t = rd(p)
            self.assertNotRegex(t, r"Verified against the UE 5\.8", p)
            if "Verified against the UE 5.7.4 install" in t:
                self.assertIn("NOT verified against an install", t, p)


class ClaudeConfigCurrent(unittest.TestCase):
    """v1.3.0 draft: fail-closed guards, narrowed skill grants, PowerShell allow rules, Node 24 actions, upstream 1.2.0 read guard."""

    def settings(self):
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_lock_guards_are_fail_closed_and_cover_mcp_writes(self):
        pre = self.settings()["hooks"]["PreToolUse"]
        guards = [(g["matcher"], h) for g in pre for h in g["hooks"] if "lock-guard.sh" in h["command"]]
        self.assertGreaterEqual(len(guards), 3)
        for m, h in guards:
            self.assertEqual(h.get("onFailure"), "block", m)  # Claude Code hooks docs: "Block the action when a hook fails"
        matchers = [m for m, _ in guards]
        self.assertIn("Write|Edit|MultiEdit|NotebookEdit", matchers)
        self.assertIn("Bash|PowerShell", matchers)
        self.assertTrue(any(m.startswith("mcp__") for m in matchers))
        hook = rd(os.path.join(ROOT, ".claude", "hooks", "lock-guard.sh"))
        tail = hook.split("for PY in")[1].split("done")[1]
        self.assertTrue(tail.rstrip().endswith("exit 2"), tail)  # no Python => exit 2, not 0
        # the only way out with 0 is the deliberate CCGS_LOCK_MODE=off bypass (boundaries still run when Python is there)
        for line in tail.splitlines():
            if "exit 0" in line:
                self.assertTrue(line.strip().startswith('[ "$OFF" = 1 ]'), line)
        self.assertIn('[Oo][Ff][Ff]) OFF=1', hook)

    def test_no_skill_grants_bare_bash(self):
        bad = []
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")):
            m = re.search(r"(?m)^allowed-tools:\s*(.*)$", frontmatter(rd(p)) or "")
            if m and re.search(r"(^|[\s,])(Bash|PowerShell)(\(\*\))?\s*(,|$)", m.group(1)):
                bad.append(os.path.relpath(p, ROOT))
        self.assertEqual(bad, [], "a bare Bash/PowerShell in allowed-tools pre-approves EVERY command (Claude Code skills docs)")

    def test_skill_script_rules_point_to_existing_scripts(self):
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")):
            for sc in re.findall(r"Bash\(bash \.claude/scripts/([\w.-]+) \*\)", rd(p)):
                self.assertTrue(os.path.isfile(os.path.join(ROOT, ".claude", "scripts", sc)), (p, sc))

    def test_powershell_allow_mirrors_tool_rules(self):
        allow = self.settings()["permissions"]["allow"]
        for r in allow:
            if r.startswith("Bash(") and (" tools/" in r or "pytest" in r):
                self.assertIn("PowerShell(" + r[5:], allow, r)

    def test_ci_actions_run_on_node24(self):
        t = rd(os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        need = {"actions/checkout": 5, "actions/setup-python": 6, "actions/upload-artifact": 6, "actions/download-artifact": 7}  # first Node 24 majors
        for ref, ver in re.findall(r"uses:\s*([\w-]+/[\w-]+)@[0-9a-f]{40}\s*#\s*v(\d+)", t):
            if ref in need:
                self.assertGreaterEqual(int(ver), need[ref], ref)
        self.assertNotRegex(t, r"(?m)^\s*env:\s*(#.*)?\n(?!\s+\S+:)", "empty env: block")
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "**", "*.md"), recursive=True):
            for ref, ver in re.findall(r"uses:\s*([\w-]+/[\w-]+)@v(\d+)", rd(p)):
                if ref in need:
                    self.assertGreaterEqual(int(ver), need[ref], (p, ref))

    def test_upstream_120_read_guard_and_scripts_present(self):
        pre = self.settings()["hooks"]["PreToolUse"]
        self.assertTrue(any(g["matcher"] == "Read" and any("validate-read.sh" in h["command"] for h in g["hooks"]) for g in pre))
        for f in ("hook-input.sh", "read-guard.sh", "registry.sh", "yaml-get.awk"):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, ".claude", "scripts", f)), f)

    @unittest.skipIf(BASH is None, "bash not found")
    def test_read_guard_refuses_whole_read_of_large_design_doc(self):
        with tempfile.TemporaryDirectory() as proj:
            shutil.copytree(os.path.join(ROOT, ".claude", "hooks"), os.path.join(proj, ".claude", "hooks"))
            shutil.copytree(os.path.join(ROOT, ".claude", "scripts"), os.path.join(proj, ".claude", "scripts"))
            shutil.copy(os.path.join(ROOT, "project.yaml"), proj)
            os.makedirs(os.path.join(proj, "design"))
            big = os.path.join(proj, "design", "big.md")
            with open(big, "w", encoding="utf-8", newline="\n") as f:
                f.write("".join("## Section %d\n%s\n" % (i, "x" * 900) for i in range(60)))
            env = dict(os.environ, CLAUDE_PROJECT_DIR=proj)
            hook = os.path.join(proj, ".claude", "hooks", "validate-read.sh")

            def call(ti):
                return subprocess.run([BASH, hook], input=json.dumps({"tool_name": "Read", "tool_input": ti}).encode(), capture_output=True,
                                      env=env, cwd=proj, timeout=60)
            r = call({"file_path": big})
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(b"Read refused", r.stderr)
            self.assertEqual(call({"file_path": big, "offset": 1, "limit": 40}).returncode, 0)
            self.assertEqual(call({"file_path": os.path.join(proj, "project.yaml")}).returncode, 0)


class SkillStepCommands(unittest.TestCase):
    """v1.3.0 draft review: producer-only toolchain commands in skill steps name the producer (otherwise a session with
    CCGS_AGENT=<agent> gets 'only the producer' and the step fails)."""

    def test_toolchain_mutations_in_skills_pass_by_producer(self):
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")):
            for cmd in re.findall(r"`(python tools/toolchain\.py (?:assign|login-confirm|login-reset|decline)[^`]*)`", rd(p)):
                self.assertIn("--by producer", cmd, "%s: %s" % (p, cmd))


class StudioTemplates(unittest.TestCase):
    """Studia (Postaci, Map, Terenowe, Grip): templates exist, keep the fill rule, stay offline and are linked from agents."""
    T = os.path.join(ROOT, ".claude", "docs", "templates")
    NEEDLES = {
        "studio-postaci.md": ["## 1. Wprowadzenie i koncept", "## 2. Model wizualny", "## 3. Anatomia i geometria", "## 4. Ekspresja",
                              "## 5. Pozy i ruch", "## 6. Kolor", "## 7. Stroje i warianty", "MetaHuman", "ARKit", "Daz Interactive License"],
        "studio-map.md": ["Spawn drużyny A", "Odrodzenie drużyny B", "Strefa neutralna", "Strefa Bossa", "trasa_główna",
                          "trasa_alternatywna", "Otwarty świat", "Zamknięta arena", "Mapa bitewna", "Liniowy świat", "Lochy", "Specjalne",
                          "World Partition", "Data Layers", "HLOD", "PCG"],
        "studio-terenowe.md": ["Landmass", "PCG", "Material Maker", "Krita", "Gaea", "licencja do sprawdzenia przed użyciem komercyjnym",
                               "PureRef", "darmowy tylko do użycia w Unrealu"],
        "studio-grip.md": ["Core loop", "Rejestr licencji", "NDA", "lokalny Git", "Definition of Done"],
    }

    def test_templates_have_required_sections_and_fill_rule(self):
        for name, needles in self.NEEDLES.items():
            t = rd(os.path.join(self.T, name))
            for n in needles + ["Zasada wypełniania", "tools/ask.py", "5.7.4", "5.8.4"]:
                self.assertIn(n, t, "%s lacks %r" % (name, n))

    def test_templates_stay_offline_and_owner_neutral(self):
        for name in self.NEEDLES:
            t = rd(os.path.join(self.T, name))
            self.assertNotRegex(t, r"(?i)marcin|github\.com|perforce cloud|helix core cloud", name)
            self.assertNotIn("Terrain Studio", t, name)
        self.assertNotRegex(rd(os.path.join(self.T, "studio-terenowe.md")), r"\|\s*(World Creator|World Machine|SpeedTree|Substance|Miro)\s*\|")

    def test_agents_link_existing_studio_templates(self):
        linked = set()
        for p in glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md")):
            for m in re.findall(r"\.claude/docs/templates/(studio-[\w-]+\.md)", rd(p)):
                self.assertTrue(os.path.isfile(os.path.join(self.T, m)), "%s -> %s" % (p, m))
                linked.add(m)
        self.assertEqual(linked, set(self.NEEDLES))

    def test_studio_map_recipes_and_excluded_tools_only_in_excluded_lists(self):
        t = rd(os.path.join(self.T, "studio-map.md"))
        for h in ("## 7. Przepis: mapa terenowa", "## 8. Przepis: miasto kamieniczne (generator idealnych kamienic)",
                  "### 7.1 Sign-off: mapa terenowa", "### 8.1 Sign-off: miasto kamieniczne", "NIE lokacja kanoniczna"):
            self.assertIn(h, t)
        paid = re.compile(r"World Machine|Houdini|Firefly|Polycam|Substance|CityEngine")
        bad = [l for l in t.splitlines() if paid.search(l) and "wykluczone" not in l.lower()]
        self.assertEqual(bad, [])

if __name__ == "__main__":
    unittest.main(verbosity=1)

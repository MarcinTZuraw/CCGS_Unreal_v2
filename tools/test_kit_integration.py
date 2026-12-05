#!/usr/bin/env python3
"""Integration: kit CLI + studio desk + roster vs hierarchy. No Unreal Editor.

Catches wiring errors that unit tests miss: default skill_index width, GUI catalog
vs 39 agents, unpinned editor Python blocked, dry-run skips the pin, team validate.
"""
from __future__ import annotations

import io
import json
import os
import py_compile
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY = sys.executable
sys.path.insert(0, str(HERE))

import skill_index as SI  # noqa: E402
import ue_api_truth as T  # noqa: E402
import ue_run as R  # noqa: E402


def cli(*args, cwd=None):
    return subprocess.run(
        [PY, str(ROOT / "tools" / args[0]), *args[1:]],
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def node_eval(script):
    r = subprocess.run(
        ["node", "-e", script],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return r


def call_run(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = R.main(["--json"] + list(argv))
    return code, json.loads(buf.getvalue())


class CompileSurface(unittest.TestCase):
    def test_tools_python_compiles(self):
        bad = []
        for p in sorted(HERE.glob("*.py")):
            if p.name.startswith("test_"):
                continue
            try:
                py_compile.compile(str(p), doraise=True)
            except py_compile.PyCompileError as e:
                bad.append("%s: %s" % (p.name, e))
        self.assertEqual(bad, [])

    def test_studio_gui_javascript_syntax(self):
        files = list((ROOT / "studio-gui").glob("*.js"))
        self.assertGreaterEqual(len(files), 4, files)
        for p in files:
            r = subprocess.run(
                ["node", "--check", str(p)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            self.assertEqual(r.returncode, 0, "%s\n%s%s" % (p.name, r.stdout, r.stderr))


class StudioDesk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = r"""
const fs = require('fs');
const vm = require('vm');
const ctx = { window: {} };
vm.createContext(ctx);
for (const f of ['roster.js','algorithms.js','pipeline.js']) {
  vm.runInContext(fs.readFileSync('studio-gui/' + f, 'utf8'), ctx);
}
const roster = ctx.window.CCGS_ROSTER;
const alg = ctx.window.CCGS_ALGORITHMS;
const pipe = ctx.window.CCGS_PIPELINE;
const ids = roster.map(x => x.id);
const algoIds = Object.keys(alg);
const owners = [];
for (const s of pipe.steps) {
  for (const o of (s.owners || [])) owners.push(o);
  for (const o of (s.algorithms || [])) owners.push(o);
}
for (const k of Object.keys(pipe.limits || {})) owners.push(k);
process.stdout.write(JSON.stringify({
  n: roster.length,
  ids,
  algoIds,
  pipelineOwners: [...new Set(owners)],
  cannot: pipe.cannot.map(c => c.owners).flat()
}));
"""
        r = node_eval(script)
        if r.returncode != 0:
            raise unittest.SkipTest("node cannot load studio-gui: %s%s" % (r.stdout, r.stderr))
        cls.gui = json.loads(r.stdout)

    def test_roster_is_39_and_matches_hierarchy_and_agents(self):
        hier = json.loads((ROOT / "production" / "team" / "hierarchy.json").read_text(encoding="utf-8"))
        agents = {p.stem for p in (ROOT / ".claude" / "agents").glob("*.md") if not p.name.endswith(".bak")}
        gui_ids = set(self.gui["ids"])
        hier_ids = set(hier["agents"])
        self.assertEqual(self.gui["n"], 39)
        self.assertEqual(len(gui_ids), 39)
        self.assertEqual(gui_ids, hier_ids, "GUI roster vs hierarchy.json")
        self.assertEqual(gui_ids, agents, "GUI roster vs .claude/agents")

    def test_twelve_algorithm_seats_are_roster_ids(self):
        algo = set(self.gui["algoIds"])
        self.assertEqual(len(algo), 12, sorted(algo))
        missing = algo - set(self.gui["ids"])
        self.assertEqual(missing, set())

    def test_pipeline_names_only_live_agents(self):
        live = set(self.gui["ids"])
        named = set(self.gui["pipelineOwners"]) | set(self.gui["cannot"])
        self.assertEqual(named - live, set())


class KitCli(unittest.TestCase):
    def test_team_validate_clean(self):
        r = cli("team.py", "validate")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 error(s)", r.stdout)

    def test_skill_index_default_is_two_hits(self):
        r = cli("skill_index.py", "Import FBX through Interchange")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
        self.assertLessEqual(len(lines), 2, lines)
        self.assertTrue(all(ln.startswith(".claude/skills/") for ln in lines), lines)

    def test_skill_index_resolve_default_matches_cli(self):
        hits = SI.resolve("Import FBX through Interchange")
        self.assertLessEqual(len(hits), 2)

    def test_gate_precheck_lists_six_phases(self):
        r = cli("gate_precheck.py", "list")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("6 phases", r.stdout)
        for name in ("systems-design", "technical-setup", "pre-production", "production", "polish", "release"):
            self.assertIn(name, r.stdout)

    def test_unpinned_editor_python_is_env_blocked(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "UE_5.7"
            (root / "Engine" / "Build").mkdir(parents=True)
            (root / "Engine" / "Build" / "Build.version").write_text(
                json.dumps({"MajorVersion": 5, "MinorVersion": 7, "PatchVersion": 4}), encoding="utf-8")
            up = Path(t) / "G" / "G.uproject"
            up.parent.mkdir()
            up.write_text(json.dumps({"FileVersion": 3, "EngineAssociation": "5.7"}), encoding="utf-8")
            script = ROOT / "tools" / "ccgs_probe_python_truth.py"
            code, out = call_run(
                "python", "--engine", "5.7", "--ue-root", str(root),
                "--uproject", str(up), "--script", str(script),
            )
            self.assertEqual(code, 3, out)
            self.assertEqual(out["verdict"], "ENV_BLOCKED")
            self.assertIn("not pinned", out["message"])
            self.assertIn("pin --script", out["message"])

    def test_dry_run_python_does_not_require_pin(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "E"
            up = Path(t) / "P" / "P.uproject"
            code, out = call_run(
                "python", "--engine", "5.7", "--ue-root", str(root),
                "--uproject", str(up), "--script", "s.py", "--dry-run",
            )
            self.assertEqual(code, 0, out)
            self.assertEqual(out["verdict"], "DRY_RUN")

    def test_pin_mismatch_hint_names_both_hashes(self):
        with tempfile.TemporaryDirectory() as d:
            pins = Path(d) / "script-pins.json"
            script = ROOT / "tools" / "ccgs_probe_python_truth.py"
            self.assertTrue(T.pin_script(script, "user", pins)["ok"])
            data = json.loads(pins.read_text(encoding="utf-8"))
            data["pins"][0]["sha256"] = "0" * 64
            pins.write_text(json.dumps(data), encoding="utf-8")
            bad = T.check_pin(script, pins)
            hint = T.pin_owner_hint(bad)
            self.assertEqual(bad["reason"], "S020_HASH_MISMATCH")
            self.assertIn(bad["sha256"], hint)
            self.assertIn("0" * 64, hint)
            self.assertIn("--by user", hint)


class SpecsAndRouting(unittest.TestCase):
    def test_alignment_specs_exist(self):
        for rel in (
            "docs/UE-API-TRUTH.md",
            "docs/AGENT-CONTEXT-BUDGET.md",
            "docs/STUDIO-WEEK-PRO.md",
            "docs/engine-reference/unreal/VERSION.md",
        ):
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_every_agent_routes_through_index_top_two(self):
        miss = []
        for p in sorted((ROOT / ".claude" / "agents").glob("*.md")):
            if p.name.endswith(".bak"):
                continue
            t = p.read_text(encoding="utf-8")
            if "<!-- skill-routing:begin" not in t:
                miss.append((p.name, "no routing block"))
                continue
            if "tools/skill_index.py" not in t or "--top 2" not in t:
                miss.append((p.name, "index --top 2"))
        self.assertEqual(miss, [])

    def test_week_pro_refuses_second_platform(self):
        t = (ROOT / "docs" / "STUDIO-WEEK-PRO.md").read_text(encoding="utf-8")
        for s in ("Chart.js", "pipeline.yaml", "FAISS", "SSIM", "~/.claude"):
            self.assertIn(s, t)


if __name__ == "__main__":
    unittest.main()

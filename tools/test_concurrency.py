"""Concurrency stress test for team.py / locks.py / step.py (stdlib only; runs in a throw-away temp project).

python tools/test_concurrency.py   -> N parallel processes hammer the journal, _INDEX.md, lock records and
                                      step.py checkpoints (begin/attempt/ok on the same id and on different ids).
CCGS_STRESS_PROCS (default 40) sets the process count.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import team as T  # noqa: E402

PY = sys.executable
N = int(os.environ.get("CCGS_STRESS_PROCS") or 40)
AGENTS = ["agent-%d" % i for i in range(5)]
DATE = "2026-01-15"


def spawn(args, root):
    env = dict(os.environ, CCGS_MUTEX_WAIT="120", CCGS_DOD="off")
    env.pop("CCGS_ROOT", None)
    env.pop("CLAUDE_PROJECT_DIR", None)
    return subprocess.Popen([PY] + args, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            encoding="utf-8", errors="replace")


def wait_all(procs, timeout=300):
    out = []
    end = time.time() + timeout
    for p in procs:
        so, se = p.communicate(timeout=max(1, end - time.time()))
        out.append((p.returncode, so, se))
    return out


class Concurrency(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ccgs-conc-")
        os.makedirs(os.path.join(self.root, ".claude", "agents"))
        for a in AGENTS:
            with open(os.path.join(self.root, ".claude", "agents", a + ".md"), "w", encoding="utf-8") as f:
                f.write("---\nname: %s\n---\n" % a)
        self.tools = os.path.join(self.root, "tools")
        os.makedirs(self.tools)
        for f in ("team.py", "locks.py", "boundaries.py", "memory_levels.py", "governance.py"):
            shutil.copy2(os.path.join(HERE, f), self.tools)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def leftovers(self):
        bad = []
        for dp, _, fs in os.walk(os.path.join(self.root, "production")):
            bad += [os.path.join(dp, f) for f in fs if f.endswith((".lck", ".tmp", ".steal")) or ".stale-" in f]
        return bad

    def test_journal_and_index_parallel(self):
        team = os.path.join(self.tools, "team.py")
        rounds = 3
        expected = set()
        for r in range(rounds):
            procs = []
            for i in range(N):
                a = AGENTS[i % len(AGENTS)]
                txt = "entry r%d p%d" % (r, i)
                expected.add((a, txt))
                procs.append(spawn([team, "--root", self.root, "journal", a, txt, "--kind", "note", "--date", DATE], self.root))
            for rc, so, se in wait_all(procs):
                self.assertEqual(rc, 0, se)
                self.assertNotIn("Traceback", se)
        text = T.rd(os.path.join(self.root, "production", "journal", DATE + ".md"))
        secs = T.sections(text)
        got = set()
        for a, lines in secs.items():
            for ln in lines:
                m = re.match(r"- \[note\] \d\d:\d\d (.*)$", ln)
                self.assertIsNotNone(m, ln)
                got.add((a, m.group(1)))
        self.assertEqual(got, expected, "lost or extra journal entries")
        self.assertEqual(sum(len(v) for v in secs.values()), N * rounds, "duplicate entries")
        idx = T.rd(os.path.join(self.root, "production", "journal", "_INDEX.md"))
        self.assertIn("| %d | %d |" % (len(AGENTS), N * rounds), idx, "index out of date after the last journal write")
        self.assertEqual(self.leftovers(), [])

    def test_lock_contention(self):
        lk = os.path.join(self.tools, "locks.py")
        target = "src/shared.cpp"
        procs = [spawn([lk, "--root", self.root, "acquire", target, "--owner", "agent-x%d" % i, "--task", "t"], self.root) for i in range(N)]
        res = wait_all(procs)
        winners = [i for i, (rc, _, _) in enumerate(res) if rc == 0]
        self.assertEqual(len(winners), 1, "exactly one process must own the shared lock: %r" % [r[0] for r in res])
        for rc, so, se in res:
            self.assertIn(rc, (0, 1), se)
            self.assertNotIn("Traceback", se)
        # distinct paths: all must succeed, then all release
        procs = [spawn([lk, "--root", self.root, "acquire", "src/f%d.cpp" % i, "--owner", "agent-y%d" % i], self.root) for i in range(N)]
        for rc, so, se in wait_all(procs):
            self.assertEqual(rc, 0, se)
        procs = [spawn([lk, "--root", self.root, "release", "src/f%d.cpp" % i, "--owner", "agent-y%d" % i], self.root) for i in range(N)]
        for rc, so, se in wait_all(procs):
            self.assertEqual(rc, 0, se)
        left = [f for f in os.listdir(os.path.join(self.root, "production", "locks")) if f.endswith(".lock")]
        self.assertEqual(len(left), 1, left)

    def test_mutex_stale_dead_owner_is_broken(self):
        fp = os.path.join(self.root, "production", "x.json")
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        p = subprocess.Popen([PY, "-c", "pass"])
        p.wait()  # a pid that has just exited
        with open(fp + ".lck", "w", encoding="utf-8") as f:
            json.dump({"pid": p.pid, "host": T._host(), "token": "dead", "t": time.time() - 5}, f)
        old = time.time() - 5
        os.utime(fp + ".lck", (old, old))
        t0 = time.time()
        with T.mutex(fp, wait=10):
            pass
        self.assertLess(time.time() - t0, 5)
        self.assertFalse(os.path.exists(fp + ".lck"))

    def test_mutex_live_owner_not_stolen(self):
        fp = os.path.join(self.root, "production", "y.json")
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp + ".lck", "w", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(), "host": T._host(), "token": "live", "t": time.time() - 60}, f)
        old = time.time() - 60
        os.utime(fp + ".lck", (old, old))  # 60 s old but owner alive -> must NOT be stolen (old code stole after 30 s)
        with self.assertRaises(TimeoutError):
            with T.mutex(fp, wait=0.5):
                pass
        with open(fp + ".lck", encoding="utf-8") as f:
            self.assertEqual(json.load(f)["token"], "live")


STEP_AGENTS = ["producer", "gameplay-programmer", "technical-artist", "qa-lead"]
SAG = "gameplay-programmer"


class StepConcurrency(unittest.TestCase):
    """step.py checkpoints under N parallel processes: no corrupt JSON, no lost update, exit codes 0/1/2/3 per spec 21."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ccgs-conc-step-")
        os.makedirs(os.path.join(self.root, ".claude", "agents"))
        for a in STEP_AGENTS:
            with open(os.path.join(self.root, ".claude", "agents", a + ".md"), "w", encoding="utf-8") as f:
                f.write("---\nname: %s\ndescription: \"t\"\n---\nx\n" % a)
            for sub in ("inbox", "outbox"):
                os.makedirs(os.path.join(self.root, "production", "team", a, sub))
        for d in ("gaps", "handoffs", "reviews", "journal"):
            os.makedirs(os.path.join(self.root, "production", d), exist_ok=True)
        kit = os.path.dirname(HERE)
        shutil.copy(os.path.join(kit, "production", "toolchain.json"), os.path.join(self.root, "production", "toolchain.json"))
        self.tools = os.path.join(self.root, "tools")
        os.makedirs(self.tools)
        for f in ("team.py", "locks.py", "boundaries.py", "memory_levels.py", "governance.py", "toolchain.py", "step.py", "gate_precheck.py"):
            shutil.copy2(os.path.join(HERE, f), self.tools)
        self.step = os.path.join(self.tools, "step.py")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_all(self, argvs, env=None):
        procs = []
        for a in argvs:
            p = spawn([self.step, "--root", self.root] + a + ["--json"], self.root)
            procs.append(p)
        out = []
        for rc, so, se in wait_all(procs):
            self.assertNotIn("Traceback", se)
            d = json.loads(so)  # exactly one JSON object on stdout, always
            self.assertEqual(d["code"], rc)
            self.assertIn(rc, (0, 1, 2, 3))
            out.append((rc, d))
        return out

    def cp(self, cid):
        with open(os.path.join(self.root, "production", "checkpoints", cid + ".json"), encoding="utf-8") as f:
            return json.load(f)

    def leftovers(self):
        bad = []
        for dp, _, fs in os.walk(os.path.join(self.root, "production")):
            bad += [os.path.join(dp, f) for f in fs if f.endswith((".lck", ".tmp", ".steal")) or ".stale-" in f]
        return bad

    def validate(self):
        r = subprocess.run([PY, self.step, "--root", self.root, "validate", "--json"], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_parallel_begin_same_id_exactly_one_step(self):
        res = self.run_all([["begin", "same", "--agent", SAG, "--step", "s%d" % i] for i in range(N)])
        codes = sorted(rc for rc, _ in res)
        self.assertEqual(codes.count(0), 1, codes)
        self.assertEqual(codes.count(1), N - 1, codes)
        self.assertTrue(all(d["data"]["reason"] == "step_in_progress" for rc, d in res if rc == 1))
        self.assertEqual(len(self.cp("same")["steps"]), 1)
        self.validate()
        self.assertEqual(self.leftovers(), [])

    def test_parallel_attempts_same_id_two_then_stop(self):
        self.assertEqual(self.run_all([["begin", "lim", "--agent", SAG, "--step", "one"]])[0][0], 0)
        res = self.run_all([["attempt", "lim"] for _ in range(N)])
        codes = [rc for rc, _ in res]
        self.assertEqual(codes.count(0), 2, codes)          # attempt 1 and 2, never 3: no lost update of the counter
        self.assertEqual(codes.count(1), N - 2, codes)      # the 3rd request raises STOP, the rest see STOP active
        reasons = sorted(set(d["data"]["reason"] for rc, d in res if rc == 1))
        self.assertTrue(set(reasons) <= {"attempt_limit", "stop_active", "checkpoint_stopped"}, reasons)
        self.assertEqual([d["data"].get("reason") for rc, d in res].count("attempt_limit"), 1)
        cp = self.cp("lim")
        self.assertEqual(cp["status"], "stopped")
        self.assertEqual(len(cp["steps"][0]["attempts"]), 2)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "production", "STOP")))
        self.assertEqual(len([g for g in os.listdir(os.path.join(self.root, "production", "gaps")) if g.startswith("GAP-")]), 1)
        self.validate()
        self.assertEqual(self.leftovers(), [])

    def test_parallel_begin_attempt_ok_different_ids(self):
        ids = ["c%d" % i for i in range(N)]
        for phase in (["begin", None, "--agent", SAG, "--step", "work"], ["attempt", None], ["ok", None, "--final", "--note", "done"]):
            res = self.run_all([[phase[0], cid] + phase[2:] for cid in ids])
            self.assertEqual([rc for rc, _ in res], [0] * N, [d["message"] for rc, d in res if rc])
        for cid in ids:
            cp = self.cp(cid)
            self.assertEqual(cp["status"], "done", cid)
            self.assertEqual(len(cp["steps"]), 1)
            self.assertEqual([a["result"] for a in cp["steps"][0]["attempts"]], ["ok"])
        self.validate()
        self.assertEqual(self.leftovers(), [])

    def test_mixed_exit_codes_in_parallel(self):
        self.assertEqual(self.run_all([["begin", "mix", "--agent", SAG, "--step", "one"]])[0][0], 0)
        argv = []
        for i in range(N):
            k = i % 4
            if k == 0:
                argv.append(["begin", "ok%d" % i, "--agent", SAG, "--step", "x"])          # 0 (own id)
            elif k == 1:
                argv.append(["begin", "BAD ID", "--agent", SAG, "--step", "x"])           # 2 bad argument
            elif k == 2:
                argv.append(["begin", "art%d" % i, "--agent", "technical-artist", "--step", "m", "--category", "modeling"])  # 3 not ready
            else:
                argv.append(["status", "mix"])                                          # 0
        res = self.run_all(argv)
        for (rc, d), a in zip(res, argv):
            if a[1] == "BAD ID":
                self.assertEqual(rc, 2, d)
            elif a[0] == "begin" and a[1].startswith("art"):
                self.assertEqual(rc, 3, d)
            elif a[0] == "begin":
                self.assertEqual(rc, 0, d)
            elif a[0] == "status":
                self.assertEqual(rc, 0, d)
        self.validate()
        self.assertEqual(self.leftovers(), [])

    def test_busy_checkpoint_mutex_is_exit_1_busy_and_writes_nothing(self):
        self.assertEqual(self.run_all([["begin", "busy", "--agent", SAG, "--step", "one"]])[0][0], 0)
        before = self.cp("busy")
        fp = os.path.join(self.root, "production", "checkpoints", "busy.json")
        with T.mutex(fp, wait=5):
            env = dict(os.environ, CCGS_MUTEX_WAIT="0.5")
            env.pop("CCGS_ROOT", None)
            env.pop("CLAUDE_PROJECT_DIR", None)
            r = subprocess.run([PY, self.step, "--root", self.root, "attempt", "busy", "--json"], capture_output=True, text=True, env=env, timeout=60)
        d = json.loads(r.stdout)
        self.assertEqual(r.returncode, 1, d)
        self.assertEqual(d["data"]["reason"], "busy")
        self.assertEqual(self.cp("busy"), before)
        self.assertEqual(self.leftovers(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Testy zgodności modułu z TEAM-SYSTEM-SPEC (v1) + współbieżność. Uruchamiane wyłącznie w katalogu tymczasowym.
   python tools/test_team_flow.py"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, unittest, time
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable

def run(root, script, *a, env=None, inp=None):
    e = dict(os.environ); e.pop("CCGS_AGENT", None); e.pop("CLAUDE_PROJECT_DIR", None); e.update(env or {})
    return subprocess.run([PY, os.path.join(root, "tools", script), "--root", root] + list(a), capture_output=True, text=True, env=e, input=inp)

class Flow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.mkdtemp(prefix="teamflow-")
        os.makedirs(os.path.join(cls.t, ".claude", "agents"))
        for a in ("producer", "lead-programmer", "gameplay-programmer", "ui-programmer", "qa-tester", "newbie-agent"):
            open(os.path.join(cls.t, ".claude", "agents", a + ".md"), "w").write("---\nname: %s\n---\nx\n" % a)
        r = subprocess.run([PY, os.path.join(KIT, "tools", "team-init.py"), "--target", cls.t], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.init_out = r.stdout
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.t, ignore_errors=True)

    def test_01_layout_and_workspaces(self):
        for d in ("production/team", "production/journal", "production/locks", "production/handoffs", "production/reviews", "production/gaps", "production/memory"):
            self.assertTrue(os.path.isdir(os.path.join(self.t, d)), d)
        for a in ("producer", "gameplay-programmer", "newbie-agent"):
            for f in ("README.md", "notes.md"): self.assertTrue(os.path.isfile(os.path.join(self.t, "production/team", a, f)), a + "/" + f)
            for f in ("inbox", "outbox"): self.assertTrue(os.path.isdir(os.path.join(self.t, "production/team", a, f)))
        self.assertTrue(os.path.isfile(os.path.join(self.t, "production/team/_HIERARCHY.md")))
        gi = open(os.path.join(self.t, ".gitignore")).read()
        for l in ("production/locks/*.lock", "production/memory/previous-day.md"): self.assertIn(l, gi)
        self.assertIn("<!-- team-system -->", open(os.path.join(self.t, "CLAUDE.md")).read())

    def test_02_init_idempotent(self):
        r = subprocess.run([PY, os.path.join(KIT, "tools", "team-init.py"), "--target", self.t], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0); self.assertNotIn("created", r.stdout.replace("0 created", ""))
        s = json.load(open(os.path.join(self.t, ".claude/settings.json")))
        n = sum(1 for g in s["hooks"]["PreToolUse"] for h in g["hooks"] if "lock-guard" in h["command"])
        self.assertEqual(n, 3)  # guard (Write|Edit|MultiEdit|NotebookEdit) + MCP write-like tools + guard-bash (Bash|PowerShell)
        ms = {g["matcher"] for g in s["hooks"]["PreToolUse"]}
        self.assertTrue({"Write|Edit|MultiEdit|NotebookEdit", "mcp__.*__(write|edit|create|move|delete|remove|rename).*", "Bash|PowerShell"} <= ms)
        self.assertTrue(any("team-start" in h["command"] for g in s["hooks"]["SessionStart"] for h in g["hooks"]))
        gi = open(os.path.join(self.t, ".gitignore")).read()
        for l in ("production/locks/*.lck", "production/locks/*.takeover", "production/locks/.guard-heartbeat"): self.assertIn(l, gi)

    def test_03_unknown_agent_inferred_gap(self):
        r = run(self.t, "team.py", "gap", "list"); self.assertIn("hierarchy", r.stdout.lower() + "".join(os.listdir(os.path.join(self.t, "production/gaps"))).lower() + open(os.path.join(self.t, "production/gaps", [f for f in os.listdir(os.path.join(self.t, "production/gaps")) if f.startswith("GAP-")][0]), encoding="utf-8").read())
        self.assertIn("newbie-agent", "".join(open(os.path.join(self.t, "production/gaps", f), encoding="utf-8").read() for f in os.listdir(os.path.join(self.t, "production/gaps")) if f.startswith("GAP-")))

    def test_04_lock_file_format(self):
        r = run(self.t, "locks.py", "acquire", "src/Hero.gd", "--owner", "gameplay-programmer", "--task", "S-1", "--purpose", "t"); self.assertEqual(r.returncode, 0, r.stderr)
        fs = [f for f in os.listdir(os.path.join(self.t, "production/locks")) if f.endswith(".lock")]; self.assertEqual(len(fs), 1)
        h8 = hashlib.sha1(b"src/hero.gd").hexdigest()[:8]
        self.assertEqual(fs[0], "src__hero.gd~%s.lock" % h8)
        d = json.load(open(os.path.join(self.t, "production/locks", fs[0])))
        for k in ("path", "owner", "task", "purpose", "started", "expires"): self.assertIn(k, d)
        self.assertRegex(d["started"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(run(self.t, "locks.py", "acquire", "src/Hero.gd", "--owner", "ui-programmer", "--task", "S-2").returncode, 1)
        self.assertEqual(run(self.t, "locks.py", "acquire", "../x", "--owner", "ui-programmer", "--task", "S").returncode, 2)
        # v1.1: wielkość liter i NFC nie tworzą dwóch blokad tej samej ścieżki
        self.assertEqual(run(self.t, "locks.py", "acquire", "SRC/hero.GD", "--owner", "ui-programmer", "--task", "S-3").returncode, 1)
        import unicodedata
        nfd, nfc = unicodedata.normalize("NFD", "src/zażółć.gd"), unicodedata.normalize("NFC", "src/zażółć.gd")
        self.assertEqual(run(self.t, "locks.py", "acquire", nfd, "--owner", "a", "--task", "T").returncode, 0)
        self.assertEqual(run(self.t, "locks.py", "acquire", nfc, "--owner", "b", "--task", "T").returncode, 1)
        run(self.t, "locks.py", "release", "--all", "--owner", "a")  # passes the queued waiter
        run(self.t, "locks.py", "release", "--all", "--owner", "b")
        run(self.t, "locks.py", "release", "--all", "--owner", "gameplay-programmer")
        run(self.t, "locks.py", "release", "--all", "--owner", "ui-programmer")
        self.assertEqual(run(self.t, "locks.py", "acquire", "src/ai/", "--owner", "a", "--task", "T").returncode, 0)
        d2 = [f for f in os.listdir(os.path.join(self.t, "production/locks")) if f.endswith(".lock")][0]; self.assertIn("__DIR~", d2)
        run(self.t, "locks.py", "release", "--all", "--owner", "a")

    def test_05_race_30_processes(self):
        for rnd in range(3):
            ps = [subprocess.Popen([PY, os.path.join(self.t, "tools/locks.py"), "--root", self.t, "acquire", "race/File.gd", "--owner", "w%d" % i, "--task", "T"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(30)]
            rc = [p.wait() for p in ps]; self.assertEqual(rc.count(0), 1, rc)
            run(self.t, "locks.py", "release", "race/File.gd", "--owner", [i for i, c in enumerate(rc) if c == 0] and "w%d" % rc.index(0))
        # dir vs file overlap race
        ps = [subprocess.Popen([PY, os.path.join(self.t, "tools/locks.py"), "--root", self.t, "acquire", p, "--owner", "o%d" % i, "--task", "T"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i, p in enumerate(["ov/", "ov/a.gd", "ov/b.gd", "ov/", "ov/a.gd"] * 4)]
        ok = [p.wait() for p in ps].count(0); live = json.loads(run(self.t, "locks.py", "list", "--json").stdout)["locks"]
        paths = [l["path"] for l in live]
        self.assertFalse("ov/" in paths and any(x.startswith("ov/") and x != "ov/" for x in paths), paths)
        run(self.t, "locks.py", "gc", "--quiet")

    def test_06_counter_mutual_exclusion(self):
        cnt = os.path.join(self.t, "cnt.txt"); open(cnt, "w").write("0")
        worker = ("import subprocess,sys,time\nPY,T,i,cnt=sys.argv[1:5]\nfor _ in range(8):\n"
                  " while subprocess.run([PY,T+'/tools/locks.py','--root',T,'acquire','ctr.txt','--owner','w'+i,'--task','T'],capture_output=True).returncode!=0: time.sleep(0.02)\n"
                  " v=int(open(cnt).read()); open(cnt,'w').write(str(v+1))\n"
                  " subprocess.run([PY,T+'/tools/locks.py','--root',T,'release','ctr.txt','--owner','w'+i],capture_output=True)\n")
        ps = [subprocess.Popen([PY, "-c", worker, PY, self.t, str(i), cnt]) for i in range(12)]
        [p.wait() for p in ps]; self.assertEqual(int(open(cnt).read()), 96)

    def test_07_expiry_takeover(self):
        run(self.t, "locks.py", "acquire", "exp.gd", "--owner", "a", "--task", "T", "--ttl", "1")
        f = [x for x in os.listdir(os.path.join(self.t, "production/locks")) if x.startswith("exp.gd")][0]; p = os.path.join(self.t, "production/locks", f)
        d = json.load(open(p)); d["expires"] = "2000-01-01T00:00:00Z"; json.dump(d, open(p, "w"))
        ps = [subprocess.Popen([PY, os.path.join(self.t, "tools/locks.py"), "--root", self.t, "acquire", "exp.gd", "--owner", "x%d" % i, "--task", "T"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(20)]
        self.assertEqual([q.wait() for q in ps].count(0), 1); run(self.t, "locks.py", "release", "--all", "--owner", "x0", "--force")

    def test_08_journal_memory_flow(self):
        T = self.t
        run(T, "team.py", "journal", "gameplay-programmer", "zrobiłem moduł zdrowia", "--kind", "done")
        run(T, "team.py", "journal", "gameplay-programmer", "sygnały zamiast pętli", "--kind", "decision")
        run(T, "team.py", "journal", "producer", "dopisać testy", "--kind", "next")
        today = time.strftime("%Y-%m-%d"); j = open(os.path.join(T, "production/journal", today + ".md"), encoding="utf-8").read()
        self.assertIn("## gameplay-programmer", j); self.assertRegex(j, r"- \[done\] \d\d:\d\d zrobiłem")
        # wczorajszy dziennik → pamięć
        open(os.path.join(T, "production/journal/2026-01-01.md"), "w", encoding="utf-8").write("# Work journal - 2026-01-01\n\n## producer\n- [done] 10:00 skończony sprint\n- [next] 17:00 przegląd HUD\n")
        r = run(T, "team.py", "memory", "--date", "2026-01-02"); self.assertEqual(r.returncode, 0, r.stderr)
        m = open(os.path.join(T, "production/memory/previous-day.md"), encoding="utf-8").read()
        self.assertIn("generated_for: 2026-01-02", m); self.assertIn("source_journal: 2026-01-01", m); self.assertIn("skończony sprint", m); self.assertIn("przegląd HUD", m)
        run(T, "team.py", "memory")  # przywróć na dziś
        # concurrent journal appends
        gp = [subprocess.Popen([PY, os.path.join(T, "tools/team.py"), "--root", T, "gap", "add", "--level", "team", "--owner", "producer", "--by", "qa-tester", "--title", "brak %d" % i], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(12)]
        [p.wait() for p in gp]; ids = [f[:7] for f in os.listdir(os.path.join(T, "production/gaps")) if re.match(r"GAP-\d+", f)]
        self.assertEqual(len(ids), len(set(ids)), "duplikaty numerów GAP")
        ps = [subprocess.Popen([PY, os.path.join(T, "tools/team.py"), "--root", T, "journal", "qa-tester", "wpis %d" % i, "--kind", "note"], stdout=subprocess.DEVNULL) for i in range(25)]
        [p.wait() for p in ps]; j = open(os.path.join(T, "production/journal", today + ".md"), encoding="utf-8").read()
        self.assertEqual(len(re.findall(r"\[note\] \d\d:\d\d wpis \d+", j)), 25)

    def test_09_messages_handoff_review_gap(self):
        T = self.t
        r = run(T, "team.py", "msg", "--from", "producer", "--to", "@leads,gameplay-programmer", "--subject", "Test wiadomości", "--body", "treść"); self.assertEqual(r.returncode, 0, r.stderr)
        ib = os.listdir(os.path.join(T, "production/team/gameplay-programmer/inbox")); self.assertTrue(any(re.match(r"\d{8}-\d{6}-producer-test-wiadomo", f) for f in ib), ib)
        self.assertTrue(os.listdir(os.path.join(T, "production/team/producer/outbox")))
        h = run(T, "team.py", "handoff", "new", "--help"); self.assertEqual(h.returncode, 0)
        r = run(T, "team.py", "review", "who", "gameplay-programmer"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("lead-programmer", r.stdout)
        r = run(T, "team.py", "gap", "add", "--help"); self.assertEqual(r.returncode, 0)
        st = run(T, "team.py", "status"); self.assertEqual(st.returncode, 0)

    def test_09b_v11_validation(self):
        T = self.t
        v = run(T, "team.py", "validate"); self.assertIn("validate:", v.stdout)  # fixture ma tylko 6 agentów => błędy oczekiwane (kod 1)
        self.assertIn(v.returncode, (0, 1))  # zależnie od dostarczonej hierarchii
        for bad in ("Bad Name", "../x", "UPPER", "-x", "a" * 65):
            self.assertEqual(run(T, "team.py", "journal", bad, "x").returncode, 2, bad)
        self.assertEqual(run(T, "team.py", "journal", "producer", "x", "--date", "2026-02-30").returncode, 2)
        self.assertEqual(run(T, "team.py", "journal", "producer", "x", "--date", "2026-13-01").returncode, 2)
        self.assertEqual(run(T, "team.py", "handoff", "new", "--from", "producer", "--to", "no-such-agent", "--task", "T", "--slug", "s").returncode, 2)
        self.assertEqual(run(T, "locks.py", "acquire", "../outside", "--owner", "a", "--task", "T").returncode, 2)
        self.assertEqual(run(T, "locks.py", "acquire", "/etc/passwd", "--owner", "a", "--task", "T").returncode, 2)
        # pamięć: days_since_source + NOTE
        open(os.path.join(T, "production/journal/2026-01-01.md"), "w", encoding="utf-8").write("# Work journal - 2026-01-01\n\n## producer\n- [done] 10:00 x\n")
        run(T, "team.py", "memory", "--date", "2026-01-05")
        m = open(os.path.join(T, "production/memory/previous-day.md"), encoding="utf-8").read()
        self.assertIn("days_since_source: 4", m); self.assertIn("NOTE", m)
        run(T, "team.py", "memory")
        # kolizja nazwy pliku => sufiks -N (dwie wiadomości w tej samej sekundzie, ten sam temat)
        for _ in range(4): run(T, "team.py", "msg", "--from", "producer", "--to", "qa-tester", "--subject", "kolizja", "--body", "b")
        ib = [f for f in os.listdir(os.path.join(T, "production/team/qa-tester/inbox")) if "kolizja" in f]
        self.assertEqual(len(ib), len(set(ib))); self.assertEqual(len(ib), 4)
        # polsko-znakowy tekst w dzienniku (UTF-8)
        run(T, "team.py", "journal", "producer", "zażółć gęślą jaźń", "--kind", "note")
        self.assertIn("zażółć gęślą jaźń", open(os.path.join(T, "production/journal", time.strftime("%Y-%m-%d") + ".md"), encoding="utf-8").read())

    def test_09c_half_written_lock(self):
        T = self.t; d = os.path.join(T, "production/locks")
        run(T, "locks.py", "acquire", "half/File.gd", "--owner", "a", "--task", "T")
        f = [x for x in os.listdir(d) if x.startswith("half__file.gd")][0]
        open(os.path.join(d, f), "w").write('{"path": "half/Fil')  # półzapis, świeży
        self.assertEqual(run(T, "locks.py", "acquire", "half/File.gd", "--owner", "b", "--task", "T").returncode, 1)
        old = time.time() - 30; os.utime(os.path.join(d, f), (old, old))
        self.assertEqual(run(T, "locks.py", "acquire", "half/File.gd", "--owner", "b", "--task", "T").returncode, 0)
        run(T, "locks.py", "release", "--all", "--owner", "b")

    def test_10_hooks(self):
        T = self.t; env = {"CLAUDE_PROJECT_DIR": T}
        run(T, "locks.py", "acquire", "src/hp.gd", "--owner", "alice", "--task", "T")
        def guard(payload, extra=None):
            e = dict(os.environ); e.pop("CCGS_AGENT", None); e.update(env); e.update(extra or {})
            return subprocess.run(["bash", os.path.join(T, ".claude/hooks/lock-guard.sh")], input=json.dumps(payload), capture_output=True, text=True, env=e)
        p = {"tool_input": {"file_path": os.path.join(T, "src/hp.gd")}}
        self.assertEqual(guard(dict(p, agent_type="bob")).returncode, 2)
        self.assertEqual(guard(dict(p, agent_type="alice")).returncode, 0)
        self.assertEqual(guard(p).returncode, 0)  # tożsamość nieznana → tylko porada
        self.assertEqual(guard(dict(p, agent_type="bob"), {"CCGS_LOCK_MODE": "off"}).returncode, 0)
        self.assertEqual(guard({"tool_input": {"file_path": os.path.join(T, "production/journal/x.md")}, "agent_type": "bob"}).returncode, 0)
        e = dict(os.environ); e.update(env); b = subprocess.run(["bash", os.path.join(T, ".claude/hooks/team-start.sh")], capture_output=True, text=True, env=e)
        self.assertEqual(b.returncode, 0); self.assertIn("day-start", b.stdout)
        run(T, "locks.py", "release", "--all", "--owner", "alice")

if __name__ == "__main__":
    unittest.main(verbosity=2)

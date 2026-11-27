#!/usr/bin/env python3
"""tools/ue_ubt_guard.py and its use in tools/ue_run.py: single-UBT lock, stale locks, timeouts. No engine needed."""
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ue_ubt_guard as G  # noqa: E402
import ue_run as R  # noqa: E402


def dead_pid():
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


class Guard(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.msgs = []

    def guard(self, **kw):
        kw.setdefault("foreign", lambda: [])
        kw.setdefault("poll", 0.02)
        return G.UbtGuard("test", directory=self.t.name, log=self.msgs.append, **kw)

    def lock(self):
        return Path(self.t.name) / G.LOCK_NAME

    def write_lock(self, **info):
        self.lock().write_text(json.dumps(info), encoding="utf-8")

    def test_acquire_writes_pid_and_release_keeps_last_record(self):
        with self.guard() as g:
            info = json.loads(self.lock().read_text(encoding="utf-8"))
            self.assertEqual(info["pid"], os.getpid())
            self.assertEqual(info["purpose"], "test")
            self.assertTrue(g.token)
        self.assertFalse(self.lock().exists())
        self.assertTrue((Path(self.t.name) / (G.LOCK_NAME + ".last")).is_file())

    def test_second_holder_times_out_with_a_clear_message(self):
        with self.guard():
            with self.assertRaises(G.GuardTimeout) as cm:
                self.guard(wait=0.3).acquire()
        self.assertIn("timeout", str(cm.exception))
        self.assertIn("pid %d" % os.getpid(), str(cm.exception))
        self.assertTrue(any("waiting for UBT lock" in m for m in self.msgs))

    def test_waits_until_the_holder_releases(self):
        first = self.guard().acquire()
        threading.Timer(0.3, first.release).start()
        second = self.guard(wait=10).acquire()
        self.assertGreaterEqual(second.waited, 0.2)
        second.release()

    def test_dead_owner_is_stale_and_moved_aside_not_deleted(self):
        self.write_lock(pid=dead_pid(), started=time.time(), purpose="old build", token="x")
        with self.guard(wait=2):
            pass
        aside = list(Path(self.t.name).glob(G.LOCK_NAME + ".stale-*"))
        self.assertEqual(len(aside), 1)
        self.assertEqual(json.loads(aside[0].read_text(encoding="utf-8"))["purpose"], "old build")

    def test_old_lock_of_a_live_pid_is_stale_after_max_age(self):
        self.write_lock(pid=os.getpid(), started=time.time() - 100, purpose="hung", token="x")
        with self.guard(wait=2, max_age=10):
            pass
        self.assertEqual(len(list(Path(self.t.name).glob(G.LOCK_NAME + ".stale-*"))), 1)

    def test_unreadable_lock_is_stale_only_when_old(self):
        self.lock().write_text("{garbage", encoding="utf-8")
        with self.assertRaises(G.GuardTimeout):
            self.guard(wait=0.2).acquire()
        old = time.time() - 120
        os.utime(self.lock(), (old, old))
        with self.guard(wait=2):
            pass

    def test_foreign_ubt_process_blocks_and_leaves_no_lock(self):
        with self.assertRaises(G.GuardTimeout) as cm:
            self.guard(wait=0.2, foreign=lambda: [999999]).acquire()
        self.assertIn("UnrealBuildTool", str(cm.exception))
        self.assertFalse(self.lock().exists())

    def test_release_does_not_touch_someone_elses_lock(self):
        g = self.guard().acquire()
        self.write_lock(pid=os.getpid(), started=time.time(), purpose="other", token="other")
        g.release()
        self.assertEqual(json.loads(self.lock().read_text(encoding="utf-8"))["token"], "other")

    def test_lock_dir_precedence(self):
        with mock.patch.dict(os.environ, {"CCGS_UBT_LOCK_DIR": self.t.name, "CCGS_SCRATCH_ROOT": "elsewhere"}):
            self.assertEqual(G.lock_dir(), Path(self.t.name))
        env = {k: v for k, v in os.environ.items() if k != "CCGS_UBT_LOCK_DIR"}
        env["CCGS_SCRATCH_ROOT"] = self.t.name
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(G.lock_dir(), Path(self.t.name))

    def test_wait_from_environment(self):
        with mock.patch.dict(os.environ, {"CCGS_UBT_WAIT": "7"}):
            self.assertEqual(G.UbtGuard("x", directory=self.t.name, foreign=lambda: []).wait, 7)

    def test_pid_alive(self):
        self.assertTrue(G.pid_alive(os.getpid()))
        self.assertFalse(G.pid_alive(dead_pid()))
        self.assertFalse(G.pid_alive(None))


class RunnerTimeouts(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)

    def test_hanging_child_ends_with_timeout_and_a_log_line(self):
        class A:
            dry_run = False
        log = Path(self.t.name) / "l.log"
        t0 = time.time()
        with self.assertRaises(R.Stop) as cm:
            R.run(A(), [sys.executable, "-c", "import time; time.sleep(60)"], log, timeout=1)
        self.assertLess(time.time() - t0, 30)
        self.assertEqual(cm.exception.verdict, "TIMEOUT")
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("CCGS_TIMEOUT", log.read_text(encoding="utf-8"))

    def test_dry_run_holds_no_guard(self):
        class A:
            dry_run = True
        with mock.patch.object(G.UbtGuard, "acquire", side_effect=AssertionError("guard in dry run")):
            with R.guarded(A(), "x"):
                pass

    def test_python_step_prewarms_targets_and_has_a_timeout(self):
        buf = io.StringIO()
        up = Path(self.t.name) / "P" / "P.uproject"
        with redirect_stdout(buf):
            code = R.main(["--json", "python", "--engine", "5.7", "--ue-root", str(Path(self.t.name) / "E"), "--uproject", str(up),
                           "--script", "s.py", "--dry-run"])
        out = json.loads(buf.getvalue())
        self.assertEqual(code, 0)
        pre = out["data"]["prewarm"]
        for f in ("-Mode=QueryTargets", "-IncludeAllTargets", "-DontIncludeParentAssembly", "-WaitMutex"):
            self.assertIn(f, pre)
        self.assertTrue(any(x.startswith("-Output=") and x.endswith("TargetInfo.json") for x in pre))
        self.assertEqual(out["data"]["timeout_s"], R.SETUP_TIMEOUT)

    def test_build_reports_guard_timeout_instead_of_hanging(self):
        class A:
            dry_run = False
            target = "editor"
            config = "Development"
        up = Path(self.t.name) / "P" / "P.uproject"
        with mock.patch.object(R, "prep", return_value=("5.7", self.t.name, str(up))), \
                mock.patch.object(R, "guarded", side_effect=G.GuardTimeout("CCGS_UBT_GUARD timeout after 1s")), \
                mock.patch.object(R, "run", side_effect=AssertionError("UBT started without the guard")):
            code, verdict, msg, data = R.cmd_build(A())
        self.assertEqual((code, verdict), (1, "TIMEOUT"))
        self.assertIn("CCGS_UBT_GUARD", msg)


if __name__ == "__main__":
    unittest.main()

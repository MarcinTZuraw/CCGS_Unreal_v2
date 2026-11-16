import io, json, unittest, urllib.error
from contextlib import redirect_stdout
from unittest import mock
import comfy


class FakeHttp:
    def __init__(self, history_seq, post=None, post_exc=None):
        self.calls, self.hist, self.post, self.post_exc = [], list(history_seq), post, post_exc

    def __call__(self, url, data=None, timeout=10):
        self.calls.append((url, data))
        if url.endswith("/prompt"):
            if self.post_exc:
                raise self.post_exc
            return self.post or {"prompt_id": "p1", "number": 0, "node_errors": {}}
        return self.hist.pop(0) if self.hist else {}


DONE = {"p1": {"status": {"status_str": "success", "completed": True},
               "outputs": {"19": {"audio": [{"filename": "sfx_00001_.mp3", "subfolder": "ccgs/audio", "type": "output"}]}}}}


class Hosts(unittest.TestCase):
    def test_local_hosts_ok(self):
        for h in ("127.0.0.1", "localhost", "::1", "[::1]"):
            comfy.base_url(h, 8000)

    def test_remote_refused(self):
        for h in ("192.168.1.5", "0.0.0.0", "example.com", "127.0.0.1.evil.com", ""):
            with self.assertRaises(comfy.Refused):
                comfy.base_url(h, 8000)

    def test_cli_refuses_remote_exit_2(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(comfy.main(["run", "stable_audio3_sfx", "--host", "10.0.0.2"]), 2)


class Run(unittest.TestCase):
    def test_ok_reports_outputs_and_set(self):
        http = FakeHttp([{}, DONE])
        code, d = comfy.run("stable_audio3_sfx", sets=['6.text="rain"', "11.seconds=2"], http=http, sleep=lambda s: None)
        self.assertEqual(code, 0)
        self.assertEqual(d["outputs"][0]["path"], "ccgs/audio/sfx_00001_.mp3")
        url, body = http.calls[0]
        self.assertEqual(url, "http://127.0.0.1:8000/prompt")
        self.assertEqual(body["prompt"]["6"]["inputs"]["text"], "rain")
        self.assertEqual(body["prompt"]["11"]["inputs"]["seconds"], 2)

    def test_unreachable_is_exit_3(self):
        http = FakeHttp([], post_exc=urllib.error.URLError("refused"))
        code, d = comfy.run("wan22_ti2v_5b", http=http)
        self.assertEqual((code, d["status"]), (3, "unreachable"))

    def test_node_errors_exit_1(self):
        http = FakeHttp([], post={"prompt_id": "p1", "node_errors": {"3": "bad"}})
        self.assertEqual(comfy.run("ace_step_15_music", http=http)[0], 1)

    def test_execution_error_exit_1(self):
        http = FakeHttp([{"p1": {"status": {"status_str": "error", "completed": False, "messages": []}, "outputs": {}}}])
        self.assertEqual(comfy.run("moge2_depth_normal", http=http, sleep=lambda s: None)[1]["status"], "error")

    def test_timeout(self):
        t = iter(range(0, 100, 10))
        code, d = comfy.run("moge2_depth_normal", http=FakeHttp([]), timeout=25, sleep=lambda s: None, clock=lambda: next(t))
        self.assertEqual((code, d["status"]), (1, "timeout"))

    def test_bad_set_and_missing_workflow(self):
        with self.assertRaises(ValueError):
            comfy.run("moge2_depth_normal", sets=["999.x=1"], http=FakeHttp([]))
        with self.assertRaises(FileNotFoundError):
            comfy.run("no_such_wf", http=FakeHttp([]))


class Workflows(unittest.TestCase):
    def test_all_workflows_wellformed_local_no_cloud(self):
        names = [w["name"] for w in comfy.list_workflows()]
        self.assertEqual(sorted(names), ["ace_step_15_music", "moge2_depth_normal", "stable_audio3_sfx", "wan22_ti2v_5b"])
        for n in names:
            meta, prompt = comfy.load_workflow(n)
            self.assertTrue(meta.get("licence") and meta.get("models") and meta.get("owner"), n)
            for k, node in prompt.items():
                ct = node["class_type"]
                self.assertNotRegex(ct.lower(), r"tripo|api|cloud|openai|gemini", n)
                for v in node["inputs"].values():
                    if isinstance(v, list):
                        self.assertIn(v[0], prompt, (n, k))

    def test_stable_audio_carries_registration_note(self):
        self.assertIn("rejestracji", comfy.load_workflow("stable_audio3_sfx")[0]["licence"])


if __name__ == "__main__":
    unittest.main()

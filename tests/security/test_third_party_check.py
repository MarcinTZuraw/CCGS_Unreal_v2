import os, sys, tempfile, unittest, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import third_party_check as t

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, "docs"))
    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)
    def inv(self, s):
        open(os.path.join(self.d, "docs", "THIRD_PARTY_INVENTORY.md"), "w", encoding="utf-8").write(s)
    def addon(self, n, lic):
        # Unreal layout: the merged checker scans Plugins/<name>/ and Source/ThirdParty/<name>/ (Godot addons/ is disabled)
        p = os.path.join(self.d, "Plugins", n); os.makedirs(p)
        if lic: open(os.path.join(p, "LICENSE.md"), "w").write("x")
    def test_no_plugins_ok(self):
        self.assertEqual(t.check(self.d), [])
    def test_ok(self):
        self.inv("| someplugin | 1 |"); self.addon("SomePlugin", True)
        self.assertEqual(t.check(self.d), [])
    def test_missing_license(self):
        self.inv("| someplugin |"); self.addon("SomePlugin", False)
        self.assertEqual(len(t.check(self.d)), 1)
    def test_missing_inventory_row(self):
        self.inv("| other |"); self.addon("foo", True)
        self.assertEqual(len(t.check(self.d)), 1)
    def test_repo_itself_ok(self):
        self.assertEqual(t.check(os.path.join(os.path.dirname(__file__), "..", "..")), [])

if __name__ == "__main__":
    unittest.main()

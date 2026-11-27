#!/usr/bin/env python3
"""tools/fx_import.py: copy-only import of manifest effect assets into a generated game project.

Fixture: a fake engine root, a fake kit and a game project in a temp dir; no asset library is touched.
Usage: python tools/test_fx_import.py
"""
import csv
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fx_import as W  # noqa: E402

SPEC = HERE.parent / ".claude" / "docs" / "genres" / "effects-events.yaml"
MANIFEST = HERE.parent / ".claude" / "docs" / "genres" / "effects-asset-manifest.csv"


def row(**kw):
    r = {c: "" for c in W.COLUMNS}
    r.update({"silnik": "5.7", "wtyczka": "TestPlugin", "tag_licencji": "cc0", "zrodlo_licencji": "test fixture",
              "cel": "tylko_projekt_gry"})
    r.update(kw)
    return r


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class Import(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.engine = self.tmp / "engine57"
        content = self.engine / "Engine" / "Plugins" / "TestPlugin" / "Content"
        (content / "FX").mkdir(parents=True)
        self.files = {}
        for name, data in (("metal_a.wav", b"RIFFa"), ("metal_b.wav", b"RIFFb"), ("shot.wav", b"RIFFs"),
                           ("unknown.wav", b"RIFFu"), ("plain.wav", b"RIFFp"), ("concrete.png", b"\x89PNG")):
            (content / name).write_bytes(data)
            self.files[name] = content / name
        for name in ("NS_Old.uasset", "NS_New.uasset"):
            (content / "FX" / name).write_bytes(b"\xc1\x83\x2a\x9e" + name.encode())
        self.kit = self.tmp / "kit"
        self.kit.mkdir()
        self.game = self.tmp / "games" / "Gra"
        (self.game / "Scripts").mkdir(parents=True)
        shutil.copy(SPEC, self.game / "Scripts" / "effects-events.yaml")
        self.uproject = self.game / "Gra.uproject"
        self.uproject.write_text(json.dumps({"EngineAssociation": "5.7"}), encoding="utf-8")
        p = "<UE_ROOT_5_7>/Engine/Plugins/TestPlugin/Content/"
        self.rows = [
            row(sciezka=p + "metal_a.wav", typ="sfx", slot="footstep.metal.sfx"),                       # 2 override
            row(sciezka=p + "metal_b.wav", typ="sfx", slot="footstep.metal.sfx"),                       # 3 alternative
            row(sciezka=p + "plain.wav", typ="sfx", slot="do_oceny.sfx"),                               # 4 do_oceny skipped
            row(sciezka=p + "shot.wav", typ="sfx", slot="do_oceny.sfx", zdarzenie="shot"),              # 5 explicit
            row(sciezka=p + "unknown.wav", typ="sfx", slot="pickup.sfx", tag_licencji="licencja_nieznana"),  # 6
            row(sciezka=p + "FX/NS_New.uasset", silnik="5.8", typ="vfx", slot="explosion.vfx"),         # 7 newer engine
            row(sciezka=p + "FX/NS_Old.uasset", typ="vfx", slot="explosion.vfx",
                tag_licencji="producent_1_1"),                                                          # 8 uasset copy
            row(sciezka=p + "concrete.png", typ="texture", slot="surface.concrete.material",
                powierzchnia="concrete"),                                                               # 9 surface
            row(sciezka="e:/assets/x.wav", typ="sfx", slot="footstep.wood.sfx"),                        # 10 refused
            row(sciezka="<UE_ROOT_5_9>/Engine/x.wav", typ="sfx", slot="footstep.wood.sfx"),             # 11 no root
            row(sciezka=p + "plain.wav", typ="sfx", slot="footstep.lava.sfx"),                          # 12 bad surface
            row(sciezka=p + "plain.wav", typ="sfx", slot="do_oceny.sfx", zdarzenie="footstep"),         # 13 no surface
        ]
        self.manifest = self.tmp / "manifest.csv"
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=W.COLUMNS)
        w.writeheader()
        w.writerows(self.rows)
        self.manifest.write_text(buf.getvalue(), encoding="utf-8")
        self.before = {n: (sha(p), p.stat().st_mtime_ns) for n, p in self.files.items()}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_import(self, **kw):
        return W.run(self.manifest, self.uproject, kit_root=self.kit, roots={"5.7": str(self.engine)}, **kw)

    def test_rules(self):
        code, rep = self.run_import()
        self.assertEqual(code, 0, rep)
        copied = {c["line"]: c for c in rep["copied"]}
        self.assertEqual(sorted(copied), [2, 3, 5, 8, 9])
        self.assertEqual([s["line"] for s in rep["skipped_do_oceny"]], [4, 13])
        skipped = {s["line"]: s["reason"] for s in rep["skipped"]}
        self.assertEqual(sorted(skipped), [6, 7, 10, 11, 12])
        self.assertIn("licencja_nieznana", skipped[6])
        self.assertIn("does not load in UE 5.7", skipped[7])
        self.assertIn("REFUSED", skipped[10])
        self.assertIn("UE_ROOT_5_9", skipped[11])
        self.assertEqual([a["line"] for a in rep["alternatives"]], [3])
        self.assertEqual(copied[8]["dest"].replace("\\", "/"), "Content/External/TestPlugin/FX/NS_Old.uasset")
        self.assertEqual(copied[9]["dest"].replace("\\", "/"), "SourceArt/External/surfaces/concrete/concrete.png")
        self.assertEqual(copied[2]["dest"].replace("\\", "/"), "SourceArt/External/sfx/metal_a.wav")
        self.assertEqual(rep["licences"], {"cc0": 4, "producent_1_1": 1})
        ov = {(r["Event"], r["Surface"]): r for r in json.loads((self.game / "Scripts" / "fx_overrides.json").read_text())["rows"]}
        self.assertEqual(ov[("footstep", "metal")]["Sound"], "/Game/External/Audio/metal_a.metal_a")
        self.assertEqual(ov[("shot", "None")]["Sound"], "/Game/External/Audio/shot.shot")
        self.assertEqual(ov[("explosion", "None")]["Niagara"], "/Game/External/TestPlugin/FX/NS_Old.NS_Old")
        self.assertEqual(ov[("explosion", "None")]["BurstCount"], 0)
        self.assertEqual(ov[("explosion", "None")]["Licence"], "producent_1_1")
        prov = list(csv.reader((self.game / "Provenance" / "fx_provenance.csv").read_text(encoding="utf-8").splitlines()))
        self.assertEqual(prov[0], W.PROV_HEADER)
        self.assertEqual(len(prov), 6)
        self.assertNotIn("licencja_nieznana", {p[2] for p in prov})
        self.assertTrue((self.game / "Saved" / "CCGS" / "fx_import_report.json").is_file())
        # copy only: sources untouched and still present
        self.assertEqual({n: (sha(p), p.stat().st_mtime_ns) for n, p in self.files.items()}, self.before)
        self.assertFalse((self.game / "SourceArt" / "External" / "sfx" / "unknown.wav").exists())

    def test_rerun_keeps_and_appends(self):
        self.run_import()
        dst = self.game / "SourceArt" / "External" / "sfx" / "shot.wav"
        dst.write_bytes(b"edited by the game team")
        code, rep = self.run_import()
        self.assertEqual(code, 0)
        self.assertEqual([k["line"] for k in rep["kept_existing"]], [5])
        self.assertEqual(dst.read_bytes(), b"edited by the game team")

    def test_dry_run_writes_nothing(self):
        code, rep = self.run_import(dry_run=True)
        self.assertEqual(code, 0)
        self.assertEqual(len(rep["copied"]), 5)
        self.assertFalse((self.game / "SourceArt").exists())
        self.assertFalse((self.game / "Scripts" / "fx_overrides.json").exists())
        self.assertFalse((self.game / "Provenance").exists())

    def test_refuses_kit_and_forbidden_paths(self):
        inner = self.kit / "Gra"
        inner.mkdir()
        (inner / "Gra.uproject").write_text("{}", encoding="utf-8")
        code, rep = W.run(self.manifest, inner / "Gra.uproject", kit_root=self.kit)
        self.assertEqual(code, 1)
        self.assertIn("inside the CCGS kit", rep["message"])
        code, rep = W.run(self.manifest, "e:/games/Gra/Gra.uproject", kit_root=self.kit)
        self.assertEqual(code, 1)
        self.assertIn("REFUSED", rep["message"])
        code, rep = W.run(self.manifest, self.game / "Scripts" / "effects-events.yaml", kit_root=self.kit)
        self.assertEqual(code, 2)

    def test_newer_package_allowed_in_newer_project(self):
        code, rep = self.run_import(engine="5.8", dry_run=True)
        self.assertIn(7, [c["line"] for c in rep["copied"]])

    def test_bad_manifest(self):
        self.manifest.write_text("a,b\n1,2\n", encoding="utf-8")
        code, rep = self.run_import()
        self.assertEqual(code, 2)
        self.assertIn("columns missing", rep["message"])

    @unittest.skipUnless(MANIFEST.is_file(), "catalog manifest not present")
    def test_catalog_manifest_dry_run(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("UE_ROOT")}
        with mock.patch.dict(os.environ, env, clear=True):
            code, rep = W.run(MANIFEST, self.uproject, kit_root=self.kit, roots={}, dry_run=True)
        self.assertEqual(code, 0, rep.get("message"))
        self.assertEqual(rep["copied"], [])  # no engine roots in the fixture -> nothing resolves
        self.assertGreater(len(rep["skipped_do_oceny"]) + len(rep["skipped"]), 0)


if __name__ == "__main__":
    unittest.main()

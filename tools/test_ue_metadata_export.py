#!/usr/bin/env python3
"""Fake-unreal contract only. NOT installed UE runtime evidence."""
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from test_mesh_metadata import PROFILE

HERE=Path(__file__).parent
MODULE=HERE/'ue_metadata_export.py'


class FakeObject:
    def __init__(self,path,**properties):
        self.path=path;self.properties=properties;self.reads=[]
    def get_name(self): return self.path.rsplit('.',1)[1]
    def get_path_name(self): return self.path
    def get_editor_property(self,key):
        self.reads.append(key)
        return self.properties[key]


class Static(FakeObject): pass
class Skeletal(FakeObject): pass


class FakeLibrary:
    def __init__(self,assets,listed=None):
        self.assets=assets;self.listed=list(assets) if listed is None else listed;self.calls=[]
    def list_assets(self,scope,recursive=True,include_folder=False):
        self.calls.append(('list',scope,recursive,include_folder))
        if isinstance(self.listed,Exception): raise self.listed
        return self.listed
    def load_asset(self,path):
        self.calls.append(('load',path))
        item=self.assets[path]
        if isinstance(item,Exception): raise item
        return item


def fake(assets,listed=None):
    lib=FakeLibrary(assets,listed)
    return SimpleNamespace(EditorAssetLibrary=lib,StaticMesh=Static,SkeletalMesh=Skeletal)


def static(name='SM_Cube'):
    path='/Game/CCGSTest/'+name+'.'+name
    slot=FakeObject('slot',material_interface=FakeObject('/Game/Mat/M_Test.M_Test'))
    return path,Static(path,static_materials=[slot])


class Preflight(unittest.TestCase):
    def test_exporter_exists(self): self.assertTrue(MODULE.is_file(),'exporter not implemented')


class AdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('ue_export_test',MODULE)
        cls.export=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.export)
        from mesh_metadata import check_metadata
        cls.check=staticmethod(check_metadata)

    def test_static_and_skeletal_documented_property_contract(self):
        path,item=static()
        skpath='/Game/CCGSTest/SK_Hero.SK_Hero'
        skeletal=Skeletal(skpath,materials=item.properties['static_materials'],
                          skeleton=FakeObject('/Game/Rig/SKEL_Hero.SKEL_Hero'))
        ue=fake({path:item,skpath:skeletal})
        out=self.export.build_report(ue)
        self.assertTrue(out['complete'])
        self.assertEqual((out['enumerated'],out['exported']),(2,2))
        self.assertEqual(self.check(out,PROFILE)[0],0)
        self.assertEqual(item.reads,['static_materials'])
        self.assertEqual(skeletal.reads,['materials','skeleton'])
        self.assertEqual(ue.EditorAssetLibrary.calls[0],('list','/Game/CCGSTest',True,False))

    def test_null_refs_are_known_missing_not_exporter_failure(self):
        path='/Game/CCGSTest/SK_Hero.SK_Hero'
        item=Skeletal(path,materials=[FakeObject('slot',material_interface=None)],skeleton=None)
        out=self.export.build_report(fake({path:item}))
        self.assertTrue(out['complete'])
        rc,assessment=self.check(out,PROFILE)
        self.assertEqual(rc,1)
        self.assertEqual(set(assessment['assets'][0]['violations']),{'missing_material','missing_skeleton'})

    def test_unknown_load_error_and_missing_property_cannot_pass(self):
        path,item=static()
        for bad in (FakeObject(path),None,RuntimeError('load failed'),Static(path)):
            with self.subTest(bad=bad):
                out=self.export.build_report(fake({path:bad}))
                self.assertFalse(out['complete'])
                self.assertEqual(out['exported'],0)
                self.assertEqual(self.check(out,PROFILE)[0],3)

    def test_scope_opt_in_boundary_no_outside_load(self):
        path,item=static();outside='/Game/CCGSTestNeighbor/SM_Other.SM_Other'
        ue=fake({path:item},[outside,path])
        out=self.export.build_report(ue)
        self.assertFalse(out['complete'])
        self.assertNotIn(('load',outside),ue.EditorAssetLibrary.calls)
        for scope in ('/Game','/Game/CCGSTestNeighbor','/Game/CCGSTest/../Live'):
            ue=fake({})
            with self.assertRaises(ValueError): self.export.build_report(ue,scope)
            self.assertEqual(ue.EditorAssetLibrary.calls,[])

    def test_duplicate_list_and_redirected_loaded_identity(self):
        path,item=static()
        for ue in (fake({path:item},[path,path]),
                   fake({path:Static('/Game/Live/SM_Cube.SM_Cube',static_materials=[])})):
            out=self.export.build_report(ue)
            self.assertFalse(out['complete'])
            self.assertEqual(self.check(out,PROFILE)[0],3)

    def test_empty_and_enumeration_failure_not_metadata_pass(self):
        for ue in (fake({}),fake({},RuntimeError('enumeration failed'))):
            out=self.export.build_report(ue)
            self.assertEqual(self.check(out,PROFILE)[0],3)

    def test_missing_inventory_api_is_structured_unknown(self):
        for ue in (SimpleNamespace(),SimpleNamespace(EditorAssetLibrary=SimpleNamespace())):
            with self.subTest(ue=ue):
                out=self.export.build_report(ue)
                self.assertFalse(out['complete'])
                self.assertEqual(self.check(out,PROFILE)[0],3)
                self.assertTrue(out['errors'])

    def test_export_only_new_explicit_json_file_no_overwrite(self):
        root=HERE.parent/'test-temp';root.mkdir(exist_ok=True)
        path,item=static()
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            dest=Path(tmp)/'report.json'
            out=self.export.export_metadata(dest,unreal_module=fake({path:item}))
            self.assertEqual(json.loads(dest.read_text()),out)
            self.assertEqual(self.check(out,PROFILE)[0],0)
            with self.assertRaises(FileExistsError):
                self.export.export_metadata(dest,unreal_module=fake({}))
            with self.assertRaises(ValueError):
                self.export.export_metadata(Path(tmp)/'asset.uasset',unreal_module=fake({}))


if __name__=='__main__': unittest.main(verbosity=2)

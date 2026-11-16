#!/usr/bin/env python3
"""Stage 1b pure contracts on newly authored metadata; no UE or private assets."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).parent
MODULE = HERE / 'mesh_metadata.py'
PROFILE = {
    'schema': 'ccgs.mesh-profile', 'version': 1, 'id': 'ccgs-test-epic-v1',
    'scope': '/Game/CCGSTest',
    'prefixes': {'StaticMesh': 'SM_', 'SkeletalMesh': 'SK_'},
    'materials': {'require_slot': True, 'require_assigned': True},
}


def mesh(kind='StaticMesh', name=None):
    name = name or ('SM_Cube' if kind == 'StaticMesh' else 'SK_Hero')
    data = {'path': '/Game/CCGSTest/'+name+'.'+name,
            'name': name, 'type': kind, 'material_slots': ['/Game/Mat/M_Test.M_Test']}
    if kind == 'SkeletalMesh':
        data['skeleton'] = '/Game/Rig/SKEL_Hero.SKEL_Hero'
    return data


def report(*assets):
    return {'schema': 'ccgs.mesh-metadata', 'version': 1, 'scope': '/Game/CCGSTest',
            'provenance': 'synthetic-contract', 'complete': True,
            'enumerated': len(assets), 'exported': len(assets),
            'assets': list(assets), 'errors': []}


class Preflight(unittest.TestCase):
    def test_rules_module_exists(self):
        self.assertTrue(MODULE.is_file(), 'metadata rule implementation missing')


class RulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('mesh_metadata_test', MODULE)
        cls.rules = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.rules)

    def test_good_static_and_skeletal_have_honest_counts(self):
        rc, out = self.rules.check_metadata(report(mesh(), mesh('SkeletalMesh')), PROFILE)
        self.assertEqual(rc, 0)
        self.assertEqual(out['verdict'], 'PASS')
        self.assertEqual(out['checked_assets'], 2)
        self.assertEqual(out['checked_rules'], 5)  # 2 static, 3 skeletal
        self.assertEqual(out['assessment'], 'supplied-metadata-only')

    def test_bad_name(self):
        rc, out = self.rules.check_metadata(report(mesh(name='Cube')), PROFILE)
        self.assertEqual(rc, 1)
        self.assertIn('naming', out['assets'][0]['violations'])

    def test_skeletal_null_skeleton(self):
        item=mesh('SkeletalMesh'); item['skeleton']=None
        rc,out=self.rules.check_metadata(report(item),PROFILE)
        self.assertEqual(rc,1)
        self.assertIn('missing_skeleton',out['assets'][0]['violations'])

    def test_static_never_requires_skeleton(self):
        self.assertEqual(self.rules.check_metadata(report(mesh()),PROFILE)[0],0)

    def test_missing_slot_and_null_slot(self):
        for slots in ([], [None], ['/Game/Mat/M_Test.M_Test',None]):
            item=mesh(); item['material_slots']=slots
            with self.subTest(slots=slots):
                rc,out=self.rules.check_metadata(report(item),PROFILE)
                self.assertEqual(rc,1)
                self.assertIn('missing_material',out['assets'][0]['violations'])

    def test_explicit_material_policy_can_allow_empty_or_null(self):
        for slots in ([],[None]):
            profile=copy.deepcopy(PROFILE)
            profile['materials']={'require_slot':False,'require_assigned':False}
            item=mesh(); item['material_slots']=slots
            self.assertEqual(self.rules.check_metadata(report(item),profile)[0],0)

    def test_profile_is_opt_in_and_not_universal(self):
        for profile in (None,{}, {'schema':'unknown'}):
            self.assertEqual(self.rules.check_metadata(report(mesh()),profile)[0],3)
        custom=copy.deepcopy(PROFILE);custom['prefixes']['StaticMesh']='Mesh_'
        self.assertEqual(self.rules.check_metadata(report(mesh(name='Mesh_Cube')),custom)[0],0)

    def test_missing_fields(self):
        for key in mesh('SkeletalMesh'):
            item=mesh('SkeletalMesh');del item[key]
            with self.subTest(key=key):
                self.assertEqual(self.rules.check_metadata(report(item),PROFILE)[0],3)
        for key in report(mesh()):
            data=report(mesh());del data[key]
            with self.subTest(root_key=key):
                self.assertEqual(self.rules.check_metadata(data,PROFILE)[0],3)

    def test_unknown_type_and_case_not_implicitly_supported(self):
        for kind in ('Texture2D','staticmesh','skeletalMesh','',None,3):
            item=mesh();item['type']=kind
            with self.subTest(kind=kind):
                self.assertEqual(self.rules.check_metadata(report(item),PROFILE)[0],3)
        self.assertEqual(self.rules.check_metadata(report(mesh(name='sm_Cube')),PROFILE)[0],1)

    def test_bad_types_and_references(self):
        for key,value in [('material_slots',None),('material_slots',[False]),('material_slots',['']),
                          ('name',42),('skeleton',False)]:
            item=mesh('SkeletalMesh');item[key]=value
            self.assertEqual(self.rules.check_metadata(report(item),PROFILE)[0],3)

    def test_zero_assets_incomplete_or_export_errors(self):
        self.assertEqual(self.rules.check_metadata(report(),PROFILE)[0],3)
        for field,value in [('complete',False),('errors',[{'path':'x','reason':'load failed'}])]:
            data=report(mesh());data[field]=value
            self.assertEqual(self.rules.check_metadata(data,PROFILE)[0],3)

    def test_counts_negative_bool_float_string_and_mismatch(self):
        for key in ('enumerated','exported'):
            for value in (-1,True,1.0,'1',None,0,2):
                data=report(mesh());data[key]=value
                with self.subTest(key=key,value=value):
                    self.assertEqual(self.rules.check_metadata(data,PROFILE)[0],3)

    def test_schema_versions_and_typed_complete(self):
        for key,value in [('version',True),('version',2),('schema','CCGS.mesh-metadata'),
                          ('complete',1),('provenance','verified-runtime')]:
            data=report(mesh());data[key]=value
            self.assertEqual(self.rules.check_metadata(data,PROFILE)[0],3)
        profile=copy.deepcopy(PROFILE);profile['version']=True
        self.assertEqual(self.rules.check_metadata(report(mesh()),profile)[0],3)

    def test_scope_identity_duplicates_and_sibling_path(self):
        for path in ('/Game/CCGSTestNeighbor/SM_Cube.SM_Cube','/Game/CCGSTest/../Live/SM_Cube.SM_Cube',
                     '/Game/CCGSTest/Other.Other'):
            item=mesh();item['path']=path
            self.assertEqual(self.rules.check_metadata(report(item),PROFILE)[0],3)
        self.assertEqual(self.rules.check_metadata(report(mesh(),mesh()),PROFILE)[0],3)

    def test_malformed_duplicate_json_and_nonfinite_values(self):
        for text in ('{','null','[]','{"schema":"x","schema":"y"}','{"x":NaN}'):
            with self.subTest(text=text):
                rc,_=self.rules.check_json(text,json.dumps(PROFILE))
                self.assertEqual(rc,3)

    def test_optional_gate_cli_metadata_not_log_quality(self):
        root=HERE.parent/'test-temp';root.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            data=Path(tmp)/'metadata.json';profile=Path(tmp)/'profile.json'
            data.write_text(json.dumps(report(mesh())))
            profile.write_text(json.dumps(PROFILE))
            command=[sys.executable,str(HERE/'ue_data_validation.py'),'check-metadata',
                     '--report',str(data),'--profile',str(profile)]
            proc=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            result=json.loads(proc.stdout)
            self.assertEqual(result['assessment'],'supplied-metadata-only')
            self.assertEqual(result['checked_assets'],1)


if __name__ == '__main__':
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Synthetic text files only; no real assets, receipts or legal grants."""
import csv
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOL=Path(__file__).with_name('asset_provenance.py')
HEADER=['path_prefix','source','licence','licence_ref','interactive_licence','notes','schema_version','tag','source_files','terms_ref','evidence_ref','terms_status','review_ref','commercial_use','interactive_evidence','commercial_evidence','reference']


class AssetTests(unittest.TestCase):
    def setUp(self):
        tmp=TOOL.parent.parent/'test-temp';tmp.mkdir(exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=tmp);self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        for name in ('project-terms.txt','creation.py','receipt.txt','review.txt','interactive.txt','commercial.txt'):
            self.wf('Evidence/'+name,'SYNTHETIC TEST DATA ONLY; NOT A LICENCE, RECEIPT OR GRANT\n')
    def case_sensitive(self):
        """A.uasset and a.uasset are two files only on a case-sensitive file system (not on default Windows/macOS)."""
        probe=self.root/'CaseProbe';probe.mkdir(exist_ok=True);(probe/'A').write_text('x',encoding='utf-8')
        return not (probe/'a').exists()
    def module(self):
        self.assertTrue(TOOL.exists(),'asset inventory checker not implemented')
        spec=importlib.util.spec_from_file_location('asset_under_test',TOOL)
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
    def wf(self,path,text='SYNTHETIC PLACEHOLDER; NOT AN ASSET\n'):
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8',newline='');return p
    def row(self,path='Content/A.uasset',**updates):
        row=dict(zip(HEADER,['']*len(HEADER)))
        row.update(path_prefix=path,source='SYNTHETIC from scratch',licence='own',interactive_licence='no',schema_version='2',tag='wlasny_PP',source_files='[]',terms_ref='Evidence/project-terms.txt',evidence_ref='Evidence/creation.py',terms_status='reviewed',review_ref='Evidence/review.txt',commercial_use='yes')
        row.update(updates);return row
    def producer(self,path='Content/A.uasset',**updates):
        return self.row(path,**dict(dict(source='SYNTHETIC producer',licence='CC0',licence_ref='Evidence/project-terms.txt',tag='producent_1_1',evidence_ref='Evidence/receipt.txt'),**updates))
    def manifest(self,rows=(),header=HEADER):
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=header);w.writeheader()
        for row in rows:w.writerow(row)
        return self.wf('docs/ASSET_PROVENANCE.csv',s.getvalue())
    def audit(self):return self.module().audit(self.root)
    def codes(self,out):return {e['code'] for e in out['issues']}
    def test_registered_own_has_technical_pass_not_legal_grant(self):
        self.wf('Content/A.uasset');self.manifest([self.row()]);rc,out=self.audit()
        self.assertEqual(rc,0,out);self.assertEqual(out['verdict'],'PASS')
        self.assertEqual(out['schema'],'ccgs.asset-provenance-audit');self.assertEqual(out['version'],1)
        self.assertFalse(out['commercial_release_authorized']);self.assertEqual(out['legal_verdict'],'NOT ASSESSED')
        self.assertEqual(out['coverage']['files'],1);self.assertEqual(out['coverage']['registered_files'],1)
        self.assertFalse(out['records'][0]['terms_verified']);self.assertFalse(out['records'][0]['unchanged_bytes_verified'])
        self.assertTrue(out['records'][0]['evidence']['terms_ref']['present'])
    def test_unregistered_asset_never_automatically_tagged(self):
        self.wf('Content/A.uasset');self.manifest();rc,out=self.audit()
        self.assertEqual(rc,1);self.assertIn('UNREGISTERED',self.codes(out))
        self.assertIsNone(out['assets'][0]['tag'])
    def test_missing_manifest_with_assets_is_not_assessed(self):
        self.wf('Content/A.uasset');self.assertEqual(self.audit()[0],3)
    def test_zero_scan_header_only_or_missing_manifest_is_not_assessed(self):
        self.assertEqual(self.audit()[0],3)
        self.manifest();self.assertEqual(self.audit()[0],3)
        (self.root/'Content').mkdir();(self.root/'SourceArt').mkdir();self.assertEqual(self.audit()[0],3)
    def test_all_extensions_hidden_and_extensionless_files_in_both_roots(self):
        names=['Content/A.uasset','Content/Map.umap','Content/A.uexp','Content/A.ubulk','Content/Mesh.fbx','Content/IMAGE.PNG','Content/.hidden','Content/README','Content/custom.xyz','SourceArt/mesh.blend','SourceArt/source.psd','SourceArt/voice.wav','SourceArt/photo.jpg','SourceArt/file.obj','SourceArt/data.json']
        for name in names:self.wf(name)
        self.manifest([self.row('Content/'),self.row('SourceArt/')]);rc,out=self.audit()
        self.assertEqual(rc,0,out);self.assertEqual(out['coverage']['files'],len(names))
        self.assertIn('.xyz',out['coverage']['extensions']);self.assertIn('(none)',out['coverage']['extensions'])
    def test_plugins_libraries_and_neighbour_roots_are_not_scanned(self):
        for name in ('Plugins/Kit/mesh.uasset','Source/ThirdParty/lib.obj','ContentOther/A.uasset'):self.wf(name)
        self.manifest();rc,out=self.audit();self.assertEqual(rc,3);self.assertEqual(out['coverage']['files'],0)
    def test_longest_component_prefix_and_exact_file_override(self):
        for name in ('Content/Foo/A.uasset','Content/Foobar/B.uasset'):self.wf(name)
        self.manifest([self.row('Content/'),self.producer('Content/Foo/'),self.row('Content/Foo/A.uasset')])
        rc,out=self.audit();self.assertEqual(rc,0,out)
        bypath={r['path']:r for r in out['assets']}
        self.assertEqual(bypath['Content/Foo/A.uasset']['record_prefix'],'Content/Foo/A.uasset')
        self.assertEqual(bypath['Content/Foobar/B.uasset']['record_prefix'],'Content/')
        self.manifest([self.row('Content/Foo/')]);self.assertEqual(self.audit()[0],1)
    def test_duplicate_manifest_paths_and_case_aliases_fail(self):
        self.wf('Content/A.uasset')
        for other in ('Content/A.uasset','Content/a.uasset'):
            self.manifest([self.row(),self.row(other)])
            rc,out=self.audit();self.assertEqual(rc,1);self.assertIn('DUPLICATE_PREFIX',self.codes(out))
    def test_inventory_case_collision_and_record_spelling_mismatch_fail(self):
        self.wf('Content/A.uasset');self.manifest([self.row('Content/a.uasset')]);self.assertEqual(self.audit()[0],1)
        if not self.case_sensitive():self.skipTest('case-insensitive file system: Content/a.uasset is the same file as Content/A.uasset')
        self.wf('Content/a.uasset');self.manifest([self.row('Content/')])
        rc,out=self.audit();self.assertEqual(rc,1);self.assertIn('INVENTORY_CASE_COLLISION',self.codes(out))
    def test_prefix_escape_drive_unc_ads_dot_and_noncanonical_forms(self):
        self.wf('Content/A.uasset')
        for bad in ('../escape','/Content/A.uasset','C:/x','Content/../A.uasset','Content/./A.uasset','Content//A.uasset','Content\\A.uasset','Content/A.uasset:stream','//server/share','Content/A.uasset ','Other/','Content/CON.uasset'):
            with self.subTest(path=bad):
                self.manifest([self.row(bad)]);self.assertEqual(self.audit()[0],1)
    def test_symlink_scope_file_directory_and_broken_links_not_followed(self):
        self.module()  # genuine RED when implementation absent
        outside=self.root/'outside';outside.mkdir();(outside/'secret.uasset').write_text('not to be read')
        (self.root/'Content').symlink_to(outside,target_is_directory=True)
        self.manifest([self.row('Content/')]);rc,out=self.audit()
        self.assertEqual(rc,1);self.assertIn('SYMLINK_NOT_ALLOWED',self.codes(out));self.assertEqual(out['coverage']['files'],0)
        (self.root/'Content').unlink();(self.root/'Content').mkdir()
        for name,target in [('file.uasset',outside/'secret.uasset'),('dir',outside),('broken.uasset',outside/'absent')]:
            link=self.root/'Content'/name;link.symlink_to(target,target_is_directory=target.is_dir())
        self.assertEqual(self.audit()[0],1)
    def test_manifest_and_evidence_symlink_escape_rejected(self):
        self.wf('Content/A.uasset');manifest=self.manifest([self.row()])
        target=self.wf('outside.csv',manifest.read_text());manifest.unlink();manifest.symlink_to(target)
        self.assertEqual(self.audit()[0],1)
        manifest.unlink();self.manifest([self.row()]);proof=self.root/'Evidence/creation.py';proof.unlink();proof.symlink_to(target)
        self.assertEqual(self.audit()[0],1)
    def test_local_evidence_missing_empty_directory_or_outside_fails(self):
        self.wf('Content/A.uasset')
        for ref in ('Evidence/absent','Evidence/','../outside','/absolute','https://example.invalid/receipt'):
            self.manifest([self.row(evidence_ref=ref)]);self.assertEqual(self.audit()[0],1)
        self.wf('Evidence/empty','');self.manifest([self.row(evidence_ref='Evidence/empty')]);self.assertEqual(self.audit()[0],1)
    def test_producer_license_reference_can_be_https_but_is_not_verified(self):
        self.wf('Content/A.uasset');self.manifest([self.producer(licence_ref='https://example.invalid/synthetic-license')])
        rc,out=self.audit();self.assertEqual(rc,0,out)
        self.assertIsNone(out['records'][0]['evidence']['licence_ref']['present'])
        self.assertEqual(out['records'][0]['evidence']['licence_ref']['kind'],'url-reference-not-fetched')
    def test_bad_url_schemes_or_credentials_fail(self):
        self.wf('Content/A.uasset')
        for ref in ('file:///outside','javascript:alert(1)','http://example.invalid','https://user:pass@example.invalid/x'):
            self.manifest([self.producer(licence_ref=ref)]);self.assertEqual(self.audit()[0],1)
    def test_nonown_missing_license_reference_terms_or_review_never_passes(self):
        self.wf('Content/A.uasset')
        for field in ('licence_ref','terms_ref','review_ref','evidence_ref'):
            self.manifest([self.producer(**{field:''})]);self.assertEqual(self.audit()[0],1)
        self.manifest([self.producer(terms_status='unreviewed')]);rc,out=self.audit()
        self.assertEqual(rc,1);self.assertTrue(out['records'][0]['evidence']['terms_ref']['present'])
        self.assertFalse(out['records'][0]['terms_verified'])
    def test_unknown_licence_source_or_tag_and_multiple_tags_fail(self):
        self.wf('Content/A.uasset')
        for change in ({'licence':''},{'licence':'Mystery-EULA'},{'source':'unknown'},
                {'tag':'licencja_nieznana'},{'tag':'wlasny_PP;producent_1_1'},{'tag':''},{'tag':'Wlasny_PP'}):
            self.manifest([self.row(**change)]);self.assertEqual(self.audit()[0],1)
    def test_own_producer_tag_consistency_and_reference_note(self):
        self.wf('Content/A.uasset');self.wf('Originals/source.obj')
        for row in (self.row(tag='producent_1_1'),self.row(source_files='["Originals/source.obj"]'),
                    self.row(reference='synthetic visual reference')):
            self.manifest([row]);self.assertEqual(self.audit()[0],1)
        self.manifest([self.row(reference='synthetic visual reference',notes='inspirowany: synthetic visual reference')])
        self.assertEqual(self.audit()[0],0)
    def test_derivative_requires_present_originals_not_self_or_unknown_list(self):
        self.wf('Content/A.uasset')
        for sources in ('[]','["Originals/missing.obj"]','["Content/A.uasset"]','["../outside"]','{}','null','[true]'):
            self.manifest([self.producer(tag='pochodny_od_producenta',source_files=sources)])
            self.assertEqual(self.audit()[0],1)
        self.wf('Originals/source.obj');self.wf('Originals/source.png')
        self.manifest([self.producer(tag='pochodny_od_producenta',source_files='["Originals/source.obj","Originals/source.png"]')])
        self.assertEqual(self.audit()[0],0)
    def test_original_source_symlink_and_duplicate_sources_fail(self):
        self.wf('Content/A.uasset');src=self.wf('Originals/A.obj');(src.parent/'link.obj').symlink_to(src)
        for sources in ('["Originals/link.obj"]','["Originals/A.obj","Originals/A.obj"]'):
            self.manifest([self.producer(tag='pochodny_od_producenta',source_files=sources)]);self.assertEqual(self.audit()[0],1)
    def test_daz_allowed_offline_with_per_file_assertions_and_evidence(self):
        self.wf('Content/A.uasset')
        row=self.producer(source='SYNTHETIC Daz store item (not real)',licence='Daz-Standard',interactive_licence='yes',interactive_evidence='Evidence/interactive.txt',commercial_evidence='Evidence/commercial.txt')
        self.manifest([row]);rc,out=self.audit();self.assertEqual(rc,0,out)
        self.assertFalse(out['commercial_release_authorized'])
    def test_daz_missing_interactive_commercial_evidence_or_blanket_prefix_fails(self):
        self.wf('Content/A.uasset')
        valid=self.producer(source='SYNTHETIC Daz',licence='Daz-Interactive',interactive_licence='yes',interactive_evidence='Evidence/interactive.txt',commercial_evidence='Evidence/commercial.txt')
        for change in ({'interactive_licence':'no'},{'interactive_evidence':''},{'commercial_use':'no'},
                       {'commercial_evidence':''},{'path_prefix':'Content/'},{'interactive_licence':'YES'}):
            self.manifest([{**valid,**change}]);self.assertEqual(self.audit()[0],1)
    def test_licence_daz_marker_cannot_bypass_source_test(self):
        self.wf('Content/A.uasset');self.manifest([self.producer(licence='Daz-Standard')]);self.assertEqual(self.audit()[0],1)
    def test_orphans_retained_reported_without_deleting_receipts_or_rows(self):
        self.wf('Content/A.uasset');manifest=self.manifest([self.row(),self.row('Content/deleted.uasset')]);before=manifest.read_bytes()
        rc,out=self.audit();self.assertEqual(rc,0,out);self.assertEqual(len(out['orphan_records']),1)
        self.assertEqual(manifest.read_bytes(),before);self.assertTrue((self.root/'Evidence/review.txt').is_file())
    def test_schema_header_duplicate_columns_version_blank_and_ragged_rows(self):
        self.wf('Content/A.uasset')
        for text in ('',','.join(HEADER[:6])+'\n',','.join(HEADER+['extra'])+'\n',','.join(HEADER+[HEADER[0]])+'\n',','.join(HEADER)+'\nx,y\n',','.join(HEADER)+'\n\n'):
            self.wf('docs/ASSET_PROVENANCE.csv',text);self.assertEqual(self.audit()[0],3)
        for version in ('1','true','2.0',''):
            self.manifest([self.row(schema_version=version)]);self.assertEqual(self.audit()[0],1)
    def test_csv_bom_crlf_double_bom_invalid_utf8_quotes(self):
        self.wf('Content/A.uasset');p=self.manifest([self.row()]);raw=p.read_bytes()
        p.write_bytes(b'\xef\xbb\xbf'+raw);self.assertEqual(self.audit()[0],0)
        p.write_bytes(b'\xef\xbb\xbf'*2+raw);self.assertEqual(self.audit()[0],3)
        p.write_bytes(b'\xff\xfeinvalid');self.assertEqual(self.audit()[0],3)
        p.write_text(','.join(HEADER)+'\n"unterminated');self.assertEqual(self.audit()[0],3)
    def test_incomplete_scan_not_assessed_instead_of_empty_pass(self):
        self.module();(self.root/'Content').mkdir();self.manifest()
        mod=self.module()
        with patch.object(mod.os,'scandir',side_effect=PermissionError('synthetic inaccessible')):
            rc,out=mod.audit(self.root)
        self.assertEqual(rc,3);self.assertFalse(out['coverage']['scan_complete'])
    def test_scope_not_directory_and_usage_errors(self):
        self.wf('Content','not a directory');self.manifest();self.assertEqual(self.audit()[0],1)
        self.assertEqual(self.module().audit(self.root/'missing')[0],2)
    def test_explicit_manifest_cannot_escape_root(self):
        self.wf('Content/A.uasset');self.manifest([self.row()])
        self.assertEqual(self.module().audit(self.root,'../manifest.csv')[0],1)
    def test_inaccessible_scope_cannot_look_absent_and_allow_other_scope_pass(self):
        self.wf('Content/hidden.uasset');self.wf('SourceArt/A.obj')
        self.manifest([self.row('Content/'),self.row('SourceArt/')]);mod=self.module()
        inaccessible=self.root/'Content';real_lstat=Path.lstat;real_exists=Path.exists
        def lstat(path,*args,**kwargs):
            if path==inaccessible:raise PermissionError('synthetic scope access denied')
            return real_lstat(path,*args,**kwargs)
        def exists(path,*args,**kwargs):
            return False if path==inaccessible else real_exists(path,*args,**kwargs)
        with patch.object(Path,'lstat',lstat),patch.object(Path,'exists',exists):
            try:rc,out=mod.audit(self.root)
            except PermissionError:self.fail('scope stat error escaped fail-closed report')
        self.assertEqual(rc,3,out)
        self.assertFalse(out['coverage']['scan_complete'])
    def test_nul_manifest_is_not_accepted_as_valid_notes(self):
        self.wf('Content/A.uasset');self.manifest([self.row(notes='hidden\x00metadata')])
        self.assertEqual(self.audit()[0],3)
    def test_root_resolution_failure_is_not_traceback_or_pass(self):
        mod=self.module()
        with patch.object(Path,'resolve',side_effect=RuntimeError('synthetic root loop')):
            try:rc,out=mod.audit(self.root)
            except RuntimeError:self.fail('root resolution failure escaped fail-closed report')
        self.assertEqual(rc,3,out)

    def test_child_or_evidence_resolution_failure_is_not_traceback_or_pass(self):
        self.wf('Content/A.uasset');self.manifest([self.row()]);mod=self.module()
        real_resolve=Path.resolve
        for target in (self.root/'Content/A.uasset',self.root/'Evidence/creation.py'):
            def resolve(path,*args,**kwargs):
                if path==target:raise RuntimeError('synthetic canonical resolution error')
                return real_resolve(path,*args,**kwargs)
            with self.subTest(target=target),patch.object(Path,'resolve',resolve):
                try:rc,out=mod.audit(self.root)
                except RuntimeError:self.fail('canonical child/reference error escaped fail-closed report')
                self.assertEqual(rc,3,out)

    def test_i1_missing_empty_corrupt_manifest_preserves_inventory_not_unregistered(self):
        self.wf('Content/A.uasset')
        for raw in (None,b'',b'not,the,required,header\n',(','.join(HEADER)+'\nx,y\n').encode(),b'\xff',b'\x00'):
            with self.subTest(raw=raw):
                p=self.root/'docs/ASSET_PROVENANCE.csv'
                if raw is None:
                    if p.exists():p.unlink()
                else:p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
                rc,out=self.audit()
                self.assertEqual(rc,3,out);self.assertEqual(out['verdict'],'NOT ASSESSED')
                self.assertEqual(out['coverage']['files'],1)
                self.assertEqual(out['coverage']['registered_files'],0)
                self.assertNotIn('UNREGISTERED',self.codes(out))
                self.assertEqual(out['assets'][0]['status'],'NOT ASSESSED')
                self.assertEqual(out['manifest_assessment']['status'],'NOT ASSESSED')
                self.assertEqual(out['records'],[])
    def test_i1_manifest_unavailable_overrides_inventory_diagnostics(self):
        if not self.case_sensitive():self.skipTest('case-insensitive file system: an inventory case collision cannot be created')
        self.wf('Content/A.uasset');self.wf('Content/a.uasset')
        rc,out=self.audit()
        self.assertEqual(rc,3,out);self.assertIn('INVENTORY_CASE_COLLISION',self.codes(out))
        self.manifest()
        self.assertEqual(self.audit()[0],1)  # known violations with assessable register
    def test_i1_manifest_permission_error_is_not_unregistered_violation(self):
        self.wf('Content/A.uasset');target=self.manifest([self.row()]);real=Path.read_text
        def read(path,*args,**kwargs):
            if path==target:raise PermissionError('synthetic unavailable manifest')
            return real(path,*args,**kwargs)
        with patch.object(Path,'read_text',read):rc,out=self.audit()
        self.assertEqual(rc,3,out);self.assertNotIn('UNREGISTERED',self.codes(out))
    def test_i1_structural_validation_is_atomic_not_partial_records(self):
        self.wf('Content/A.uasset');p=self.manifest([self.row(tag='unknown')])
        p.write_text(p.read_text()+'ragged\n')
        rc,out=self.audit()
        self.assertEqual(rc,3,out);self.assertEqual(out['records'],[])
        self.assertNotIn('INVALID_TAG',self.codes(out));self.assertNotIn('UNREGISTERED',self.codes(out))
    def test_i1_malformed_url_is_record_violation_not_structural_manifest_error(self):
        self.wf('Content/A.uasset');self.manifest([self.producer(licence_ref='https://[')])
        rc,out=self.audit()
        self.assertEqual(rc,1,out);self.assertEqual(len(out['records']),1)
        self.assertFalse(out['records'][0]['valid'])
        self.assertEqual(out['manifest_assessment']['status'],'AVAILABLE')
        self.assertIn('INVALID_REFERENCE',self.codes(out))

    def test_i2_real_hardlink_original_is_not_distinct_source(self):
        asset=self.wf('Content/A.uasset');original=self.root/'Originals/A.obj'
        original.parent.mkdir();os.link(asset,original)
        self.assertTrue(os.path.samefile(asset,original))
        self.manifest([self.producer(tag='pochodny_od_producenta',source_files='["Originals/A.obj"]')])
        rc,out=self.audit()
        self.assertEqual(rc,1,out);self.assertIn('SELF_SOURCE',self.codes(out))
        self.assertFalse(out['records'][0]['valid']);self.assertEqual(out['coverage']['registered_files'],0)
    def test_i2_hardlink_or_literal_asset_is_not_documentary_evidence(self):
        asset=self.wf('Content/A.uasset');alias=self.root/'Evidence/asset-alias.txt';os.link(asset,alias)
        for field in ('evidence_ref','terms_ref','review_ref','licence_ref','interactive_evidence','commercial_evidence'):
            for ref in ('Content/A.uasset','Evidence/asset-alias.txt'):
                with self.subTest(field=field,ref=ref):
                    self.manifest([self.producer(**{field:ref})]);rc,out=self.audit()
                    self.assertEqual(rc,1,out);self.assertIn('SELF_EVIDENCE',self.codes(out))
                    self.assertFalse(out['records'][0]['valid'])
    def test_i2_identity_check_unavailable_is_not_pass(self):
        self.wf('Content/A.uasset');self.wf('Originals/A.obj')
        self.manifest([self.producer(tag='pochodny_od_producenta',source_files='["Originals/A.obj"]')])
        with patch.object(Path,'samefile',side_effect=PermissionError('synthetic identity denied')):
            rc,out=self.audit()
        self.assertEqual(rc,3,out);self.assertTrue(out['unassessed'])
        self.assertFalse(out['records'][0]['valid']);self.assertEqual(out['coverage']['registered_files'],0)
    def test_i2_equal_bytes_independent_files_are_not_file_aliases(self):
        asset=self.wf('Content/A.uasset');original=self.wf('Originals/A.obj')
        self.assertFalse(os.path.samefile(asset,original))  # wf gives identical text
        self.manifest([self.producer(tag='pochodny_od_producenta',source_files='["Originals/A.obj"]')])
        self.assertEqual(self.audit()[0],0)
    def test_m1_self_source_invalidates_shared_record_and_all_selected_assets(self):
        self.wf('Content/A.uasset');self.wf('Content/B.uasset')
        self.manifest([self.producer('Content/',tag='pochodny_od_producenta',source_files='["Content/B.uasset"]')])
        rc,out=self.audit()
        self.assertEqual(rc,1,out);self.assertIn('SELF_SOURCE',self.codes(out))
        self.assertFalse(out['records'][0]['valid'])
        self.assertTrue(all(a['status']=='RECORD_INVALID' for a in out['assets']))
        self.assertEqual(out['coverage']['registered_files'],0)
    def test_m1_case_mismatch_issue_invalidates_record(self):
        self.wf('Content/A.uasset');self.manifest([self.row('Content/a.uasset')])
        rc,out=self.audit()
        self.assertEqual(rc,1,out);self.assertIn('CASE_MISMATCH',self.codes(out))
        self.assertFalse(out['records'][0]['valid'])

    def test_m2_unrelated_producer_substrings_do_not_infer_daz(self):
        self.wf('Content/A.uasset')
        for source in ('SYNTHETIC Dazzle Studio independent creation','SYNTHETIC Rodaz independent creation','studio://catalog/daz-reference'):
            with self.subTest(source=source):
                self.manifest([self.row(source=source)]);rc,out=self.audit()
                self.assertEqual(rc,0,out)
                self.assertEqual(out['records'][0].get('provenance_provider'),'unspecified')
    def test_m2_explicit_daz_scheme_and_exact_licence_require_per_asset_evidence(self):
        self.wf('Content/A.uasset')
        for source,licence in (('daz://store/synthetic-item','CC0'),('DAZ://synthetic-item','custom'),('SYNTHETIC producer','Daz-Standard')):
            with self.subTest(source=source,licence=licence):
                row=self.producer(source=source,licence=licence)
                self.manifest([row]);rc,out=self.audit()
                self.assertEqual(rc,1,out);self.assertIn('DAZ_INTERACTIVE_MISSING',self.codes(out))
                row.update(interactive_licence='yes',interactive_evidence='Evidence/interactive.txt',commercial_evidence='Evidence/commercial.txt')
                self.manifest([row]);rc,out=self.audit()
                self.assertEqual(rc,0,out)
                self.assertEqual(out['records'][0].get('provenance_provider'),'daz')
                self.manifest([{**row,'path_prefix':'Content/'}]);self.assertEqual(self.audit()[0],1)
    def test_m2_malformed_explicit_daz_scheme_is_not_silently_generic(self):
        self.wf('Content/A.uasset')
        for source in ('daz://','daz:item','daz:/item','daz://two words'):
            with self.subTest(source=source):
                self.manifest([self.producer(source=source,interactive_licence='yes',interactive_evidence='Evidence/interactive.txt',commercial_evidence='Evidence/commercial.txt')])
                rc,out=self.audit()
                self.assertEqual(rc,1,out);self.assertIn('INVALID_PROVENANCE',self.codes(out))

    def cli(self):
        p=subprocess.run([sys.executable,str(TOOL),'--root',str(self.root)],capture_output=True,text=True)
        self.assertEqual(p.stderr,'')
        return p.returncode,json.loads(p.stdout)
    def test_i3_cli_padded_or_malformed_daz_namespace_never_passes(self):
        self.wf('Content/A.uasset')
        sources=(' daz://item','\tdaz://item','daz://item ','daz://item\t',' \tDaZ://item \t','daz ://item','DaZ\t://item','\u00a0daz://item\u00a0')
        for source in sources:
            for licence in ('custom','CC0'):
                with self.subTest(source=source,licence=licence):
                    self.manifest([self.producer(source=source,licence=licence)])
                    rc,out=self.cli()
                    self.assertEqual(rc,1,out)
                    self.assertEqual(out['records'][0]['source'],source.strip())
                    self.assertEqual(out['records'][0]['provenance_provider'],'daz')
                    self.assertIn('DAZ_INTERACTIVE_MISSING',self.codes(out))
                    self.assertFalse(out['records'][0]['valid'])
                    self.assertEqual(out['coverage']['registered_files'],0)
    def test_i3_cli_canonical_mixed_case_provider_requires_real_declared_proofs(self):
        self.wf('Content/A.uasset')
        for source in ('daz://item','DaZ://item'):
            with self.subTest(source=source):
                row=self.producer(source=source,licence='custom')
                self.manifest([row]);rc,out=self.cli()
                self.assertEqual(rc,1,out);self.assertEqual(out['records'][0]['provenance_provider'],'daz')
                row.update(interactive_licence='yes',interactive_evidence='Evidence/interactive.txt',commercial_evidence='Evidence/commercial.txt')
                self.manifest([row]);rc,out=self.cli()
                self.assertEqual(rc,0,out)
                self.assertEqual(out['records'][0]['source'],source)
                self.assertEqual(out['records'][0]['provenance_provider'],'daz')
                self.assertFalse(out['commercial_release_authorized'])
    def test_i3_cli_identity_padding_is_rejected_with_consistent_canonical_report(self):
        self.wf('Content/A.uasset')
        fields={'source':'source','licence':'licence','tag':'tag','terms_status':'terms_review_assertion','commercial_use':'commercial_use_assertion','interactive_licence':'interactive_licence_assertion','schema_version':'manifest_schema_version'}
        for field,reported in fields.items():
            for padding in (' ','\t'):
                with self.subTest(field=field,padding=padding):
                    row=self.row();canonical=row[field];row[field]=padding+canonical+padding
                    self.manifest([row]);rc,out=self.cli()
                    self.assertEqual(rc,1,out)
                    self.assertIn('IDENTITY_WHITESPACE',self.codes(out))
                    self.assertEqual(out['records'][0].get(reported),canonical)
                    self.assertFalse(out['records'][0]['valid'])
    def test_i3_cli_boundary_names_are_not_heuristic_provider_matches(self):
        self.wf('Content/A.uasset')
        for source in ('SYNTHETIC Dazzle Studio','SYNTHETIC Rodaz','dazzle://item','daz-studio://item','studio://catalog/daz/item'):
            with self.subTest(source=source):
                self.manifest([self.row(source=source)]);rc,out=self.cli()
                self.assertEqual(rc,0,out)
                self.assertEqual(out['records'][0]['provenance_provider'],'unspecified')
                self.assertFalse(any(c.startswith('DAZ_') for c in self.codes(out)))
    def test_i3_cli_padding_is_not_silently_accepted_with_complete_daz_proofs(self):
        self.wf('Content/A.uasset')
        self.manifest([self.producer(source=' daz://item ',licence='custom',interactive_licence='yes',interactive_evidence='Evidence/interactive.txt',commercial_evidence='Evidence/commercial.txt')])
        rc,out=self.cli()
        self.assertEqual(rc,1,out);self.assertIn('IDENTITY_WHITESPACE',self.codes(out))
        self.assertEqual(out['records'][0]['source'],'daz://item')
        self.assertEqual(out['records'][0]['provenance_provider'],'daz')
        self.assertEqual(out['coverage']['registered_files'],0)

    def test_explicit_blank_root_never_scans_inherited_cwd(self):
        self.wf('Content/A.uasset');self.manifest([self.row()])
        for value in ('','  '):
            with self.subTest(value=value):
                p=subprocess.run([sys.executable,str(TOOL),'--root',value],cwd=self.root,capture_output=True,text=True)
                self.assertEqual(p.returncode,2,p.stdout)
                self.assertEqual(json.loads(p.stdout)['coverage']['files'],0)

    def test_cli_json_real_files_only_with_explicit_root(self):
        self.module();self.wf('Content/A.uasset');self.manifest([self.row()])
        p=subprocess.run([sys.executable,str(TOOL),'--root',str(self.root)],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['coverage']['files'],1)
        p=subprocess.run([sys.executable,str(TOOL)],capture_output=True,text=True);self.assertEqual(p.returncode,2)


if __name__=='__main__':unittest.main(verbosity=2)

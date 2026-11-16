#!/usr/bin/env python3
"""Read-only scoped file/provenance/evidence audit, NOT a legal licence verdict.

All regular files under explicitly selected Content/ and SourceArt/, all suffixes.
No asset parsing/import, remote URL fetch, store login, write, delete or auto-tag.
0 technical conformance | 1 violation | 2 usage | 3 incomplete/empty inventory.
"""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from urllib.parse import urlsplit

HEADER=('path_prefix','source','licence','licence_ref','interactive_licence','notes',
        'schema_version','tag','source_files','terms_ref','evidence_ref','terms_status',
        'review_ref','commercial_use','interactive_evidence','commercial_evidence','reference')
TAGS={'producent_1_1','pochodny_od_producenta','wlasny_PP','licencja_nieznana'}
# Identifiers only; NONE is a grant/interpretation of actual licence terms.
LICENCES={'own','CC0','CC-BY-4.0','MIT','Apache-2.0','BSD-3-Clause',
          'Fab-Standard','Daz-Standard','Daz-Interactive','custom'}
SCOPES=('Content','SourceArt')


class PolicyError(ValueError):
    def __init__(self,code,message):super().__init__(message);self.code=code


def folded(value):
    return unicodedata.normalize('NFC',value).casefold()


def relative(value,*,prefix=False):
    if not isinstance(value,str) or not value or value!=value.strip() or '\\' in value:
        raise PolicyError('INVALID_PATH','nonempty canonical slash-relative path required')
    body=value[:-1] if prefix and value.endswith('/') else value
    parts=body.split('/')
    if any(p in ('','.','..') or re.search(r'[\x00-\x1f\x7f:<>"|?*]',p)
           or p.endswith(('.', ' ')) or re.fullmatch(r'(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',p,re.I)
           for p in parts):
        raise PolicyError('INVALID_PATH','unsafe/nonportable path component')
    if prefix and (parts[0] not in SCOPES or (len(parts)==1 and not value.endswith('/'))):
        raise PolicyError('INVALID_PREFIX','prefix must name Content/ or SourceArt/ scope')
    return value


def local(root,ref):
    relative(ref)
    path=root
    for part in ref.split('/'):
        path=path/part
        if path.is_symlink() or (hasattr(path,'is_junction') and path.is_junction()):
            raise PolicyError('SYMLINK_NOT_ALLOWED','symlink/junction reference is not followed')
    try:resolved=path.resolve()
    except RuntimeError as exc:raise OSError('canonical reference resolution unavailable') from exc
    if not resolved.is_relative_to(root):
        raise PolicyError('PATH_ESCAPE','canonical reference escapes selected root')
    return resolved


def evidence(root,ref,*,url=False):
    if url and isinstance(ref,str) and ref.startswith('https://'):
        try:parsed=urlsplit(ref)
        except ValueError as exc:raise PolicyError('INVALID_REFERENCE','malformed HTTPS reference') from exc
        if not parsed.hostname or parsed.username or parsed.password or any(c.isspace() for c in ref) or '\\' in ref:
            raise PolicyError('INVALID_REFERENCE','unsafe/credentialed URL reference')
        return {'reference':ref,'kind':'url-reference-not-fetched','present':None}
    path=local(root,ref)
    info=path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size==0:
        raise PolicyError('EVIDENCE_MISSING','evidence must be a nonempty regular local file')
    return {'reference':ref,'kind':'local-file','present':True}


def _record(root,row,number,issue,unassessed):
    # One scalar identity boundary for validation, provider rules and reporting.
    # Padding is rejected, never silently repaired into an accepted declaration.
    row=dict(row)
    identities=('source','licence','tag','schema_version','interactive_licence','terms_status','commercial_use')
    padded=[field for field in identities if row[field]!=row[field].strip()]
    for field in identities:row[field]=row[field].strip()
    record={'row':number,'path_prefix':row['path_prefix'],'tag':row['tag'],
            'source':row['source'],'licence':row['licence'],'terms_review_assertion':row['terms_status'],
            'commercial_use_assertion':row['commercial_use'],
            'interactive_licence_assertion':row['interactive_licence'],
            'manifest_schema_version':row['schema_version'],'terms_verified':False,
            'unchanged_bytes_verified':False,'evidence':{},'valid':True,
            'matchable':False,'source_files':[],'matched_files':0,'covered_files':0}
    def bad(code,message):
        record['valid']=False;issue(code,message,row['path_prefix'],number)
    for field in padded:
        bad('IDENTITY_WHITESPACE',field+': surrounding whitespace rejected; canonical value used for diagnostics only')
    try:
        relative(row['path_prefix'],prefix=True);record['matchable']=True
    except PolicyError as exc:bad(exc.code,str(exc))
    if row['schema_version']!='2':bad('SCHEMA_VERSION','record schema_version must be 2')
    if row['tag'] not in TAGS:bad('INVALID_TAG','exactly one known tag required')
    if row['tag']=='licencja_nieznana':bad('UNKNOWN_LICENCE','unknown licence cannot meet commercial project policy')
    if row['licence'] not in LICENCES:bad('UNKNOWN_LICENCE','missing/unsupported licence identifier; use reviewed custom only with real evidence')
    if not row['source'] or row['source'].casefold() in {'unknown','?','tbd','nieznane','licencja_nieznana'}:
        bad('SOURCE_MISSING','identified provenance/source required')
    if row['interactive_licence'] not in {'yes','no'}:bad('INVALID_INTERACTIVE','interactive_licence must be yes/no')
    if row['terms_status']!='reviewed':bad('TERMS_UNREVIEWED','recorded review assertion required; checker does not verify legal terms')
    if row['commercial_use']!='yes':bad('COMMERCIAL_ASSERTION_MISSING','explicit commercial-use assertion required; not a legal grant')
    def proof(field,allow_url=False):
        try:record['evidence'][field]=evidence(root,row[field],url=allow_url)
        except (PolicyError,FileNotFoundError,NotADirectoryError) as exc:
            record['evidence'][field]={'reference':row[field],'present':False,'kind':'unavailable'}
            bad(exc.code if isinstance(exc,PolicyError) else 'EVIDENCE_MISSING',field+': '+str(exc))
        except OSError as exc:
            record['valid']=False;unassessed.append(field+': '+str(exc))
            record['evidence'][field]={'reference':row[field],'present':None,'kind':'unavailable'}
    for field in ('terms_ref','evidence_ref','review_ref'):proof(field)
    if row['licence']!='own' or row['licence_ref']:proof('licence_ref',True)
    try:
        sources=json.loads(row['source_files'])
        if not isinstance(sources,list) or any(not isinstance(p,str) for p in sources):
            raise ValueError('source_files must be an explicit JSON array of relative filenames')
        if len({folded(p) for p in sources})!=len(sources):raise ValueError('duplicate original source references')
        for index,ref in enumerate(sources):
            try:
                info=evidence(root,ref);record['evidence']['source_files['+str(index)+']']=info
                record['source_files'].append(ref)
            except (PolicyError,FileNotFoundError,NotADirectoryError) as exc:
                bad(exc.code if isinstance(exc,PolicyError) else 'ORIGINAL_MISSING','original source: '+str(exc))
        if row['tag']=='pochodny_od_producenta' and not sources:
            bad('ORIGINAL_MISSING','derivative requires declared existing original files')
        if row['tag']=='wlasny_PP' and sources:bad('OWN_WITH_PRODUCER_FILES','from-scratch tag cannot declare producer original files')
    except (ValueError,TypeError) as exc:bad('INVALID_SOURCES',str(exc))
    except OSError as exc:
        record['valid']=False;unassessed.append('original source unavailable: '+str(exc))
    if row['tag']=='wlasny_PP' and row['licence']!='own':bad('TAG_LICENCE_MISMATCH','from-scratch project tag requires own declaration')
    if row['tag'] in {'producent_1_1','pochodny_od_producenta'} and row['licence']=='own':
        bad('TAG_LICENCE_MISMATCH','producer-derived files retain producer terms, never own by modification')
    if row['tag']=='wlasny_PP' and row['reference'] and 'inspirowany: '+row['reference'] not in row['notes']:
        bad('REFERENCE_NOTE_MISSING','reference used requires inspirowany: <reference> note')
    # Explicit provider scheme / exact licence IDs, never a substring of a
    # person's/studio's name. This is a declaration, not provider authentication.
    daz_source=bool(re.match(r'daz\s*:',row['source'],re.I))
    if daz_source and not re.fullmatch(r'daz://[^\s]+',row['source'],re.I):
        bad('INVALID_PROVENANCE','Daz provider source must use daz://<item-id> without whitespace')
    daz=daz_source or row['licence'] in {'Daz-Standard','Daz-Interactive'}
    record['provenance_provider']='daz' if daz else 'unspecified'
    if daz:
        if row['path_prefix'].endswith('/'):bad('DAZ_PER_ASSET_REQUIRED','Daz assertions/evidence must be per exact file, not a directory grant')
        if row['interactive_licence']!='yes':bad('DAZ_INTERACTIVE_MISSING','CCGS Daz policy requires per-asset Interactive Licence assertion')
        for field in ('interactive_evidence','commercial_evidence'):proof(field)
    elif row['interactive_evidence'] or row['commercial_evidence']:
        for field in ('interactive_evidence','commercial_evidence'):
            if row[field]:proof(field)
    return record


def _distinct_evidence(root,asset,record,issue,unassessed):
    """File identity only, not a byte/hash or provenance-authenticity check."""
    for field,proof in record['evidence'].items():
        if proof.get('kind')!='local-file' or proof.get('present') is not True:continue
        code='SELF_SOURCE' if field.startswith('source_files[') else 'SELF_EVIDENCE'
        try:
            audited=local(root,asset)
            documentary=local(root,proof['reference'])
            if audited.samefile(documentary):
                record['valid']=False
                issue(code,field+': audited asset and documentary/original reference are the same physical file',asset,record['row'])
        except PolicyError as exc:
            record['valid']=False;issue(exc.code,str(exc),asset,record['row'])
        except OSError as exc:
            record['valid']=False
            unassessed.append(asset+' '+field+': file identity unavailable: '+str(exc))


def _matches(path,prefix):
    return path.startswith(prefix) if prefix.endswith('/') else path==prefix


def audit(root,manifest=None):
    out={'schema':'ccgs.asset-provenance-audit','version':1,'verdict':'NOT ASSESSED',
         'assessment_scope':'inventory-and-evidence-presence-only','legal_verdict':'NOT ASSESSED',
         'commercial_release_authorized':False,'assets':[],'records':[],'orphan_records':[],
         'issues':[],'unassessed':[],
         'manifest_assessment':{'status':'NOT ASSESSED','reason':'not read'},
         'coverage':{'scope_directories':list(SCOPES),'extension_policy':'all regular files, no exclusions',
                     'extensions':{},'files':0,'registered_files':0,'scan_complete':True}}
    def issue(code,message,path=None,row=None):
        out['issues'].append({'code':code,'message':message,'path':path,'row':row})
    if isinstance(root,str) and not root.strip():
        out['reason']='--root must explicitly select a nonblank project directory';return 2,out
    try:
        root=Path(root).resolve()
        if not root.is_dir():
            out['reason']='--root must select an existing project directory';return 2,out
        out['root']=str(root)
    except (OSError,RuntimeError) as exc:
        out['reason']='root unavailable: '+str(exc);return 3,out
    files=[];names={};visited=set()
    def walk(path):
        rel=path.relative_to(root).as_posix()
        try:
            if path.is_symlink() or (hasattr(path,'is_junction') and path.is_junction()):
                raise PolicyError('SYMLINK_NOT_ALLOWED','symlink/junction is not followed')
            resolved=path.resolve()
            if not resolved.is_relative_to(root):raise PolicyError('PATH_ESCAPE','canonical inventory escapes root')
            relative(rel)
            info=path.lstat()
            key=folded(rel)
            if key in names and names[key]!=rel:issue('INVENTORY_CASE_COLLISION','case/normalization alias',rel)
            names[key]=rel
            if stat.S_ISDIR(info.st_mode):
                if resolved in visited:raise PolicyError('DIRECTORY_ALIAS','duplicate/cyclic canonical directory')
                visited.add(resolved)
                with os.scandir(path) as entries:
                    children=sorted((Path(e.path) for e in entries),key=lambda p:p.name)
                for child in children:walk(child)
            elif stat.S_ISREG(info.st_mode):
                files.append(rel)
                ext=path.suffix.casefold() or '(none)'
                out['coverage']['extensions'][ext]=out['coverage']['extensions'].get(ext,0)+1
            else:issue('UNSUPPORTED_FILE_KIND','not a regular file or directory',rel)
        except PolicyError as exc:
            out['coverage']['scan_complete']=False;issue(exc.code,str(exc),rel)
        except (OSError,RuntimeError) as exc:
            out['coverage']['scan_complete']=False;out['unassessed'].append(rel+': '+str(exc))
    for scope in SCOPES:
        base=root/scope
        try:
            # exists()/is_dir() can hide or propagate inaccessible scope errors;
            # only an actual missing lstat is an empty/nonexistent scope.
            info=base.lstat()
            if stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode):walk(base)
            else:issue('SCOPE_NOT_DIRECTORY','scope is not a directory',scope)
        except FileNotFoundError:continue
        except (OSError,RuntimeError) as exc:
            out['coverage']['scan_complete']=False;out['unassessed'].append(scope+': '+str(exc))
    files.sort();out['coverage']['files']=len(files)
    # Parse the entire structure before assessing any declarations. A missing or
    # corrupt register is unavailable evidence, not proof files are unregistered.
    values_rows=None
    manifest_rejected=False
    try:
        manifest_path=local(root,str(manifest) if manifest is not None else 'docs/ASSET_PROVENANCE.csv')
        out['manifest']=str(manifest_path)
        text=manifest_path.read_text(encoding='utf-8').removeprefix('\ufeff')
        if '\x00' in text:raise ValueError('NUL/binary manifest is unsupported')
        rows=list(csv.reader(io.StringIO(text,newline=''),strict=True))
        if not rows or rows[0]!=list(HEADER):raise ValueError('exact version2 manifest header required; legacy needs manual migration')
        if any(len(row)!=len(HEADER) for row in rows[1:]):raise ValueError('blank/ragged/multisection manifest rows unsupported')
        values_rows=rows[1:]
        out['manifest_assessment']={'status':'AVAILABLE','reason':None}
    except PolicyError as exc:
        # Explicit unsafe manifest selection is a known boundary violation, not
        # a claim about a missing/corrupt manifest's contents.
        manifest_rejected=True;issue(exc.code,str(exc))
        out['manifest_assessment']={'status':'REJECTED','reason':str(exc)}
    except (OSError,ValueError,UnicodeError,csv.Error) as exc:
        message='manifest unavailable or structurally invalid: '+str(exc)
        out['unassessed'].append(message)
        out['manifest_assessment']={'status':'NOT ASSESSED','reason':message}
    if values_rows is not None:
        prefixes={}
        for number,values in enumerate(values_rows,2):
            record=_record(root,dict(zip(HEADER,values)),number,issue,out['unassessed'])
            if record['matchable']:
                key=folded(record['path_prefix'].removesuffix('/'))
                if key in prefixes:
                    record['valid']=False;prefixes[key]['valid']=False
                    issue('DUPLICATE_PREFIX','duplicate/case-ambiguous manifest prefix',record['path_prefix'],number)
                prefixes[key]=record
            out['records'].append(record)
    assignments=[]
    for path in files:
        candidates=[]
        for record in out['records']:
            if not record['matchable']:continue
            if _matches(path,record['path_prefix']):
                record['covered_files']+=1;candidates.append(record)
            elif _matches(folded(path),folded(record['path_prefix'])):
                issue('CASE_MISMATCH','manifest spelling differs from inventory',path,record['row'])
        row=max(candidates,key=lambda r:len(r['path_prefix'])) if candidates else None
        asset={'path':path,'tag':row['tag'] if row else None,'record_prefix':row['path_prefix'] if row else None,
               'status':('NOT ASSESSED' if values_rows is None else 'UNREGISTERED') if row is None else 'REGISTERED' if row['valid'] else 'RECORD_INVALID'}
        if row is None:
            if values_rows is not None:issue('UNREGISTERED','file has no matching provenance record; no tag assigned',path)
        else:
            row['matched_files']+=1
            _distinct_evidence(root,path,row,issue,out['unassessed'])
        out['assets'].append(asset);assignments.append((asset,row))
    # Cross-file checks may invalidate a shared prefix after an earlier asset
    # was matched. Finalize all records/assets/counts only after those checks.
    invalid_rows={entry['row'] for entry in out['issues'] if entry['row'] is not None}
    for record in out['records']:
        if record['row'] in invalid_rows:record['valid']=False
    for asset,row in assignments:
        if row is not None:
            asset['status']='REGISTERED' if row['valid'] else 'RECORD_INVALID'
            if row['valid']:out['coverage']['registered_files']+=1
    out['orphan_records']=[{'row':r['row'],'path_prefix':r['path_prefix'],'retained':True}
                           for r in out['records'] if r['covered_files']==0]
    if values_rows is None and not manifest_rejected:
        out['reason']='manifest not assessable; inventory/diagnostics retained, registration not assessed';return 3,out
    if out['issues']:
        out.update(verdict='FAIL',reason='technical registration/path/evidence contract violations, not a legal determination');return 1,out
    if out['unassessed'] or not out['coverage']['scan_complete']:
        out['reason']='inventory/evidence unavailable or scan incomplete';return 3,out
    if not files:
        out['reason']='zero files in selected scopes; no asset coverage';return 3,out
    out.update(verdict='PASS',reason='observed files registered with required declarations and local evidence presence only')
    return 0,out


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',required=True)
    parser.add_argument('--manifest',help='Root-relative manifest only; default docs/ASSET_PROVENANCE.csv')
    try:args=parser.parse_args(argv)
    except SystemExit as exc:return int(exc.code)
    rc,out=audit(args.root,args.manifest)
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,allow_nan=False))
    return rc


if __name__=='__main__':sys.exit(main())

#!/usr/bin/env python3
"""CompileAllBlueprints wrapper + conservative BP/ABP log DIAGNOSTICS.

No UE 5.7.4 completion/coverage calibration: parse returns NOT ASSESSED (3)
even when errors are found. Findings remain visible; no Error-substring PASS
or guessed compiler summary. Asset associations are lexical hints, not proof
of which asset was compiled. Commandlet class is docs-verified, runtime pending.
"""
import argparse
import json
from pathlib import Path
import re
import sys
import ue_cmd_common as common

COMMANDLET = 'CompileAllBlueprints'
ASSET_REFERENCE = re.compile(r'/(?:[A-Za-z0-9_]+/)+[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)?')


def _empty(reason):
    return {'schema':'ccgs.bp-compile-diagnostic','version':1,
            'assessment':'engine-log-diagnostic-only','verdict':'NOT ASSESSED',
            'reason':reason,'commandlet':COMMANDLET,
            'diagnostics_status':'UNAVAILABLE','counts':{'errors':0,'warnings':0},
            'coverage':{'complete':False,'compiled_assets':None,'runtime_verified':False},
            'markers':{'start_lines':[],'completion_lines':[],'summary_lines':[],
                       'ordered_single_run':False},'issues':[]}


def _associate(issue):
    # Payload text is inspected ONLY for lexical path hints, never re-parsed
    # for severity, categories or control markers. Multiple paths => no guess.
    candidates=[]
    for match in ASSET_REFERENCE.finditer(issue['message']):
        value=match.group()
        if '.' in value:
            package,obj=value.split('.')
            if package.rsplit('/',1)[-1] != obj:
                continue  # not our normalized object-reference hint form
        if value not in candidates:
            candidates.append(value)
    issue['asset_candidates']=candidates
    issue['asset']=candidates[0] if len(candidates)==1 else None
    issue['asset_association']=('lexical-reference-only' if len(candidates)==1
                                else 'ambiguous' if candidates else 'unavailable')
    name=issue['asset'].rsplit('/',1)[-1].split('.')[0] if issue['asset'] else ''
    issue['asset_kind_hint']='ABP' if name.startswith('ABP_') else 'BP' if name.startswith('BP_') else None


def parse_text(text):
    out=_empty('UE 5.7.4 compiler completion/compiled coverage is uncalibrated; findings are diagnostics only')
    records=common.ue_records(text)
    rows={r['line']:r for r in records}
    starts=[r['line'] for r in records if r['category']=='LogInit' and r['severity'] in (None,'Display')
            and r['message']=='Executing Class /Script/UnrealEd.CompileAllBlueprintsCommandlet']
    summaries=[r['line'] for r in records if r['category']=='LogInit' and r['severity']=='Display'
               and re.fullmatch(r'Success - [0-9]+ error\(s\), [0-9]+ warning\(s\)',r['message'])]
    completions=common.completion_lines(text)
    ordered=(len(starts)==len(summaries)==len(completions)==1
             and starts[0]<summaries[0]<completions[0])
    out['markers'].update(start_lines=starts,summary_lines=summaries,
                          completion_lines=completions,ordered_single_run=ordered)
    if not ordered:
        out['reason']='Missing/ambiguous/out-of-order commandlet markers or truncated run; compiler coverage uncalibrated'
    active=None
    for line_number,raw in enumerate(text.split('\n'),1):
        row=rows.get(line_number)
        if row:
            active=None
            if row['severity'] in ('Error','Fatal','Warning'):
                active={'line':line_number,'category':row['category'],'severity':row['severity'],
                        'message':row['message']}
                out['issues'].append(active)
        elif active is not None and raw.startswith((' ','\t')) and raw.strip():
            # Only explicitly indented continuation text; never nested records.
            active['message']+='\n'+raw.removesuffix('\r')
        else:
            active=None
    for issue in out['issues']:
        _associate(issue)
        key='warnings' if issue['severity']=='Warning' else 'errors'
        out['counts'][key]+=1
    out['diagnostics_status']=('ERRORS_FOUND' if out['counts']['errors'] else
                               'WARNINGS_ONLY' if out['counts']['warnings'] else 'NO_DIAGNOSTICS')
    return 3,out


def parse_log(path):
    try:
        rc,out=parse_text(Path(path).read_text(encoding='utf-8-sig',errors='replace'))
        out['source_log']=str(path)
        return rc,out
    except OSError as exc:
        return 3,_empty('Log unavailable: '+str(exc))


def run(args):
    execution=common.execute(args,COMMANDLET,Path(__file__).resolve().parent.parent/'project.yaml')
    if execution['fresh_log']:
        _,out=parse_log(execution['log'])  # preserve diagnostics also on nonzero exit
    else:
        out=_empty(execution['message'])
    out['execution']=execution
    if execution['state']!='EXECUTED':
        out['reason']=execution['message']+'; no verified compiler coverage'
    return (0 if execution['state']=='DRY_RUN' else 2 if execution['exit_code']==2 else 3),out


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('run')
    p.add_argument('--uproject',required=True)
    p.add_argument('--ue-root')
    p.add_argument('--allow-project',help='Exact selected .uproject file, never a directory')
    p.add_argument('--log-dir',help='Separately approved output directory; not sandboxed by project policy')
    p.add_argument('--timeout',type=float,default=300)
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--json',action='store_true')
    p=sub.add_parser('parse')
    p.add_argument('--log',required=True)
    p.add_argument('--json',action='store_true')
    try:
        args=parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)
    rc,out=parse_log(args.log) if args.action=='parse' else run(args)
    if args.json:
        print(json.dumps(out,ensure_ascii=False,sort_keys=True))
    else:
        print(out['verdict']+' - '+out['reason'])
        print('Diagnostic records: %d errors / %d warnings; compiled asset coverage UNKNOWN' %
              (out['counts']['errors'],out['counts']['warnings']))
        for issue in out['issues']:
            print('%s [%s] %s (lexical hint): %s' %
                  (issue['severity'],issue['category'],issue['asset'] or 'unattributed',issue['message']))
    return rc


if __name__=='__main__':
    sys.exit(main())

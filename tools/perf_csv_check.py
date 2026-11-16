#!/usr/bin/env python3
"""Check supplied CSV sample budgets only; no UE/hardware/AAA certification.

Explicit approved JSON profile, columns, units, measurement meanings, sample
count/warmup and selected aggregates. No active/default hardware thresholds,
UE column guesses, implicit YAML/private-module imports or runtime operations.
0 scoped PASS | 1 scoped FAIL | 2 invalid config/usage | 3 NOT ASSESSED.
"""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import io
import json
import math
from pathlib import Path
import re
import sys

# Our normalized measurement schema, NOT a copy/import of private agent_mech.
# Same four semantic keys/directions; project integration remains review-only.
MEASUREMENTS = {
    'target_framerate': ('fps', 'presented-frame-rate', 'min'),
    'frame_budget_ms': ('ms', 'total-frame-duration', 'max'),
    'draw_call_limit': ('count/frame', 'draw-calls-per-frame', 'max'),
    'memory_ceiling_mb': ('MB', 'total-memory', 'max'),
}
NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')


class InvalidConfig(ValueError):
    pass


class Unapproved(ValueError):
    pass


def _number(value, *, csv_cell=False):
    if isinstance(value,bool) or (not csv_cell and not isinstance(value,(int,float,Decimal))):
        raise InvalidConfig('expected a finite numeric value, not bool/string')
    try:
        text=str(value).strip()
        if not NUMBER.fullmatch(text):
            raise InvalidConfig('invalid numeric syntax')
        number=Decimal(text)
        represented=float(number)
        if not number.is_finite() or not math.isfinite(represented) or (number and represented==0):
            raise InvalidConfig('nonfinite or unrepresentable numeric value')
        if len(number.as_tuple().digits)>1000:
            raise InvalidConfig('unsupported numeric precision (maximum 1000 coefficient digits)')
        return Fraction(number)  # exact means, comparisons, rank and reciprocal
    except (InvalidOperation,OverflowError,ValueError) as exc:
        raise InvalidConfig('invalid/nonfinite or unsupported-precision numeric value') from exc


def _nonempty(value):
    return isinstance(value,str) and bool(value.strip())


def _profile(profile):
    fields={'schema','version','profile_id','approved','delimiter','scope','metrics','timing_consistency_tolerance_ms'}
    if not isinstance(profile,dict) or set(profile)-fields:
        raise InvalidConfig('profile must be a known object with supported fields')
    if profile.get('schema')!='ccgs.perf-csv-profile' or type(profile.get('version')) is not int or profile['version']!=1:
        raise InvalidConfig('unknown profile schema/version')
    if type(profile.get('approved')) is not bool:
        raise InvalidConfig('approved must be an explicit boolean')
    if not profile['approved']:
        raise Unapproved('profile is not approved (example/disabled is not an active budget)')
    if not _nonempty(profile.get('profile_id')):
        raise InvalidConfig('profile_id must identify this explicit profile')
    if profile.get('delimiter') not in (',',';','\t','|'):
        raise InvalidConfig('explicit supported one-character delimiter required')
    scope=profile.get('scope')
    if not isinstance(scope,dict) or set(scope)!={'scenario','build','measurement_schema','warmup_rows','sample_count'}:
        raise InvalidConfig('explicit scope/provenance/counts required')
    if any(not _nonempty(scope[k]) for k in ('scenario','build','measurement_schema')):
        raise InvalidConfig('scope scenario/build/measurement_schema cannot be empty')
    if scope['build'] not in ('Development','Test','synthetic-contract'):
        raise InvalidConfig('PIE/unknown build is not budget evidence')
    for key in ('warmup_rows','sample_count'):
        if type(scope[key]) is not int or scope[key] < (1 if key=='sample_count' else 0):
            raise InvalidConfig('warmup_rows must be a nonnegative integer; sample_count a positive integer')
    tolerance=_number(profile.get('timing_consistency_tolerance_ms'))
    if tolerance<0:
        raise InvalidConfig('explicit timing consistency tolerance must be nonnegative ms')
    metrics=profile.get('metrics')
    if not isinstance(metrics,dict) or set(metrics)-set(MEASUREMENTS):
        raise InvalidConfig('unknown metric key or metrics container')
    ready={};missing={};columns=set()
    for key,(unit,meaning,direction) in MEASUREMENTS.items():
        metric=metrics.get(key)
        if metric is None:
            missing[key]='no budget/mapping for required metric';continue
        if not isinstance(metric,dict) or set(metric)-{'column','unit','measurement','budget','aggregate'}:
            raise InvalidConfig('unsupported metric object: '+key)
        if any(field not in metric or metric[field] is None for field in ('column','unit','measurement','budget','aggregate')):
            missing[key]='missing budget/mapping/unit/measurement/aggregate';continue
        if not _nonempty(metric['column']):
            raise InvalidConfig('nonempty exact column required: '+key)
        if metric['column'] in columns:
            raise InvalidConfig('one column cannot represent multiple metric meanings')
        columns.add(metric['column'])
        if metric['unit']!=unit or metric['measurement']!=meaning:
            raise InvalidConfig('unsupported unit/measurement for '+key+'; no implicit conversion/inference')
        budget=_number(metric['budget'])
        if budget<0 or (key!='draw_call_limit' and budget==0):
            raise InvalidConfig('invalid budget range: '+key)
        if key=='draw_call_limit' and type(metric['budget']) is not int:
            raise InvalidConfig('draw_call_limit budget must be a nonnegative integer')
        agg=metric['aggregate']
        if not isinstance(agg,dict) or agg.get('method') not in ('min','max','mean','percentile'):
            raise InvalidConfig('explicit supported aggregate required: '+key)
        method=agg['method']
        if set(agg)!=({'method','p'} if method=='percentile' else {'method'}):
            raise InvalidConfig('aggregate fields inconsistent with selected method')
        normalized={'method':method}
        if method=='percentile':
            percentile=_number(agg['p'])
            if not 0<percentile<=100:
                raise InvalidConfig('percentile p must be >0 and <=100')
            normalized['p']=float(percentile)
            normalized['p_exact']=str(percentile)
        ready[key]={'column':metric['column'],'unit':unit,'measurement':meaning,
                    'budget':budget,'aggregate':normalized,'direction':direction}
    if all(k in ready for k in ('target_framerate','frame_budget_ms')):
        expected=Fraction(1000)/ready['target_framerate']['budget']
        if abs(expected-ready['frame_budget_ms']['budget'])>tolerance:
            raise InvalidConfig('target_framerate/frame_budget_ms inconsistent with explicit tolerance')
    return scope,ready,missing


def _report(reason):
    return {'schema':'ccgs.perf-csv-assessment','version':1,'verdict':'NOT ASSESSED',
            'reason':reason,'assessment_scope':'supplied-csv-samples-only','runtime_verified':False,
            'interoperability':'UE5.7.4-unverified','scope':None,
            'coverage':{'required_metrics':4,'metrics_checked':0,'source_rows':0,'warmup_rows':0,'sample_count':0},
            'metrics':{key:{'verdict':'NOT ASSESSED','reason':reason,'samples_checked':0} for key in MEASUREMENTS}}


def _aggregate(values,aggregate):
    method=aggregate['method']
    if method=='min':return min(values)
    if method=='max':return max(values)
    if method=='mean':return sum(values,Fraction(0))/len(values)
    # Nearest rank, NOT interpolation; only computed when explicitly selected.
    position=Fraction(aggregate['p_exact'])*len(values)/100
    rank=-(-position.numerator//position.denominator)
    return sorted(values)[rank-1]


def check_text(text,profile):
    out=_report('no approved budget profile')
    if profile is None:return 3,out
    try:
        scope,ready,missing=_profile(profile)
    except Unapproved as exc:
        return 3,_report(str(exc))
    except InvalidConfig as exc:
        return 2,_report('invalid configuration: '+str(exc))
    out['profile_id']=profile['profile_id']
    out['timing_consistency_tolerance_ms']=float(profile['timing_consistency_tolerance_ms'])
    out['timing_consistency_tolerance_ms_exact']=str(_number(profile['timing_consistency_tolerance_ms']))
    out['scope']={**scope,'data_row_start':scope['warmup_rows']+1,
                  'data_row_end':scope['warmup_rows']+scope['sample_count']}
    if not isinstance(text,str):return 3,_report('CSV text unavailable/unsupported encoding')
    try:
        if '\x00' in text:raise ValueError('NUL/binary CSV is unsupported')
        rows=list(csv.reader(io.StringIO(text.removeprefix('\ufeff'),newline=''),delimiter=profile['delimiter'],strict=True))
        if not rows or not rows[0]:raise ValueError('no header/samples')
        header=rows[0];data=rows[1:]
        if any(not value.strip() for value in header) or len(set(h.casefold() for h in header))!=len(header):
            raise ValueError('empty/duplicate/case-duplicate headers')
        if any(len(row)!=len(header) for row in data):
            raise ValueError('blank/ragged/multisection CSV unsupported')
        out['coverage']['source_rows']=len(data)
        if len(data)!=scope['warmup_rows']+scope['sample_count']:
            raise ValueError('sample/warmup counts disagree; no implicit clipping or extra rows')
    except (csv.Error,ValueError) as exc:
        out['reason']='invalid/incomplete CSV: '+str(exc)
        return 3,out
    out['coverage'].update(warmup_rows=scope['warmup_rows'],sample_count=scope['sample_count'])
    for key,reason in missing.items():out['metrics'][key]['reason']=reason
    for key,metric in ready.items():
        row=out['metrics'][key]
        if metric['column'] not in header:
            row['reason']='missing exact column: '+metric['column'];continue
        try:
            index=header.index(metric['column'])
            # Warmup is excluded from budgets, not from numeric/format validation.
            values=[_number(raw[index],csv_cell=True) for raw in data]
            if any(v<0 for v in values) or (key=='frame_budget_ms' and any(v==0 for v in values)):
                raise InvalidConfig('negative measurement or zero total frame duration')
            if key=='draw_call_limit' and any(v.denominator!=1 for v in values):
                raise InvalidConfig('draw-call samples must be nonnegative integral counts/frame')
            value=_aggregate(values[scope['warmup_rows']:],metric['aggregate'])
        except InvalidConfig as exc:
            row['reason']='invalid CSV values in '+metric['column']+': '+str(exc);continue
        passed=value>=metric['budget'] if metric['direction']=='min' else value<=metric['budget']
        row.update(verdict='PASS' if passed else 'FAIL',reason='selected aggregate vs explicit budget',
                   column=metric['column'],unit=metric['unit'],measurement=metric['measurement'],
                   aggregate=metric['aggregate'],value=float(value),budget=float(metric['budget']),
                   value_exact=str(value),budget_exact=str(metric['budget']),
                   comparison='>=' if metric['direction']=='min' else '<=',samples_checked=len(values)-scope['warmup_rows'])
        out['coverage']['metrics_checked']+=1
    if out['coverage']['metrics_checked']!=4:
        out['reason']='incomplete required metric evidence; retain partial findings, not an overall PASS/FAIL'
        return 3,out
    failed=any(row['verdict']=='FAIL' for row in out['metrics'].values())
    out.update(verdict='FAIL' if failed else 'PASS',
               reason='explicit budget breach within supplied sample scope' if failed else 'all required selected aggregates meet explicit budgets within supplied sample scope')
    return (1 if failed else 0),out


def _pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise InvalidConfig('duplicate JSON key: '+key)
        result[key]=value
    return result


def _constant(value):
    raise InvalidConfig('nonfinite JSON constant: '+value)


def check_files(csv_path,profile_path):
    if profile_path is None:return 3,_report('no approved budget profile')
    try:
        profile=json.loads(Path(profile_path).read_text(encoding='utf-8-sig'),object_pairs_hook=_pairs,
                           parse_constant=_constant,parse_float=Decimal)
    except (OSError,ValueError) as exc:
        return 2,_report('invalid/unavailable profile: '+str(exc))
    try:
        # Strip at most ONE BOM in check_text, not again at the file boundary.
        text=Path(csv_path).read_text(encoding='utf-8')
    except (OSError,UnicodeError) as exc:
        return 3,_report('CSV unavailable: '+str(exc))
    rc,out=check_text(text,profile)
    out['source_csv']=str(csv_path)
    return rc,out


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv',required=True)
    parser.add_argument('--profile',help='Explicit approved profile JSON, no default/auto-load')
    try:args=parser.parse_args(argv)
    except SystemExit as exc:return int(exc.code)
    rc,out=check_files(args.csv,args.profile)
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,allow_nan=False))
    return rc


if __name__=='__main__':sys.exit(main())

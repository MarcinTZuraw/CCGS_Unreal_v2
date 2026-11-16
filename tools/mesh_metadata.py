#!/usr/bin/env python3
"""Pure opt-in checks of OUR normalized metadata, never certification of .uasset/AAA."""
import json
from pathlib import Path
import re

SCHEMA = 'ccgs.mesh-metadata'
PROFILE_SCHEMA = 'ccgs.mesh-profile'
TYPES = {'StaticMesh', 'SkeletalMesh'}
TOKEN = r'[A-Za-z0-9_]+'
REFERENCE = re.compile(r'/(?:'+TOKEN+r'/)+'+TOKEN+r'\.'+TOKEN)


def valid_scope(scope):
    return (type(scope) is str and bool(re.fullmatch(r'/Game/CCGSTest(?:/'+TOKEN+r')*', scope)))


def reference(value):
    return type(value) is str and REFERENCE.fullmatch(value) is not None


def identity(path, name, scope):
    if not reference(path) or type(name) is not str:
        return False
    package, obj = path.split('.')
    return (package.startswith(scope+'/') and package.rsplit('/', 1)[1] == name == obj)


def _integer(value):
    return type(value) is int and value >= 0


def _profile(profile):
    if type(profile) is not dict or set(profile) != {'schema','version','id','scope','prefixes','materials'}:
        raise ValueError('unknown/incomplete profile schema')
    if profile['schema'] != PROFILE_SCHEMA or type(profile['version']) is not int or profile['version'] != 1:
        raise ValueError('unknown profile schema/version')
    if not isinstance(profile['id'], str) or not profile['id'].strip() or not valid_scope(profile['scope']):
        raise ValueError('invalid profile identity/scope')
    prefixes = profile['prefixes']
    if type(prefixes) is not dict or set(prefixes) != TYPES:
        raise ValueError('profile must explicitly cover both supported mesh types')
    if any(type(v) is not str or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*_', v) for v in prefixes.values()):
        raise ValueError('invalid project naming prefixes')
    materials = profile['materials']
    if (type(materials) is not dict or set(materials) != {'require_slot','require_assigned'}
            or any(type(v) is not bool for v in materials.values())):
        raise ValueError('material policy must contain two explicit booleans')


def _report(data, profile):
    fields = {'schema','version','scope','provenance','complete','enumerated','exported','assets','errors'}
    if type(data) is not dict or set(data) != fields:
        raise ValueError('unknown/incomplete metadata schema')
    if data['schema'] != SCHEMA or type(data['version']) is not int or data['version'] != 1:
        raise ValueError('unknown metadata schema/version')
    if not valid_scope(data['scope']) or data['scope'] != profile['scope']:
        raise ValueError('report/profile scopes must match the explicit fixture scope')
    if data['provenance'] not in ('synthetic-contract', 'ue-python-export'):
        raise ValueError('unknown provenance assertion')
    if type(data['complete']) is not bool or not data['complete']:
        raise ValueError('export not complete')
    if (not _integer(data['enumerated']) or not _integer(data['exported'])
            or type(data['assets']) is not list or type(data['errors']) is not list):
        raise ValueError('invalid counts/collections')
    if data['errors'] or data['enumerated'] != data['exported'] or data['exported'] != len(data['assets']):
        raise ValueError('export coverage/counts incomplete or inconsistent')
    if not data['assets']:
        raise ValueError('zero assets: no checked metadata')
    seen = set()
    for item in data['assets']:
        if type(item) is not dict or type(item.get('type')) is not str or item['type'] not in TYPES:
            raise ValueError('unknown/unsupported asset type')
        fields = {'path','name','type','material_slots'}
        if item['type'] == 'SkeletalMesh':
            fields.add('skeleton')
        if set(item) != fields or not identity(item['path'],item['name'],data['scope']):
            raise ValueError('missing/unknown asset fields or invalid scoped identity')
        if item['path'].casefold() in seen:
            raise ValueError('duplicate asset identity (case-insensitive)')
        seen.add(item['path'].casefold())
        if (type(item['material_slots']) is not list
                or any(v is not None and not reference(v) for v in item['material_slots'])):
            raise ValueError('unknown material-slot data (not a known null/present reference)')
        if item['type'] == 'SkeletalMesh' and item['skeleton'] is not None and not reference(item['skeleton']):
            raise ValueError('unknown skeleton data (not a known null/present reference)')


def check_metadata(data, profile):
    """Return (exit, assessment). Coverage/schema uncertainty outranks aggregate FAIL.

    References are presence strings, not proof of compatibility/existence. Input
    provenance is an assertion, never runtime attestation. All counts computed
    below refer only to the metadata/rules actually evaluated in this call.
    """
    out = {'schema':'ccgs.mesh-assessment','version':1,'assessment':'supplied-metadata-only',
           'runtime_attested':False,'verdict':'NOT ASSESSED','reason':'',
           'checked_assets':0,'checked_rules':0,'assets':[]}
    try:
        _profile(profile)
        _report(data,profile)
    except (ValueError, TypeError) as exc:
        out['reason'] = str(exc)
        return 3,out
    out.update(scope=data['scope'], profile_id=profile['id'], provenance_assertion=data['provenance'])
    for item in data['assets']:
        violations = []
        applied = ['naming','missing_material']
        prefix = profile['prefixes'][item['type']]
        if not re.fullmatch(re.escape(prefix)+r'[A-Za-z0-9_]+', item['name']):
            violations.append('naming')
        slots = item['material_slots']
        if ((profile['materials']['require_slot'] and not slots)
                or (profile['materials']['require_assigned'] and any(v is None for v in slots))):
            violations.append('missing_material')
        if item['type'] == 'SkeletalMesh':
            applied.append('missing_skeleton')
            if item['skeleton'] is None:
                violations.append('missing_skeleton')
        out['assets'].append({'path':item['path'],'checked_rules':applied,
                              'violations':violations,'verdict':'FAIL' if violations else 'PASS'})
        out['checked_assets'] += 1
        out['checked_rules'] += len(applied)
    failed = any(item['violations'] for item in out['assets'])
    out['verdict'] = 'FAIL' if failed else 'PASS'
    out['reason'] = 'Only supplied normalized metadata checked against explicit project profile; not .uasset/UE/AAA certification'
    return (1 if failed else 0),out


def _unique(pairs):
    obj = {}
    for key,value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key: '+key)
        obj[key] = value
    return obj


def _bad_constant(value):
    raise ValueError('nonfinite JSON constant: '+value)


def check_json(report_text, profile_text):
    try:
        return check_metadata(json.loads(report_text, object_pairs_hook=_unique, parse_constant=_bad_constant),
                              json.loads(profile_text, object_pairs_hook=_unique, parse_constant=_bad_constant))
    except (ValueError,TypeError,RecursionError) as exc:
        out = check_metadata(None,None)[1]
        out['reason'] = 'malformed JSON: '+str(exc)
        return 3,out


def check_files(report_path, profile_path):
    try:
        return check_json(Path(report_path).read_text(encoding='utf-8-sig'),
                          Path(profile_path).read_text(encoding='utf-8-sig'))
    except (OSError, UnicodeError) as exc:
        out = check_metadata(None,None)[1]
        out['reason'] = 'input unavailable: '+str(exc)
        return 3,out

#!/usr/bin/env python3
"""Read-only UE Python metadata exporter; documented 5.7 API, runtime UNVERIFIED.

Scope restricted to /Game/CCGSTest (or descendants). Does not register an
EditorValidatorBase or invoke DataValidation. No asset writes/save/fixup calls.
Loading can still cause UE caches/temp/dependency reads: this is not a sandbox.
Export format is OUR ccgs.mesh-metadata v1, not a guessed engine-log format.
"""
import json
from pathlib import Path
from mesh_metadata import SCHEMA, identity, reference, valid_scope


def _listed_identity(value, scope):
    if type(value) is not str:
        raise ValueError('asset listing is not a path string')
    # Both Package Name and Path Name are documented EAL Asset Path forms.
    canonical = value if '.' in value else value+'.'+value.rsplit('/',1)[-1]
    leaf = canonical.rsplit('.',1)[-1]
    if not identity(canonical,leaf,scope):
        raise ValueError('listed identity outside fixture scope or not normalized')
    return canonical


def _reference(obj):
    if obj is None:
        return None
    value = obj.get_path_name()
    if not reference(value):
        raise ValueError('unrepresentable object reference')
    return value


def build_report(unreal_module, scope='/Game/CCGSTest'):
    """Read-only API calls; injected module is for explicitly labelled contracts.

    complete records successful enumeration AND representation of every item.
    Enumerated/exported are extraction coverage, NOT checked rule counts. Unknown
    classes/load/property/identity failures remain errors, never silent skips.
    """
    if not valid_scope(scope):
        raise ValueError('export scope must be /Game/CCGSTest or an explicit descendant')
    out = {'schema':SCHEMA,'version':1,'scope':scope,'provenance':'ue-python-export',
           'complete':False,'enumerated':0,'exported':0,'assets':[],'errors':[]}
    try:
        library = unreal_module.EditorAssetLibrary
        listed = list(library.list_assets(scope, recursive=True, include_folder=False))
    except Exception as exc:
        out['errors'].append({'path':scope,'reason':'enumeration failed: '+str(exc)})
        return out
    out['enumerated'] = len(listed)
    seen = set()
    for raw_path in listed:
        try:
            path = _listed_identity(raw_path,scope)
            if path.casefold() in seen:
                raise ValueError('duplicate listing identity')
            seen.add(path.casefold())
            asset = library.load_asset(path)
            if asset is None:
                raise ValueError('load returned no asset')
            name, loaded_path = asset.get_name(), asset.get_path_name()
            if loaded_path != path or not identity(loaded_path,name,scope):
                raise ValueError('loaded identity differs from scoped listing (redirect/alias unsupported)')
            if isinstance(asset,unreal_module.StaticMesh):
                kind, property_name = 'StaticMesh','static_materials'
            elif isinstance(asset,unreal_module.SkeletalMesh):
                kind, property_name = 'SkeletalMesh','materials'
            else:
                raise ValueError('unsupported asset class (not StaticMesh/SkeletalMesh)')
            slots = [_reference(slot.get_editor_property('material_interface'))
                     for slot in asset.get_editor_property(property_name)]
            item = {'path':loaded_path,'name':name,'type':kind,'material_slots':slots}
            if kind == 'SkeletalMesh':
                item['skeleton'] = _reference(asset.get_editor_property('skeleton'))
            out['assets'].append(item)
        except Exception as exc:
            out['errors'].append({'path':str(raw_path),'reason':str(exc)})
    out['exported'] = len(out['assets'])
    out['complete'] = not out['errors'] and out['enumerated'] == out['exported']
    return out


def export_metadata(output_path, scope='/Game/CCGSTest', *, unreal_module=None):
    """Only write a NEW caller-selected JSON report. Runtime calls NOT tested here.

    No output-directory creation or overwrite. Canonical output must be separately
    approved; selecting project scope does not authorize arbitrary disk writes.
    """
    if not valid_scope(scope):
        raise ValueError('invalid fixture scope')
    destination = Path(output_path).resolve()
    if destination.suffix.lower() != '.json':
        raise ValueError('explicit .json report output required (never an asset file)')
    if destination.exists():
        raise FileExistsError(str(destination))
    if unreal_module is None:
        import unreal
        unreal_module = unreal
    report = build_report(unreal_module,scope)
    with destination.open('x',encoding='utf-8') as stream:
        json.dump(report,stream,indent=2,ensure_ascii=False,allow_nan=False)
        stream.write('\n')
    return report

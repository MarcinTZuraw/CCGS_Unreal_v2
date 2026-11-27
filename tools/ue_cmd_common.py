#!/usr/bin/env python3
"""Shared UE process/project/log-record contracts; NOT an asset quality sandbox.

Only command preparation/process state here. Callers own diagnostic/metadata
verdict semantics. Engine writes/cache/process trees need separate runtime review.
"""
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
import time
import uuid

# Scratch root for disposable UE fixture projects. Set CCGS_SCRATCH_ROOT on the machine (for example to the
# scratch folder on a data drive); the neutral default keeps machine-specific drive letters out of the kit.
SCRATCH = os.environ.get("CCGS_SCRATCH_ROOT") or r"C:\_SCRATCH_AI"

def inside(path, root):
    """Canonical ancestry, including symlinks/junctions on the running host."""
    return Path(path).resolve().is_relative_to(Path(root).resolve())

def windows_scratch_contract(path):
    """Lexical contract ONLY: not an authorization decision or junction resolver."""
    p = PureWindowsPath(ntpath.normpath(str(path)))
    return p.is_absolute() and p.is_relative_to(PureWindowsPath(SCRATCH))

PINS = {"5.7": "5.7.4", "5.8": "5.8.4"}  # engine.version -> approved hotfix (docs/engine-reference/unreal/VERSION.md)


def engine_root(explicit, config, version=None):
    """Resolve priority; support only literal engine.path in a simple YAML mapping.

    Priority: explicit --ue-root, UE_ROOT, UE_ROOT_5_7 / UE_ROOT_5_8 for the
    selected engine.version, then engine.path_5_7 / engine.path_5_8, then
    engine.path in the given file. Install paths are never stored in the repo.

    No third-party YAML dependency or guessing. YAML tags, aliases, multiline
    values and inline maps are unsupported and lead to NOT ASSESSED, not guessing.
    """
    if explicit:
        return Path(explicit)
    if os.environ.get("UE_ROOT"):
        return Path(os.environ["UE_ROOT"])
    pin_key = "path_" + version.replace(".", "_") if version in PINS else None
    if pin_key and os.environ.get("UE_ROOT_" + version.replace(".", "_")):
        return Path(os.environ["UE_ROOT_" + version.replace(".", "_")])
    try:
        text = Path(config).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return None
    # Scan the whole relevant mapping before returning: neither first nor last
    # wins for duplicate keys. This is deliberately NOT a general YAML loader.
    in_engine = False
    root_keys = set()
    engine_keys = set()
    path_value = None
    pin_value = None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            root_match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_-]*):[ \t]*(.*)", line)
            if not root_match:
                raise ValueError("unsupported top-level YAML syntax; use explicit --ue-root")
            key, value = root_match.groups()
            if key in root_keys:
                raise ValueError("duplicate top-level YAML key: " + key)
            root_keys.add(key)
            in_engine = key == "engine"
            if in_engine and value and not value.startswith("#"):
                raise ValueError("engine must be a literal block mapping")
            continue
        if not in_engine:
            continue
        match = re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_-]*):[ ]*(.*)", line)
        if not match or "\t" in line:
            raise ValueError("unsupported engine mapping indentation/key syntax")
        key, value = match.groups()
        if key in engine_keys:
            raise ValueError("duplicate engine key: " + key)
        engine_keys.add(key)
        if key not in ("path", "path_5_7", "path_5_8"):
            # Other engine settings are not interpreted. Nested settings, if
            # present, are rejected on the next line rather than silently read.
            continue
        value = value.strip()
        quoted = re.fullmatch(r"(?:'([^']*)'|\"([^\"]*)\")[ ]*(?:#.*)?", value)
        if quoted:
            value = quoted.group(1) if quoted.group(1) is not None else quoted.group(2)
            if quoted.group(2) is not None and "\\" in value:
                raise ValueError("unsupported YAML escape; use single quotes or forward slashes")
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
            if (not value or value.startswith("#") or value[0] in "!&*[{>|\"'@`"
                    or ": " in value or any(c in value for c in "{}[]")):
                raise ValueError("unsupported engine.%s YAML value" % key)
            if (value.lower() in {"null", "~", "true", "false", "yes", "no", "on", "off", ".nan", ".inf", "-.inf", "+.inf"}
                    or re.fullmatch(r"[-+]?(?:[0-9][0-9A-Za-z_.:+-]*|\.[0-9][0-9eE+_-]*)", value)):
                raise ValueError("engine.path must be a nonempty literal string, not a typed YAML scalar")
        if not value.strip():
            raise ValueError("engine.path must be a nonempty literal string")
        if key == "path":
            path_value = value
        elif key == pin_key:
            pin_value = value
    if pin_value is not None:
        return Path(pin_value)
    return Path(path_value) if path_value is not None else None


def engine_version(config):
    """engine.version from project.yaml ("5.7" or "5.8"); None if absent/unsupported. Not a YAML loader."""
    try:
        text = Path(config).read_text(encoding="utf-8-sig")
    except (FileNotFoundError, OSError):
        return None
    block = re.search(r"(?m)^engine:[ \t]*(?:#.*)?$\n((?:^(?:[ \t]+.*|[ \t]*)$\n?)*)", text)
    if not block:
        return None
    m = re.search(r"(?m)^  version:[ ]*[\"']?([0-9]+\.[0-9]+)[\"']?[ ]*(?:#.*)?$", block.group(1))
    return m.group(1) if m and m.group(1) in PINS else None


def resolve_engine_root(explicit, config):
    """--ue-root, UE_ROOT, UE_ROOT_5_x, project.local.yaml (gitignored), then project.yaml."""
    version = engine_version(config)
    if explicit or os.environ.get("UE_ROOT") or (version and os.environ.get("UE_ROOT_" + version.replace(".", "_"))):
        return engine_root(explicit, config, version)
    local = Path(config).with_name("project.local.yaml")
    found = engine_root(None, local, version)
    return found if found is not None else engine_root(None, config, version)


def engine_build_version(root):
    """Major.Minor.Patch from Engine/Build/Build.version, or None if unreadable."""
    import json
    try:
        data = json.loads((Path(root) / "Engine/Build/Build.version").read_text(encoding="utf-8-sig"))
        return "%d.%d.%d" % (data["MajorVersion"], data["MinorVersion"], data["PatchVersion"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def engine_association(uproject):
    """EngineAssociation of a .uproject ('' when absent or unreadable)."""
    import json
    try:
        return str(json.loads(Path(uproject).read_text(encoding="utf-8-sig")).get("EngineAssociation") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def pin_mismatch(version, build, association):
    """Message when the engine install or .uproject disagree with engine.version, else None.

    A GUID association (source build) cannot be checked here and is not a mismatch.
    """
    if version not in PINS:
        return None
    if build and not build.startswith(version + "."):
        return "engine install is %s but engine.version is %s (pin %s)" % (build, version, PINS[version])
    if association and not association.startswith("{") and association != version:
        return ".uproject EngineAssociation %s does not match engine.version %s" % (association, version)
    return None

RECORD_PATTERN = re.compile(
    r"(?:\[[0-9]{4}\.[0-9]{2}\.[0-9]{2}-[0-9]{2}\.[0-9]{2}\.[0-9]{2}:[0-9]{3}\]\[[ ]*[0-9]+\])?"
    r"(?P<category>Log[A-Za-z0-9_]+): "
    r"(?:(?P<severity>Display|Warning|Error|Fatal): )?"
    r"(?P<message>[^\r\n]*)")


def ue_records(text):
    """Known smoke-derived line shape only; payloads are opaque, never recursed."""
    records = []
    for line_number, raw in enumerate(text.split("\n"),1):
        match = RECORD_PATTERN.fullmatch(raw.removesuffix("\r"))
        if match:
            records.append(dict(line=line_number, **match.groupdict()))
    return records


def completion_lines(text):
    """Observed standalone timing line; does NOT prove commandlet coverage."""
    return [number for number,line in enumerate(text.split("\n"),1)
            if re.fullmatch(r"Execution of commandlet took:[ \t]+[0-9]+(?:\.[0-9]+)? seconds[ \t]*",line.removesuffix("\r"))]


def execute(args, commandlet, config_path, *, engine_resolver=None, extra_flags=()):
    """Return structured preparation/process state, never quality PASS.

    UUID output logs, console capture and canonical project selection. stdout
    never contaminates a caller's JSON. Exact project opt-in is NOT authorization
    of arbitrary --log-dir/UE caches; output paths require separate approval.
    """
    result = dict(exit_code=3,state='NOT_ASSESSED',message='',command=[],log=None,
                  console_log=None,engine_exit=None,fresh_log=False,engine_build=None)
    def finish(code,state,message):
        result.update(exit_code=code,state=state,message=message)
        return result
    try:
        if os.name != 'nt' and PureWindowsPath(args.uproject).drive:
            return finish(2,'USAGE','Windows path requires Windows runtime; lexical contract only here')
        project = Path(args.uproject).resolve()
        if project.suffix.lower() != '.uproject' or not project.is_file():
            return finish(2,'USAGE','--uproject must select an existing .uproject file')
        allowed = os.name == 'nt' and inside(project,SCRATCH)
        if args.allow_project:
            selected=Path(args.allow_project).resolve()
            allowed=selected==project and selected.is_file()
        if not allowed:
            return finish(2,'USAGE','project outside scratch; --allow-project must name this exact .uproject')
        if not 0 < args.timeout < float('inf'):
            return finish(2,'USAGE','timeout must be finite and positive')
        try:
            root = (engine_resolver or resolve_engine_root)(args.ue_root,config_path)
        except (ValueError,OSError) as exc:
            return finish(3,'NOT_ASSESSED','engine configuration: '+str(exc))
        if root is None:
            return finish(3,'NOT_ASSESSED','no engine')
        executable=Path(root).resolve()/'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
        if not executable.is_file():
            return finish(3,'NOT_ASSESSED','no engine executable at '+str(executable))
        build=engine_build_version(root)
        result.update(engine_build=build)
        mismatch=pin_mismatch(engine_version(config_path),build,engine_association(project))
        if mismatch:
            return finish(3,'NOT_ASSESSED',mismatch)
        log_dir=Path(args.log_dir).resolve() if args.log_dir else project.parent/'Saved/CCGSValidation'
        log=log_dir/('ue-'+uuid.uuid4().hex+'.log')
        console=log.with_suffix('.console.log')
        command=[str(executable),str(project),'-run='+commandlet,'-unattended',*extra_flags,
                 '-nosplash','-RenderOffScreen','-muteaudio','-abslog='+str(log)]
        result.update(command=command,log=str(log),console_log=str(console))
        if args.dry_run:
            return finish(0,'DRY_RUN','DRY RUN / NOT EXECUTED - asset quality NOT ASSESSED\n'+subprocess.list2cmdline(command))
        log_dir.mkdir(parents=True,exist_ok=True)
        if log.exists() or log.is_symlink():
            return finish(3,'NOT_ASSESSED','pre-existing log cannot be current execution evidence')
        try:
            with console.open('x',encoding='utf-8') as output:
                # Compare against the same filesystem clock/granularity, not a
                # higher-resolution wall-clock timestamp (coarse FS can lag).
                started=console.stat().st_mtime_ns
                process=subprocess.run(command,timeout=args.timeout,check=False,stdout=output,stderr=subprocess.STDOUT)
        except subprocess.TimeoutExpired:
            return finish(3,'TIMEOUT','engine timeout; standard subprocess.run direct-child handling only')
        result['engine_exit']=process.returncode
        try:
            modified=log.stat().st_mtime_ns
            fresh=started <= modified <= time.time_ns()
            result['fresh_log']=fresh
            log_reason='' if fresh else '; stale log or future timestamp'
        except OSError:
            log_reason='; no fresh log'
        if process.returncode:
            return finish(3,'ENGINE_ERROR','engine exit %d; no asset-quality verdict%s' % (process.returncode,log_reason))
        if not result['fresh_log']:
            return finish(3,'NOT_ASSESSED',log_reason.lstrip('; '))
        return finish(0,'EXECUTED','engine exited 0 with fresh log; quality NOT ASSESSED')
    except (OSError,ValueError,RuntimeError) as exc:
        return finish(3,'NOT_ASSESSED','filesystem/process error: '+str(exc))

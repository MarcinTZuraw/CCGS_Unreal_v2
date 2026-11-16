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

SCRATCH = r"D:\_SCRATCH_AI"

def inside(path, root):
    """Canonical ancestry, including symlinks/junctions on the running host."""
    return Path(path).resolve().is_relative_to(Path(root).resolve())

def windows_scratch_contract(path):
    """Lexical contract ONLY: not an authorization decision or junction resolver."""
    p = PureWindowsPath(ntpath.normpath(str(path)))
    return p.is_absolute() and p.is_relative_to(PureWindowsPath(SCRATCH))

def engine_root(explicit, config):
    """Resolve priority; support only literal engine.path in a simple YAML mapping.

    No third-party YAML dependency or guessing. YAML tags, aliases, multiline
    values and inline maps are unsupported and lead to NOT ASSESSED, not guessing.
    """
    if explicit:
        return Path(explicit)
    if os.environ.get("UE_ROOT"):
        return Path(os.environ["UE_ROOT"])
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
        if key != "path":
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
                raise ValueError("unsupported engine.path YAML value")
            if (value.lower() in {"null", "~", "true", "false", "yes", "no", "on", "off", ".nan", ".inf", "-.inf", "+.inf"}
                    or re.fullmatch(r"[-+]?(?:[0-9][0-9A-Za-z_.:+-]*|\.[0-9][0-9eE+_-]*)", value)):
                raise ValueError("engine.path must be a nonempty literal string, not a typed YAML scalar")
        if not value.strip():
            raise ValueError("engine.path must be a nonempty literal string")
        path_value = value
    return Path(path_value) if path_value is not None else None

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
                  console_log=None,engine_exit=None,fresh_log=False)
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
            root = (engine_resolver or engine_root)(args.ue_root,config_path)
        except (ValueError,OSError) as exc:
            return finish(3,'NOT_ASSESSED','engine configuration: '+str(exc))
        if root is None:
            return finish(3,'NOT_ASSESSED','no engine')
        executable=Path(root).resolve()/'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
        if not executable.is_file():
            return finish(3,'NOT_ASSESSED','no engine executable at '+str(executable))
        log_dir=Path(args.log_dir).resolve() if args.log_dir else project.parent/'Saved/CCGSValidation'
        log=log_dir/('ue-'+uuid.uuid4().hex+'.log')
        console=log.with_suffix('.console.log')
        command=[str(executable),str(project),'-run='+commandlet,'-unattended',*extra_flags,
                 '-nosplash','-NullRHI','-abslog='+str(log)]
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

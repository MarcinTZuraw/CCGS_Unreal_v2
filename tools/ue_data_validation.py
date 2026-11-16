#!/usr/bin/env python3
"""Local UE DataValidation runner; stdlib, fail-closed until checked counts calibrated.

Diagnostic run/parse never emit quality PASS. check-metadata has a separate
supplied-metadata-only verdict with computed rule coverage (not UE attestation).
0: PASS (metadata-only, or preparation-only dry-run), 1: explicit
validation failure, 2: usage/policy error, 3: NOT ASSESSED. A dry-run returns
0 for command preparation and explicitly does NOT report asset quality PASS.
Windows runtime / custom-validator positive-negative integration are PENDING.
The canonical project policy is NOT an output sandbox: --log-dir is a caller-
selected destination and UE may write caches/temp elsewhere. Review all output
paths/environment separately before any runtime integration.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import ue_cmd_common as common
from ue_cmd_common import inside, windows_scratch_contract, engine_root


def parse_text(text):
    """Only completion/start patterns observed in real 5.7.4 smoke are trusted.

    'Starting to validate N assets' is ENUMERATION, not checked coverage.
    No checked-count pattern or positive/negative custom-validator log has been
    calibrated. Therefore this version deliberately has NO quality-PASS branch.
    Severity tests below are synthetic contracts, not UE failure calibration.
    """
    # Shared tokenizer preserves opaque payloads and the smoke-derived prefix.
    records = [(row['line'],row['category'],row['severity'],row['message'])
               for row in common.ue_records(text)]
    completions = common.completion_lines(text)
    starts = [pos for pos, category, severity, message in records
              if category == "LogInit" and severity in (None, "Display")
              and message == "Executing Class /Script/DataValidation.DataValidationCommandlet"]
    summaries = [pos for pos, category, severity, message in records
                 if category == "LogInit" and severity == "Display"
                 and re.fullmatch(r"Success - [0-9]+ error\(s\), [0-9]+ warning\(s\)", message)]
    enumerations = []
    for pos, category, severity, message in records:
        if category == "LogContentValidation" and severity == "Display":
            match = re.fullmatch(r"Starting to validate ([0-9]+) assets(?: \([0-9]+ associated objects such as actors\))?", message)
            if match:
                enumerations.append((pos, int(match[1])))
    if any(len(markers) != 1 for markers in (starts, completions, summaries, enumerations)):
        return 3, "NOT ASSESSED - missing/ambiguous commandlet run or truncated log"
    started, completed, summary = starts[0], completions[0], summaries[0]
    enumerated, asset_count = enumerations[0]
    if not started < enumerated < summary < completed:
        return 3, "NOT ASSESSED - contradictory commandlet marker chronology"
    if asset_count == 0:
        return 3, "NOT ASSESSED - zero assets; no checked coverage"
    errors = [(pos, category, message) for pos, category, severity, message in records
              if severity in ("Error", "Fatal")]
    if any(category != "LogContentValidation" or not message.strip()
           for pos, category, message in errors):
        return 3, "NOT ASSESSED - engine/non-validation error; inspect log"
    if any(not enumerated < pos < summary for pos, category, message in errors):
        return 3, "NOT ASSESSED - validation error outside the unambiguous run interval"
    if errors:
        return 1, "FAIL - explicit ContentValidation error (severity contract; integration uncalibrated)"
    return 3, "NOT ASSESSED - commandlet smoke completed; actual checked asset count uncalibrated"


def parse_log(path):
    try:
        return parse_text(Path(path).read_text(encoding="utf-8-sig", errors="replace"))
    except OSError as exc:
        return 3, "NOT ASSESSED - log unavailable: %s" % exc


def run(args):
    execution = common.execute(args, 'DataValidation',
        Path(__file__).resolve().parent.parent / 'project.yaml',
        engine_resolver=engine_root, extra_flags=('-nop4',))
    artifacts=('\nLog: '+execution['log']+'\nConsole: '+execution['console_log']) if execution['log'] else ''
    if execution['state'] == 'EXECUTED':
        rc,message=parse_log(execution['log'])
        return rc,message+artifacts
    message=execution['message']
    if execution['exit_code'] == 3:
        message='NOT ASSESSED - '+message
    elif execution['exit_code'] == 2:
        message='USAGE - '+message
    return execution['exit_code'],message+artifacts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("run")
    p.add_argument("--uproject", required=True)
    p.add_argument("--ue-root")
    p.add_argument("--allow-project", help="Exact selected .uproject, never a directory")
    p.add_argument("--log-dir", help="Caller-selected log output; NOT confined by project opt-in or sandboxed")
    p.add_argument("--timeout", type=float, default=300)
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("parse")
    p.add_argument("--log", required=True)
    p = sub.add_parser("check-metadata", help="Opt-in checks of supplied normalized metadata only")
    p.add_argument("--report", required=True)
    p.add_argument("--profile", required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)
    if args.action == "check-metadata":
        import json
        from mesh_metadata import check_files
        rc, assessment = check_files(args.report, args.profile)
        print(json.dumps(assessment, ensure_ascii=False, sort_keys=True))
        return rc
    try:
        rc, message = parse_log(args.log) if args.action == "parse" else run(args)
    except (OSError, ValueError, RuntimeError) as exc:
        rc, message = 3, "NOT ASSESSED - filesystem/configuration error: %s" % exc
    print(message)
    return rc


if __name__ == "__main__":
    sys.exit(main())

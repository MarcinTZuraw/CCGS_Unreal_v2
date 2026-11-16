#!/bin/bash
# Claude Code PreToolUse hook: file-lock guard (spec docs/TEAM-SYSTEM-SPEC.md 5.4-5.6).
#   guard      (matcher Write|Edit|MultiEdit|NotebookEdit and MCP write tools)  blocks (exit 2) an edit to a file another
#              agent holds a LIVE lock on, and an edit to a protected path (secrets, key files, .git internals;
#              tools/locks.py protected) without an own lock.
#   guard-bash (matcher Bash|PowerShell)       blocks bulk deletes (find -delete, find -exec rm, xargs rm), git push --force /
#              reset --hard / clean -f, and SHELL WRITES onto such paths: redirection > >>, tee, sed -i, perl -i, cp/mv/install,
#              rm, dd of=, truncate, Set-Content/Out-File/Copy-Item/Move-Item/Remove-Item, git mv/rm/restore/checkout --,
#              $(...)/backtick bodies, bash -c / powershell -Command / cmd /c, inline `python -c`/`node -e` writes.
#              Best-effort text scan: variables, aliases, scripts and programs that write files are NOT seen.
# HONEST LIMITATION: it can only BLOCK lock/protected-path findings when it knows the caller (hook field agent_type, or
#   env CCGS_AGENT=<agent>). With an unidentified caller those findings are advisory only.
# FAIL-CLOSED (v1.3.0 draft): no Python >= 3.8, no tools/locks.py, an unreadable payload or a crash of locks.py => exit 2
#   (the tool call is blocked, the reason goes to stderr). settings.json also sets "onFailure": "block" (Claude Code
#   v2.1.295+) so a hook that cannot start or times out blocks too. Deliberate bypass: CCGS_LOCK_MODE=off.
# Env: CCGS_LOCK_MODE = block (default) | warn | require | off;  CCGS_PROTECTED_MODE = block (default) | warn | off.
# Input: JSON on stdin. Logic: tools/locks.py guard | guard-bash.
# CCGS_LOCK_MODE=off skips the lock checks and the fail-closed rule (any problem => exit 0), but tools/locks.py still runs
# when it can: responsibility boundaries and the truth check apply to an identified caller even then
# (CCGS_BOUNDARY_MODE=off / CCGS_TRUTH_MODE=off skip only their own check; spec TEAM-SYSTEM-SPEC 5.4, locks.py guard).
OFF=0
case "${CCGS_LOCK_MODE:-}" in [Oo][Ff][Ff]) OFF=1 ;; esac   # builtins only: works even with an empty PATH
ROOT="${CLAUDE_PROJECT_DIR:-$(pwd -W 2>/dev/null || pwd)}"
if [ ! -f "$ROOT/tools/locks.py" ]; then
  [ "$OFF" = 1 ] && exit 0
  echo "lock-guard: $ROOT/tools/locks.py not found - blocked (fail-closed). Restore the kit (python tools/team-init.py) or set CCGS_LOCK_MODE=off deliberately." >&2
  exit 2
fi
for PY in python py python3; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    "$PY" "$ROOT/tools/locks.py" --root "$ROOT" "${1:-guard}"
    RC=$?
    case "$RC" in
      0|2) exit "$RC" ;;
      *) [ "$OFF" = 1 ] && exit 0
         echo "lock-guard: tools/locks.py ${1:-guard} failed with exit code $RC - blocked (fail-closed). Set CCGS_LOCK_MODE=off to bypass deliberately." >&2
         exit 2 ;;
    esac
  fi
done
[ "$OFF" = 1 ] && exit 0
echo "lock-guard: Python >= 3.8 not found - blocked (fail-closed); the lock guard cannot run. Install Python 3.8+ or set CCGS_LOCK_MODE=off deliberately." >&2
exit 2

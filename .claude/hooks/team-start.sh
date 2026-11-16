#!/bin/bash
# Claude Code SessionStart hook: points the session to /day-start and refreshes previous-day memory.
# Cheap and fail-open: removes expired locks, regenerates production/memory/previous-day.md when it is
# not for today, prints a short banner (incl. whether the lock guard can identify the caller: without
# CCGS_AGENT / agent_type it is advisory only). Never reads stdin.
ROOT="${CLAUDE_PROJECT_DIR:-$(pwd -W 2>/dev/null || pwd)}"
[ -f "$ROOT/tools/team.py" ] || exit 0
for PY in python py python3; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    "$PY" "$ROOT/tools/team.py" --root "$ROOT" brief --refresh 2>/dev/null
    # toolchain registry (spec 17): one line, silent when nothing is missing
    [ -f "$ROOT/tools/toolchain.py" ] && "$PY" "$ROOT/tools/toolchain.py" --root "$ROOT" brief 2>/dev/null
    exit 0
  fi
done
echo "=== Team system === Python >= 3.8 not found: team tooling and the lock guard are INACTIVE (fail-open); locks are cooperative only."
exit 0

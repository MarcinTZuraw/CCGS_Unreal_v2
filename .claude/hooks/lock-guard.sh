#!/bin/bash
# Claude Code PreToolUse hook (matcher: Write|Edit|MultiEdit): file-lock guard.
# Blocks (exit 2) an edit to a file that another agent holds a LIVE lock on.
# Advisory only when the caller cannot be identified. Fail-open: any problem => exit 0.
# Modes via env CCGS_LOCK_MODE: block (default) | warn | require | off.
# Argument: guard (default, Write/Edit) or guard-bash (Bash/PowerShell bulk-delete block).
# Input: JSON on stdin (tool_input.file_path, agent_type). Logic: tools/locks.py guard.
ROOT="${CLAUDE_PROJECT_DIR:-$(pwd -W 2>/dev/null || pwd)}"
[ -f "$ROOT/tools/locks.py" ] || exit 0
for PY in python py python3; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    exec "$PY" "$ROOT/tools/locks.py" --root "$ROOT" "${1:-guard}"
  fi
done
exit 0

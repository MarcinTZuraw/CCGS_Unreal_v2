#!/usr/bin/env bash
# PreToolUse: hard security rules (logic in guard-paths.py). No Python => BLOCK shell commands (fail-closed for Bash/PowerShell).
HERE=$(cd "$(dirname "$0")" && pwd); IN=$(cat)
for PY in python py python3; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c "import sys" >/dev/null 2>&1; then
    printf '%s' "$IN" | "$PY" "$HERE/guard-paths.py"; exit $?
  fi
done
case "$IN" in *'"command"'*) echo "BLOCKED: Python is missing, guard-paths cannot check the command." >&2; exit 2;; esac
exit 0

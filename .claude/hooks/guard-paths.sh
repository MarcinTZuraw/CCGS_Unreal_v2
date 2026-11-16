#!/usr/bin/env bash
# PreToolUse: twarde reguły bezpieczeństwa (logika w guard-paths.py). Brak Pythona => BLOKADA poleceń powłoki (fail-closed dla Bash/PowerShell).
HERE=$(cd "$(dirname "$0")" && pwd); IN=$(cat)
for PY in python py python3; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c "import sys" >/dev/null 2>&1; then
    printf '%s' "$IN" | "$PY" "$HERE/guard-paths.py"; exit $?
  fi
done
case "$IN" in *'"command"'*) echo "ZABLOKOWANE: brak Pythona, guard-paths nie może sprawdzić polecenia." >&2; exit 2;; esac
exit 0

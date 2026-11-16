#!/usr/bin/env bash
# Launcher: tools/locks.py (finds python3/python/py that is >= 3.8). Usage: bash tools/locks.sh <locks.py arguments...>
D=$(cd "$(dirname "$0")" && pwd)
for PY in python3 python py; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
    exec "$PY" "$D/locks.py" "$@"
  fi
done
echo "python >= 3.8 not found" >&2
exit 2

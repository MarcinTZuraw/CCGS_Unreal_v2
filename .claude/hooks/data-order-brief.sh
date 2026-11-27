#!/bin/bash
# Claude Code SubagentStart hook: tells the starting agent what it may write and what it must read first
# (tools/data_order.py via `python tools/team.py owner hook`): the author's scenario and its approved scenario_version,
# PROJECT_TRUTH.md, the agent's own paths from .claude/docs/scenario/scenario-pipeline.yaml, and whether each of its
# stages is open. Output: hookSpecificOutput.additionalContext (JSON on stdout). Never blocks: every failure exits 0.
# Enforcement itself is in lock-guard.sh (locks.py guard / guard-bash) and step.py begin, not here.
ROOT="${CLAUDE_PROJECT_DIR:-$(pwd -W 2>/dev/null || pwd)}"
[ -f "$ROOT/tools/team.py" ] || exit 0
for PY in python py python3; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    "$PY" "$ROOT/tools/team.py" --root "$ROOT" owner hook 2>/dev/null
    exit 0
  fi
done
exit 0

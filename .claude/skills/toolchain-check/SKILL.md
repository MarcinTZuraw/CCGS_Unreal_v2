---
name: toolchain-check
description: "Read-only report of hooked-up asset programs — unassigned categories, programs waiting for login, agents blocked (SPEC v1.2 §17)."
argument-hint: "[--strict] [agent:<name>] [category:<name>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python tools/toolchain.py *), Bash(python3 tools/toolchain.py *), Bash(py tools/toolchain.py *)
model: haiku
---

# Toolchain Check

Read-only. Never changes the registry.

## Steps
1. `python tools/toolchain.py validate` — exit 1 means the registry is inconsistent; show the errors and stop.
2. `python tools/toolchain.py report` (add `--strict` when the argument says so; exit 3 then means something is missing).
3. With `agent:<name>` and `category:<name>`: `python tools/toolchain.py require --agent <name> --category <category>` (exit 0 ready, 3 not ready).
4. Summarise in at most 10 lines: unassigned categories, programs awaiting login, blocked agents, paid programs worth a payment reminder (reminder only, never a blocker).
5. If anything is missing, tell the producer to run `/toolchain-setup`; agents hit by a missing program must follow `.claude/rules/toolchain-protocol.md` (do not start, log a gap, message the producer).

## Result
`COMPLETE` when the report was produced, `BLOCKED` when the registry could not be read.

## Next step
Recommended next: `/toolchain-setup` (producer) or `/team-status`.

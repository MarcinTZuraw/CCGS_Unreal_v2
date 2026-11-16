---
name: toolchain-check
description: "Quick read-only report of missing program hook-ups for asset creation: unassigned categories, logins not confirmed, agents that cannot work."
owners: [devops-engineer, tools-programmer]
argument-hint: "[agent:<name>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python tools/toolchain.py *), Bash(python3 tools/toolchain.py *), Bash(py tools/toolchain.py *)
model: haiku
---

# Toolchain Check

Read-only quick report for the producer. Same format and checks for Unreal and Godot.

## Steps
1. `python tools/toolchain.py validate` (report its errors verbatim).
2. `python tools/toolchain.py report` (or `report --json`).
3. With `agent:<name>`, run `python tools/toolchain.py require --agent <name> --category <c> --quiet` for each category in that agent's `tools` field in `production/team/hierarchy.json` and list the exit codes.
4. Report in under 20 lines: unassigned categories, categories waiting for login, agents blocked, paid programs (reminder only), and the single next action.

## Result
`COMPLETE` when everything is ready or declined, `BLOCKED` when something is missing (the producer runs `/toolchain-setup`), `NOT ASSESSED` for what could not be read.

## Rules
Read-only: never runs `assign`, `login-confirm`, `login-reset` or `decline`, never edits files.

## Next step
Recommended next: `/toolchain-setup` when anything is missing, otherwise `/day-start`.

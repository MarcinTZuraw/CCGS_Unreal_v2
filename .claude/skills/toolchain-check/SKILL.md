---
name: toolchain-check
description: "Quick read-only report of missing program hook-ups for asset creation: unassigned categories, logins not confirmed, agents that cannot work. MUST use when the toolchain (engine, compilers, SDKs, tools) must be checked."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the toolchain (engine, compilers, SDKs, tools) must be checked.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. `python tools/toolchain.py validate` (report its errors verbatim).
3. `python tools/toolchain.py report` (or `report --json`).
4. With `agent:<name>`, run `python tools/toolchain.py require --agent <name> --category <c> --quiet` for each category in that agent's `tools` field in ...
5. Report in under 20 lines: unassigned categories, categories waiting for login, agents blocked, paid programs (reminder only), and the single next ...
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER report a tool present without running its version command.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the `python tools/toolchain.py validate` output and version list.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Engine install matches the pin
- [ ] Compiler and SDK versions are recorded
- [ ] Missing tools are listed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Applies when `engine.version` is 5.7: every build, log, test run or capture MUST come from the 5.7.4 install. |
| 5.8.4 | Applies when `engine.version` is 5.8: every build, log, test run or capture MUST come from the 5.8.4 install. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->

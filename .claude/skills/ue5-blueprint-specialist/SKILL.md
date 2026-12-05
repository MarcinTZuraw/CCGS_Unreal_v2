---
name: ue5-blueprint-specialist
description: "Repeatable Blueprint procedure (UE5_BLUEPRINT_SPECIALIST) plus Blueprint technique: classes, Event Graph, Cast, Interfaces, Dispatchers, BP/C++ boundary. Use when editing a Blueprint or graph. Replaces ue-blueprints."
license: MIT
compatibility: Claude Code project skill. The consent script needs Python 3. The procedure also works by reading the settings header.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/ue5-blueprint-specialist/scripts/consent.py)
  - Bash(python3 .claude/skills/ue5-blueprint-specialist/scripts/consent.py *)
metadata:
  package: UE5_BLUEPRINT_SPECIALIST
owners: [ue-blueprint-specialist, gameplay-programmer]
aliases: [ue-blueprints]
source: CCGS_Unreal_v2
---

# UE5_BLUEPRINT_SPECIALIST

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Procedure package for Blueprint graphs. It does not create an asset that is not in the project.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Blueprints Visual Scripting" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.7)). 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Blueprints Visual Scripting" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.8)). 5.8: local variables can no longer reuse a member variable name (5.8 release notes; see references/blueprints-guide.md). 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Procedure

1. Read `PROJECT_TRUTH.md` and run `python tools/team.py truth check` if you have Bash. Without Bash read the file and do not treat a hash mismatch as a fact.
2. Take the pattern from [references/blueprints-guide.md](references/blueprints-guide.md) and the skill `ue-bp-cpp-boundary`. Read them when you lay out a graph. Do not invent an asset.
3. Show the graph change and wait for the user's consent before you write `Content/Blueprints/`.
4. Check consent for a script and a compile with `scripts/consent.py` when Bash is available. Without Bash read `Plugins/UnrealClaude/Source/UnrealClaude/Public/UnrealClaudeSettings.h` and confirm `bAutoApproveScripts = false`. Details: [references/consent.md](references/consent.md).
5. C++ the graph needs goes to the C++ owner (`ue5-cpp-programmer`). Do not add a silent class.
6. A missing behavior description is a gap, not a new node.

## What this package does not do

It does not turn on auto-approve. It does not expose `execute_script` or `run_console_command`. It does not change the pins (UE 5.7.4 and UE 5.8.4).

## Merged knowledge (2026-11-16)

`ue-blueprints` is merged into this package and remains an alias of `ue5-blueprint-specialist` (catalog `aliases`). For Blueprint technique (Blueprint Classes vs Level Blueprint, Event Graph, Cast, Interfaces, Event Dispatchers, event-driven patterns, compile and validation checks) read [references/blueprints-guide.md](references/blueprints-guide.md) and [references/communication.md](references/communication.md) (adapted from awesome-gamedev-agent-skills `unreal-blueprints`, Apache-2.0; notice in the file header and `docs/third-party-licenses/`). The procedure above still runs first.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Blueprint classes, graphs, interfaces or dispatchers are designed or edited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read `PROJECT_TRUTH.md` and run `python tools/team.py truth check` if you have Bash. Without Bash read the file and do not treat a hash mismatch ...
3. Take the pattern from [references/blueprints-guide.md](references/blueprints-guide.md) and the skill `ue-bp-cpp-boundary`. Read them when you lay out a graph. Do not ...
4. Show the graph change and wait for the user's consent before you write `Content/Blueprints/`.
5. Check consent for a script and a compile with `scripts/consent.py` when Bash is available. Without Bash read ...
6. C++ the graph needs goes to the C++ owner (`ue5-cpp-programmer`). Do not add a silent class.
7. A missing behavior description is a gap, not a new node.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put heavy per-tick logic in Blueprint without measuring it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets with zero Blueprint compile errors for the touched Blueprints and `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>.Functional;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed for the behaviour.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Communication uses interfaces or dispatchers instead of hard casts where possible
- [ ] Graphs are readable and commented
- [ ] Tick usage is justified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Blueprints Visual Scripting" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.7)). 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Blueprints Visual Scripting" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.8)). 5.8: local variables can no longer reuse a member variable name (5.8 release notes; see references/blueprints-guide.md). 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.8.4: 5.8: local variables can no longer reuse a member variable name (5.8 release notes; see references/blueprints-guide.md).
- 5.7.4: no 5.7.4-only pitfall was found in the pin check; anything described only for 5.8 is NOT available on 5.7.4.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->

---
name: npc-ai-engineer
description: "Repeatable NPC AI procedure (NPC_AI_ENGINEER). Use when implementing NPC behavior, perception, navigation, or behavior trees. Audio paths need an audio-director agreement."
license: MIT
compatibility: Claude Code project skill. The audio-path script needs Python 3.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/npc-ai-engineer/scripts/audio_path.py)
  - Bash(python3 .claude/skills/npc-ai-engineer/scripts/audio_path.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
  - Bash(python tools/locks.py *)
  - Bash(python3 tools/locks.py *)
metadata:
  package: NPC_AI_ENGINEER
owners: [ai-programmer]
source: CCGS_Unreal_v2
---

# NPC_AI_ENGINEER

Procedure package for NPC AI. It does not add characters or lines that are not in the approved state.

## Procedure

1. Read `PROJECT_TRUTH.md` and run `python tools/team.py truth check`. This file has no approved NPC behavior.
2. Read the existing behavior document. Absence is a gap, not a new NPC.
3. Before you touch an audio path, run `scripts/audio_path.py --path <path>`. Without an agreement file from `audio-director` the write stops. Paths and the reason: [references/audio.md](references/audio.md).
4. Do not edit audio so that an NPC "starts talking".
5. Lock `src/ai/` before editing your own code.
6. Skills `ue-behavior-trees` and `disc-game-ai` describe technique. They are not consent for a new character.

## What this package does not do

It does not invent a behavior tree, lines, or an engine pin. It does not close a gap without `--source`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when NPC behaviour, perception, navigation or behavior trees are implemented in the project.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read `PROJECT_TRUTH.md` and run `python tools/team.py truth check`. This file has no approved NPC behavior.
3. Read the existing behavior document. Absence is a gap, not a new NPC.
4. Before you touch an audio path, run `scripts/audio_path.py --path <path>`. Without an agreement file from `audio-director` the write stops. Paths and the reason: ...
5. Do not edit audio so that an NPC "starts talking".
6. Lock `src/ai/` before editing your own code.
7. Skills `ue-behavior-trees` and `disc-game-ai` describe technique. They are not consent for a new character.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER bypass the AI controller or navigation system with teleporting or scripted cheats.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the implemented AI assets/code, AI debugger captures and the scenario test results.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Perception and navigation are tested in the target level
- [ ] AI cost per NPC is measured
- [ ] Failure cases (no path, lost target) are handled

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

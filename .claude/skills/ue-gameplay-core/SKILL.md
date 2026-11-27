---
name: ue-gameplay-core
description: "Gameplay core loop via Gameplay Ability System when allowlisted. Use when designing attributes/abilities/effects on UE 5.7.4/5.8.4 without inventing catalogue examples."
owners: [ue-gas-specialist, gameplay-programmer, systems-designer]
argument-hint: "[plan|execute|audit]"
user-invocable: false
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Bash(python tools/ue_engine_path.py *), Bash(py tools/ue_engine_path.py *), Bash(python tools/ask.py *), Bash(py tools/ask.py *)
model: sonnet
---

# ue-gameplay-core

**Responsible agents:** `ue-gas-specialist`, `gameplay-programmer`, `systems-designer`.
Unreal-only AAA workflow pack. Pins: **5.7.4** and **5.8.4**. Runner: `python tools/ue_run.py` (new, build, python, test, package, launch, shot). Editor bridge: on 5.8.4 the built-in MCP server ([docs/UNREAL-MCP-58.md](../../../docs/UNREAL-MCP-58.md)); on 5.7.4 headless editor Python through `tools/ue_run.py python`; UnrealClaude is optional (auto-approve stays false).

## Availability per engine pin

| Pin | Status |
|---|---|
| 5.7.4 | GameplayAbilities present in inventory. PROJECT_TRUTH currently states the plugin stays disabled until directorate enables it. |
| 5.8.4 | Same. GameplayTags module availability differs by line — verify before claiming. |

## Required plugins (allowlist gate)

The allowlist is the `engine_plugins` list for the active pin in `project.yaml` (`ue_5_7_4` / `ue_5_8_4`).

- `GameplayAbilities`

If `project.yaml` `engine_plugins` has no list for the active pin, propose this pack's plugins to the owner: `python tools/ask.py ask --section engine_plugins --question "Enable <plugins> for <pin>?" --by <agent> --why "<pack> needs them"`. After the owner approves, write the list to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then continue. Until then produce the plan and gaps only; never enable a plugin or invent Content without that approval.

## Deep skills (consult, do not duplicate)

- `ue-gas-setup`
- `ue-cpp-gameplay-tags-messaging`
- `ue-replication-audit`

## Before you start

1. Read `docs/engine-reference/unreal/VERSION.md` and the `engine_plugins` list for the pin in `project.yaml`.
2. `python tools/ue_engine_path.py` → must be CONSISTENT.
3. Lock edit paths: `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
4. Missing design facts → `python tools/ask.py` / `/gap-fill`. Never invent.

## Steps

1. Read PROJECT_TRUTH GAS section and `docs/GAS-POLECENIA.md`. If truth says disabled → output enablement ADR request; do not enable.
2. When allowlisted: attribute set ownership, tags, GE/GA boundaries via `/ue-gas-setup`.
3. Never stamp AS_Character, example abilities, or cfa catalogue assets.
4. Replication: server authority checklist via `/ue-replication-audit` if net play is in scope (else N/A).
5. Evidence: pin, allowlist status, ability/attribute table (names only from task card / design docs).

## Output

GAS readiness report + enablement gate status + gaps.

## Next step

Hand the verdict to the reviewer in `hierarchy.json`. For packaging claims use `/ue-build-package`.

## AAA quality gate (Unreal-only)

- Pins: Unreal Engine **5.7.4** and **5.8.4** only (`project.yaml` `engine.version`).
- No multi-engine fallbacks. Owners and reviewers come from `production/team/hierarchy.json`.
- UnrealClaude script auto-approve stays **false**; editor actions require consent.
- Evidence required for done: files, logs, or `python tools/step.py ok` proof.
- Performance: respect budgets in `docs/standards/performance-budgets.md` when claiming PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when auditing or planning the gameplay core loop against GAS gates and PROJECT_TRUTH.

### 2. Mandatory steps (in order)

1. Resolve the pin; stop unless CONSISTENT.
2. Read PROJECT_TRUTH GAS stance; if GameplayAbilities is off, produce a gate report only — do not enable the plugin.
3. Map core loop systems (damage, attributes, tags) to existing design docs; log gaps instead of inventing.
4. Cross-check with `/ue-gas-setup` only when directorate opens GAS.
5. Emit gate verdict with Required evidence.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable GameplayAbilities without PROJECT_TRUTH change.
- NEVER invent attribute sets or gameplay tags from uninstalled catalogues.
- NEVER stamp PASS on a blocked GAS path.

### 4. Definition of Done (evidence required)

- Required evidence: PROJECT_TRUTH citation for GAS, pin check, and gate table with PASS/FAIL/NOT ASSESSED per subsystem.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] GAS stance cited
- [ ] No illegal enable
- [ ] Loop systems mapped
- [ ] Gaps logged

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | GAS workflow blocked while allowlist excludes GameplayAbilities; gate docs only. |
| 5.8.4 | Same gate; Layer B Mass not a substitute for GAS. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: treating GameplayTags engine module as full GAS.
- 5.8.4: assuming Chooser/Mass replace attributes on 5.7.4.

### 8. Sources

- CCGS-authored skill (this repository)
- `project.yaml` (`engine_plugins`)
- `tools/ue_run.py`
- `docs/engine-reference/unreal/VERSION.md`
- `tools/ue_engine_path.py`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/?application_version=5.8
<!-- skill-contract:end -->


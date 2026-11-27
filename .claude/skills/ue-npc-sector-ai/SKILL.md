---
name: ue-npc-sector-ai
description: "NPC and sector AI pack: StateTree, SmartObjects, GameplayBehaviors/Interactions, SignificanceManager. Use when budgeting NPC ticks and sector behaviours on UE 5.7.4/5.8.4."
owners: [ai-programmer, gameplay-programmer, performance-analyst]
argument-hint: "[plan|execute|audit]"
user-invocable: false
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Bash(python tools/ue_engine_path.py *), Bash(py tools/ue_engine_path.py *), Bash(python tools/ask.py *), Bash(py tools/ask.py *)
model: sonnet
---

# ue-npc-sector-ai

**Responsible agents:** `ai-programmer`, `gameplay-programmer`, `performance-analyst`.
Unreal-only AAA workflow pack. Pins: **5.7.4** and **5.8.4**. Runner: `python tools/ue_run.py` (new, build, python, test, package, launch, shot). Editor bridge: on 5.8.4 the built-in MCP server ([docs/UNREAL-MCP-58.md](../../../docs/UNREAL-MCP-58.md)); on 5.7.4 headless editor Python through `tools/ue_run.py python`; UnrealClaude is optional (auto-approve stays false).

## Availability per engine pin

| Pin | Status |
|---|---|
| 5.7.4 | StateTree, SmartObjects/Behaviors/Interactions, SignificanceManager, AISupport present. MassGameplay Layer B → NOT ASSESSED on 5.7.4. |
| 5.8.4 | Same; MassGameplay may be used only if Layer B allowlisted. |

## Required plugins (allowlist gate)

The allowlist is the `engine_plugins` list for the active pin in `project.yaml` (`ue_5_7_4` / `ue_5_8_4`).

- `StateTreeModule`
- `GameplayBehaviorsModule`
- `GameplayInteractionsModule`
- `GameplayBehaviorSmartObjectsModule`
- `SignificanceManager`
- `AISupportModule`
- `EnvironmentQueryEditor`

If `project.yaml` `engine_plugins` has no list for the active pin, propose this pack's plugins to the owner: `python tools/ask.py ask --section engine_plugins --question "Enable <plugins> for <pin>?" --by <agent> --why "<pack> needs them"`. After the owner approves, write the list to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then continue. Until then produce the plan and gaps only; never enable a plugin or invent Content without that approval.

## Deep skills (consult, do not duplicate)

- `ue-cpp-state-trees`
- `ue-smart-objects`
- `ue-behavior-trees`
- `ue-mass-ai`
- `npc-ai-engineer`

## Before you start

1. Read `docs/engine-reference/unreal/VERSION.md` and the `engine_plugins` list for the pin in `project.yaml`.
2. `python tools/ue_engine_path.py` → must be CONSISTENT.
3. Lock edit paths: `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
4. Missing design facts → `python tools/ask.py` / `/gap-fill`. Never invent.

## Steps

1. Pin + allowlist. Sector count is NOT approved in PROJECT_TRUTH — never invent eight sectors.
2. NPC decision: StateTree vs BehaviorTree — `/ue-cpp-state-trees` / `/ue-behavior-trees`.
3. World interaction: SmartObjects + GameplayInteractions via `/ue-smart-objects`.
4. Budget: SignificanceManager buckets; document tick rates; hand perf claims to `performance-analyst`.
5. Crowds: `/ue-mass-ai` only on 5.8.4 with Layer B allowlist; else NOT ASSESSED.
6. EQS/AISupport for queries — editor-only tools do not ship in cooked game without runtime module proof.

## Output

NPC/AI architecture + significance budget table + verdict.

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

You MUST use this skill when NPC sector AI using StateTree, SmartObjects, or SignificanceManager is planned or audited.

### 2. Mandatory steps (in order)

1. Resolve the pin; stop unless CONSISTENT.
2. Confirm StateTree/SmartObjects/SignificanceManager against allowlist for the active pin.
3. Map NPC behaviors to existing design cards; do not invent sector lists.
4. Link `/ue-smart-objects` and `/ue-cpp-state-trees` for deep work.
5. Produce AI plan with plugin evidence.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent an eight-sector list into PROJECT_TRUTH.
- NEVER enable MassGameplay on 5.7.4 as Layer B without task card.
- NEVER ship AI without significance budget note.

### 4. Definition of Done (evidence required)

- Required evidence: plugin allowlist status, behavior-to-card mapping, and significance note; FAIL if sectors are invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugins checked
- [ ] No invented sectors
- [ ] SmartObjects linked
- [ ] Significance noted

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | StateTree/SmartObjects/SignificanceManager when on allowlist. |
| 5.8.4 | Same; MassGameplay only if Layer B task authorizes on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: using Behavior Tree names as if they were StateTree assets.
- 5.8.4: enabling Mass on 5.7.4 without NOT ASSESSED.

### 8. Sources

- CCGS-authored skill (this repository)
- `project.yaml` (`engine_plugins`)
- `tools/ue_run.py`
- `docs/engine-reference/unreal/VERSION.md`
- `tools/ue_engine_path.py`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/?application_version=5.8
<!-- skill-contract:end -->


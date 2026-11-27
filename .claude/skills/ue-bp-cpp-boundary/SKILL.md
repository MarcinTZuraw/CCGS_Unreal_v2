---
name: ue-bp-cpp-boundary
description: "Decide and enforce the Blueprint/C++ boundary - what stays native, what becomes a data-only Blueprint, how to expose C++ (UFUNCTION/UPROPERTY specifiers, native events. MUST use when the split between Blueprint and C++ must be decided or enforced."
owners: [ue-blueprint-specialist, lead-programmer, gameplay-programmer]
argument-hint: "[system-or-class]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-bp-cpp-boundary

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

> **Knowledge reference (merged 2026-11-16):** the nested CCGS line shipped a non-invocable knowledge skill with this same name. Its full text, including its source and licence header, is kept unchanged in `references/knowledge.md` in this folder. Read it as background; this SKILL.md stays the procedure.

**Responsible agents:** `ue-blueprint-specialist`, `unreal-specialist`, `gameplay-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Exposing C++ to Blueprints" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/exposing-cplusplus-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.7)). 5 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Exposing C++ to Blueprints" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/exposing-cplusplus-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.8)). 5 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Inventory.** List the C++ classes of the system (`UCLASS` in `Source/`) and the Blueprint assets that derive from them (`Content/**/BP_*.uasset`, `WBP_*`, `ABP_*` by name; parent classes come from the C++ side or from the editor MCP when it is available - otherwise `NOT ASSESSED - Blueprint parents not readable from files`).
2. **Classify each piece** with this default split, and record every exception with a reason:
   - **C++:** base classes and frameworks, replicated state, per-frame or per-entity logic, math/containers-heavy code, anything used by more than one Blueprint, anything that must be unit-tested.
   - **Data-only Blueprint subclass:** tuning values, asset references, component configuration, per-variant differences.
   - **Blueprint graph:** level/event scripting, prototyping, UI layout glue, one-off cinematics triggers, animation graph hookups.
3. **Check the exposure surface of the C++ API.**
   - `UFUNCTION(BlueprintCallable|BlueprintPure|BlueprintImplementableEvent|BlueprintNativeEvent, Category="...")` - every exposed member has a `Category`; `BlueprintPure` has no side effects; use `BlueprintNativeEvent` (with `_Implementation`) when C++ supplies a default.
   - `UPROPERTY(EditDefaultsOnly|EditAnywhere|BlueprintReadOnly|BlueprintReadWrite)` - least permissive specifier that works; `meta=(AllowPrivateAccess="true")` for private members; structs/enums exposed with `BlueprintType` (enums `uint8`).
   - Delegates: `DECLARE_DYNAMIC_MULTICAST_DELEGATE*` + `BlueprintAssignable`; latent/async work as `UBlueprintAsyncActionBase` or a latent function, not as a Tick-polled Blueprint loop.
   - Interfaces: `UINTERFACE(BlueprintType)` with `BlueprintNativeEvent` functions; call through `Execute_` wrappers.
4. **Blueprint hygiene.** No hard-reference chains from a base Blueprint to heavy assets (use soft references, `/ue-asset-pipeline`); Event Tick off by default; no casts to concrete gameplay Blueprints from low-level code (use interfaces or C++ base classes); BP nativization does not exist in UE5 - hot BP logic is migrated by hand.
5. **Produce the boundary list:** table class/feature, current home, target home, reason, migration cost (S/M/L), owner. Large moves are proposed as an ADR (`/architecture-decision`), not executed silently.

## Output
The table, a count of violations per rule, verdict. Hand the migration tasks to `gameplay-programmer` via `/handoff`.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-cpp-conventions`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the split between Blueprint and C++ must be decided or enforced.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Inventory. List the C++ classes of the system (`UCLASS` in `Source/`) and the Blueprint assets that derive from them (`Content//BP_*.uasset`, ...
3. Classify each piece with this default split, and record every exception with a reason:
4. Check the exposure surface of the C++ API.
5. Blueprint hygiene. No hard-reference chains from a base Blueprint to heavy assets (use soft references, `/ue-asset-pipeline`); Event Tick off by ...
6. Produce the boundary list: table class/feature, current home, target home, reason, migration cost (S/M/L), owner. Large moves are proposed as an ADR ...
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER expose C++ to Blueprint without the right UFUNCTION/UPROPERTY specifiers.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0, then `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets for the Blueprint that calls the exposed API.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Performance-critical code is native
- [ ] Designer-tunable values are exposed as data
- [ ] Exposed API is documented

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Exposing C++ to Blueprints" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/exposing-cplusplus-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.7)). 5 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Exposing C++ to Blueprints" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/exposing-cplusplus-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.8)). 5 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exposing-cplusplus-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exposing-cplusplus-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->

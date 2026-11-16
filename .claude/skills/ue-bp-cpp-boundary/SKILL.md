---
name: ue-bp-cpp-boundary
description: "Decide and enforce the Blueprint/C++ boundary - what stays native, what becomes a data-only Blueprint, how to expose C++ (UFUNCTION/UPROPERTY specifiers, native events, async actions)."
owners: [ue-blueprint-specialist, lead-programmer, gameplay-programmer]
argument-hint: "[system-or-class]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-bp-cpp-boundary

> **Knowledge reference (merged 2026-11-16):** the nested CCGS line shipped a non-invocable knowledge skill with this same name. Its full text, including its source and licence header, is kept unchanged in `references/knowledge.md` in this folder. Read it as background; this SKILL.md stays the procedure.

**Responsible agents:** `ue-blueprint-specialist`, `unreal-specialist`, `gameplay-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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

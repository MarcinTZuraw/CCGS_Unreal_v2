---
name: ue-debugging-techniques
description: "Runtime debugging in Unreal 5.7.4/5.8.4: Gameplay Debugger categories, Visual Logger (UE_VLOG, snapshots), debug camera, stat commands and stat files. MUST use when gameplay, AI or performance bugs are diagnosed in PIE or builds."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ai-programmer, qa-tester, performance-analyst, network-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Debugging techniques

Epic documents three runtime tools that complement logs and breakpoints. The Gameplay Debugger (GDT) shows replicated real-time data in PIE, Simulate and standalone, including on network clients; data is split into categories and only enabled categories replicate. It opens with the apostrophe key or the `EnableGDT` cheat and can only be extended from C++ (`FGameplayDebuggerCategory`). The Visual Logger records actor snapshots, text and shapes over time (`UE_VLOG`, `UE_VLOG_SEGMENT`, `UE_VLOG_LOCATION`, `UE_VLOG_BOX` and related macros; snapshots through `IVisualLoggerDebugSnapshotInterface::GrabDebugSnapshot`) and replays them on a timeline after the session. Stat commands (`stat unit`, `stat fps`, `stat game`, `stat gpu`, `stat memory`, `stat startfile` / `stat stopfile`) show or capture engine counters.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Gameplay Debugger, Visual Logger, Stat Commands; text identical to 5.8). `FGameplayDebuggerCategory`, `AGameplayDebuggerCategoryReplicator`, `UVisualLoggerKismetLibrary` present in the 5.7.4 tree. |
| UE 5.8.4 | Documented (same text). Same identifiers present in 5.8.4. |

## When to use

- An AI, navigation or perception bug needs to be seen on screen or replayed.
- A gameplay bug only reproduces on a network client.
- A frame-time regression needs a first split between game, draw and GPU time.

## When not to use

Deep CPU/GPU profiling with traces (`perf-profile`, Unreal Insights); log categories and asserts (`ue-logging-and-assertions`); crash triage of shipped builds (`hotfix`).

## Workflow

1. Reproduce in PIE on the active pin and write the exact repro steps first.
2. For a frame-time symptom run `stat unit` (and `stat unitgraph`) to split Frame/Game/Draw/GPU; then the specific group (`stat game`, `stat gpu`, `stat scenerendering`).
3. For AI/navigation open GDT (apostrophe or `EnableGDT`), select the pawn, enable only the needed categories (Behavior Tree, EQS, Perception, NavMesh).
4. For bugs that need history add `UE_VLOG*` calls under a dedicated log category, record with Windows > Developer Tools > Visual Logger, and save the recording with the bug.
5. For camera-independent inspection use `ToggleDebugCamera` (semicolon key) and its view modes and buffer visualization.
6. To capture counters for comparison wrap the repro with `stat startfile` and `stat stopfile` and keep the file from `Saved/Profiling`.
7. Write the finding with the evidence file paths, then fix in the owning system and re-run the same capture.

## Verify

- Before/after captures (stat file, Visual Logger recording or GDT screenshot) from the same repro and pin are attached.
- The repro steps fail before the fix and pass after it.

## Gotchas

- Several `UE_VLOG` snapshot calls from one actor in the same frame overwrite each other (Epic).
- Simulate mode activates GDT differently from PIE (Epic page section on Simulate).
- GDT cannot be extended from Blueprint-only projects (C++ only).
- Editor stat numbers include editor overhead: confirm performance findings in a Standalone or packaged build.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Gameplay Debugger (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.8)
- [Gameplay Debugger (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.7)
- [Visual Logger (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/visual-logger-in-unreal-engine?application_version=5.8)
- [Visual Logger (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/visual-logger-in-unreal-engine?application_version=5.7)
- [Stat Commands (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine?application_version=5.8)
- [Stat Commands (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-logging-and-assertions`
- `perf-profile`
- `ue-pie-python`
- `ue-smart-objects`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when gameplay, AI, networking or frame-time bugs are diagnosed at runtime. Do NOT use it for: Deep CPU/GPU profiling with traces (`perf-profile`, Unreal Insights); log categories and asserts (`ue-logging-and-assertions`); crash triage of ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Reproduce in PIE on the active pin and write the exact repro steps first.
3. For a frame-time symptom run `stat unit` (and `stat unitgraph`) to split Frame/Game/Draw/GPU; then the specific group (`stat game`, `stat gpu`, `stat ...
4. For AI/navigation open GDT (apostrophe or `EnableGDT`), select the pawn, enable only the needed categories (Behavior Tree, EQS, Perception, NavMesh).
5. For bugs that need history add `UE_VLOG*` calls under a dedicated log category, record with Windows > Developer Tools > Visual Logger, and save the ...
6. For camera-independent inspection use `ToggleDebugCamera` (semicolon key) and its view modes and buffer visualization.
7. To capture counters for comparison wrap the repro with `stat startfile` and `stat stopfile` and keep the file from `Saved/Profiling`.
8. Write the finding with the evidence file paths, then fix in the owning system and re-run the same capture.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER close a runtime bug without a before/after capture from the same repro.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: repro steps plus before/after captures (stat file, Visual Logger recording or Gameplay Debugger screenshot) from the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Frame time is split with stat unit before deeper profiling
- [ ] Visual Logger calls use a dedicated category
- [ ] Performance findings are confirmed outside the editor
- [ ] Before/after captures (stat file, Visual Logger recording or GDT screenshot) from the same repro and pin are attached.
- [ ] The repro steps fail before the fix and pass after it.
- [ ] Several `UE_VLOG` snapshot calls from one actor in the same frame overwrite each other (Epic).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Gameplay Debugger, Visual Logger, Stat Commands; text identical to 5.8). `FGameplayDebuggerCategory`, `AGameplayDebuggerCategoryReplicator`, `UVisualLoggerKismetLibrary` present in the 5.7.4 tree. |
| 5.8.4 | Documented (same text). Same identifiers present in 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/visual-logger-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/visual-logger-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

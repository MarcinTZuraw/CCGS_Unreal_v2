---
name: ue-aiinp-significance
description: "MUST use when Significance Manager registration or queries are proven with a CCGS_AIINP SIGNIF line. USignificanceManager is a UObject reached via Get(const UWorld*), not a subsystem; plugin off by default."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance / gameplay (official SignificanceManager plugin). Complements `ue-aiinp-anim-budget` (animation tick budget, a different plugin) and crowd/Mass significance mentions in `ue-mass-ai` / `ue-mass-perf-budgets`.

# Significance Manager registration

Plugin `SignificanceManager` (`Engine/Plugins/Runtime/SignificanceManager/SignificanceManager.uplugin`) is present on both pins: `IsBetaVersion: false`, `IsExperimentalVersion: false`, `EnabledByDefault: false`. It is a production plugin that is opt-in, not absent and not Experimental.

Owning type (both pins):

- `USignificanceManager` is declared in `SignificanceManager.h` as `class USignificanceManager : public UObject`. It is **not** a `UWorldSubsystem` or `UGameInstanceSubsystem`.
- Access: `static USignificanceManager* Get(const UWorld* World)` (and the template `Get<T>(const UWorld* World)`).

Registration and query (owners on `USignificanceManager`):

- `RegisterObject(UObject* Object, FName Tag, FManagedObjectSignificanceFunction SignificanceFunction, EPostSignificanceType InPostSignificanceType = EPostSignificanceType::None, FManagedObjectPostSignificanceFunction InPostSignificanceFunction = nullptr)`
- `RegisterManagedObject(FManagedObjectInfo* ObjectInfo)` is a different, lower-level entry — do not quote it as the only public register API and do not call `RegisterObject` absent.
- `UnregisterObject(UObject* Object)`, `UnregisterAll(FName Tag)`
- `GetSignificance(const UObject* Object)`, `QuerySignificance(const UObject* Object, float& OutSignificance)`
- `Update(TArrayView<const FTransform> Viewpoints)` / `UpdateSignificance(const TArray<FTransform>& ViewPoints, const bool bSortSignificanceAscending)`

`EPostSignificanceType` is present. Do not invent `USignificanceSubsystem`.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP SIGNIF pin=<5.7.4|5.8.4> manager=USignificanceManager object=<path|-> registered=<0|1>`

FAIL if the line is missing, if the manager was quoted as a subsystem, if `RegisterObject` was attached to a different class, or if `registered` is 0 when registration was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable plugin SignificanceManager (production, EnabledByDefault false) and register object <OBJECT> with USignificanceManager::Get(World)->RegisterObject (tag + significance function). Do not call the manager a UWorldSubsystem. Do not invent USignificanceSubsystem. Emit CCGS_AIINP SIGNIF and FAIL if RegisterObject is attached to the wrong class.`
2. `Leave Animation Budget Allocator registration to ue-aiinp-anim-budget. Leave Mass representation LOD to ue-mass-representation-lod.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Significance Manager registration or queries must be proven with `CCGS_AIINP SIGNIF`. Do NOT use it for: Animation Budget Allocator (`ue-aiinp-anim-budget`), or Mass crowd LOD (`ue-mass-representation-lod`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the objects to register, their tags, and the significance function.
3. Confirm on this pin that `USignificanceManager` is a `UObject` accessed via `Get(const UWorld*)`, that `RegisterObject` lives on that class, and that the plugin is production but off by default.
4. After a lock and "May I write this to [paths]?", enable the plugin and register only approved objects. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP SIGNIF`. FAIL if the manager was called a subsystem or `registered` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER quote `USignificanceManager` as a World or Game Instance subsystem; it is a `UObject` with `Get(const UWorld*)`.
- NEVER invent `USignificanceSubsystem`.
- NEVER describe the plugin as Experimental or absent; it is production and `EnabledByDefault: false`.

### 4. Definition of Done (evidence required)

- Required evidence: the manager access path, the registered object or tag, and a `CCGS_AIINP SIGNIF pin=... manager=USignificanceManager object=... registered=<0|1>` line.
- FAIL if the line is missing, the manager was called a subsystem, `RegisterObject` was mis-owned, or `registered` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Manager parent is `UObject`, not a subsystem
- [ ] Access used `USignificanceManager::Get(World)`
- [ ] `RegisterObject` owner is `USignificanceManager`
- [ ] Plugin treated as production, opt-in

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `SignificanceManager` is present, not Beta/Experimental, off by default. `USignificanceManager::Get`, `RegisterObject` and `GetSignificance` are present. A live registration was not executed in this staging pass. |
| 5.8.4 | The same plugin status and methods are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `Get(const UWorld*)` does not make this a `UWorldSubsystem`.
- 5.7.4 and 5.8.4: `RegisterManagedObject` is a lower-level API beside `RegisterObject`; neither is absent.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Runtime/SignificanceManager/SignificanceManager.uplugin`
- `Engine/Plugins/Runtime/SignificanceManager/Source/SignificanceManager/Public/SignificanceManager.h`
<!-- skill-contract:end -->

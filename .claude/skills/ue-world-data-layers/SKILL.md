---
name: ue-world-data-layers
description: "MUST use when World Partition data layers are activated at runtime and a CCGS_WORLD DATALAYER proof is required. Complements the Data Layers mention in ue-world-partition; do not invent ActivateDataLayer or ADataLayer."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [level-designer, gameplay-programmer, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Level design / gameplay (runtime data-layer state). Complements `ue-world-partition` (which only asks for a layer plan) and leaves streaming-cell counts to `ue-world-wp-streaming`.

# World Partition data-layer runtime states

`ue-world-partition` says to split editor-only and runtime layers. This skill proves a runtime state change.

Official types on both pins:

- `UDataLayerManager::SetDataLayerRuntimeState` (asset or instance overloads)
- `UDataLayerInstance`, `UDataLayerAsset`, `AWorldDataLayers`
- Enum `EDataLayerRuntimeState` with the official command values `Unloaded`, `Loaded`, `Activated` (from the engine's set-state command help in `DataLayerManager.cpp`)
- `UDataLayerSubsystem` also exposes `SetDataLayerRuntimeState` / `SetDataLayerRuntimeStateByLabel` on both pins. Prefer `UDataLayerManager` when both are available; do not invent a removal date for the subsystem.

`ActivateDataLayer` and `ADataLayer` were not found as types. `UWorldDataLayers` (U class) was not found; the actor is `AWorldDataLayers`.

Do not invent `ActivateDataLayer`. Use `SetDataLayerRuntimeState(..., EDataLayerRuntimeState::Activated)` (or Loaded / Unloaded).

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_WORLD DATALAYER pin=<5.7.4|5.8.4> layers=<int> activated=<int> state=<Unloaded|Loaded|Activated>`

FAIL if the line is missing, if `layers` is 0, if a required layer is not in the requested `state`, or if `ActivateDataLayer` / `ADataLayer` was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Set data layer <LAYER_ASSET> on map <MAP> to EDataLayerRuntimeState::<Unloaded|Loaded|Activated> via UDataLayerManager::SetDataLayerRuntimeState. Emit CCGS_WORLD DATALAYER pin=<5.7.4|5.8.4> layers=<int> activated=<int> state=<...> and FAIL if the observed state mismatches.`
2. `List runtime versus editor-only data layers on <MAP>. Do not invent ActivateDataLayer or ADataLayer. Prefer UDataLayerManager over ad-hoc label strings.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when World Partition data layers must change runtime state and emit `CCGS_WORLD DATALAYER`. Do NOT use it for: the World Partition overview (`ue-world-partition`), cell streaming counts (`ue-world-wp-streaming`), or HLOD builds (`ue-world-hlod`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the data-layer assets or instances, the requested `EDataLayerRuntimeState`, and whether the change is recursive.
3. Confirm `UDataLayerManager`, `UDataLayerAsset` / `UDataLayerInstance`, `AWorldDataLayers` and `SetDataLayerRuntimeState` on this pin. Do not invent `ActivateDataLayer` or `ADataLayer`.
4. After a lock and sign-off for any config write, call `SetDataLayerRuntimeState` to the requested state. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_WORLD DATALAYER`. FAIL if `layers` is 0 or the required layer is not in the requested state.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `ActivateDataLayer`, `ADataLayer`, or `UWorldDataLayers` (use `AWorldDataLayers`).
- NEVER leave a required runtime layer in `Unloaded` when the plan asked for `Activated` and report PASS.
- NEVER treat an editor-only working-set layer as a runtime gameplay state without saying so.

### 4. Definition of Done (evidence required)

- Required evidence: the layer asset/instance names, the requested and observed `EDataLayerRuntimeState`, and a `CCGS_WORLD DATALAYER pin=... layers=... activated=... state=...` line.
- FAIL if the line is missing, `layers` is 0, a required layer is not in the requested state, or an unsourced `ActivateDataLayer` / `ADataLayer` API was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Layers are `UDataLayerAsset` / `UDataLayerInstance` under `AWorldDataLayers`
- [ ] State was set with `SetDataLayerRuntimeState`
- [ ] Observed state matches the requested `Unloaded` / `Loaded` / `Activated` value
- [ ] `ActivateDataLayer` was not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD DATALAYER` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UDataLayerManager`, `SetDataLayerRuntimeState`, `EDataLayerRuntimeState`, `UDataLayerAsset`, `UDataLayerInstance` and `AWorldDataLayers` were found. `ActivateDataLayer` and `ADataLayer` were not. A live state change was not executed in this staging pass. |
| 5.8.4 | The same data-layer types and `SetDataLayerRuntimeState` are present. A live state change was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: calling a guessed `ActivateDataLayer` will not compile. Use `SetDataLayerRuntimeState`.
- 5.8.4: the same API holds; do not invent a 5.8-only activation helper.
- Both pins: a layer list in the `ue-world-partition` audit is not this proof line.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/WorldPartition/DataLayer/DataLayerManager.cpp`, `DataLayerSubsystem.cpp`.

<!-- skill-contract:end -->

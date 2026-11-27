---
name: ue-riged-editor-utility-blueprint
description: "MUST use when an Editor Utility Blueprint, object or task (not a widget tab) must be run and proven with a CCGS_RIGED EUBP line (UEditorUtilityBlueprint, UEditorUtilityObject, UEditorUtilityTask, TryRun). Complements ue-riged-editor-utility-widget."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / editor (official Blutility Blueprint and task types). Complements `ue-riged-editor-utility-widget` (widget tabs via `SpawnAndRegisterTab`) and `ue-cpp-editor-tools`.

# Editor Utility Blueprints, objects and tasks

This skill runs an Editor Utility **Blueprint / Object / Task**, not a Utility Widget tab.

Owning types (both pins):

- `UEditorUtilityBlueprint` is declared in `EditorUtilityBlueprint.h` as `class UEditorUtilityBlueprint : public UBlueprint`.
- `UEditorUtilityObject` is `class UEditorUtilityObject : public UObject, public IAssetRegistryTagProviderInterface`.
- `UEditorUtilityTask` is declared in `EditorUtilityTask.h` as `class UEditorUtilityTask : public UObject, public IAssetRegistryTagProviderInterface`.
- Run them through `UEditorUtilitySubsystem::TryRun` / `TryRunClass` / `CanRun` (owner is the subsystem in `EditorUtilitySubsystem.h`, not the blueprint class).

Do not call `SpawnAndRegisterTab` on a `UEditorUtilityBlueprint` that is not a widget blueprint. `SpawnAndRegisterTab` takes `UEditorUtilityWidgetBlueprint*`.

`UDEPRECATED_GlobalEditorUtilityBase` is present and deprecated on both pins — not absent; do not use it for new work. Factory type `UEditorUtilityBlueprintFactory` exists on both pins if an asset must be created.

On 5.7.4 use `-RenderOffScreen` for the editor host, never `-nullrhi`.

Proof line:

`CCGS_RIGED EUBP pin=<5.7.4|5.8.4> asset=<path> type=<Blueprint|Object|Task> ran=<0|1>`

FAIL if the line is missing, if `TryRun` was attached to `UEditorUtilityBlueprint`, if a widget-tab spawn was used as this proof, if the deprecated base was called absent, or if `ran` is 0 when a run was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run Editor Utility Blueprint or object <ASSET> with UEditorUtilitySubsystem::TryRun. Do not spawn it as a widget tab unless it is a UEditorUtilityWidgetBlueprint (that case is ue-riged-editor-utility-widget). Emit CCGS_RIGED EUBP and FAIL if TryRun is attached to the blueprint class.`
2. `Leave widget tabs to ue-riged-editor-utility-widget. Leave C++ editor customizations to ue-cpp-editor-tools.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an Editor Utility Blueprint, object or task (not a widget tab) must be run and emit `CCGS_RIGED EUBP`. Do NOT use it for: Utility Widget tabs (`ue-riged-editor-utility-widget`), or C++ editor modules (`ue-cpp-editor-tools`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the utility asset path and whether it is a Blueprint, Object or Task.
3. Confirm `UEditorUtilitySubsystem::TryRun` / `CanRun` on this pin. Do not pass a non-widget blueprint to `SpawnAndRegisterTab`. Treat `UDEPRECATED_GlobalEditorUtilityBase` as deprecated, not absent.
4. After a lock and "May I write this to [paths]?", run only the approved asset. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED EUBP`. FAIL if `TryRun` was mis-owned or `ran` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `TryRun` to `UEditorUtilityBlueprint`; it is on `UEditorUtilitySubsystem`.
- NEVER use `SpawnAndRegisterTab` as the proof for a non-widget utility blueprint.
- NEVER describe `UDEPRECATED_GlobalEditorUtilityBase` as absent.

### 4. Definition of Done (evidence required)

- Required evidence: the asset path and type, the subsystem method used, and a `CCGS_RIGED EUBP pin=... asset=... type=<Blueprint|Object|Task> ran=<0|1>` line.
- FAIL if the line is missing, `TryRun` was mis-owned, a widget tab spawn was used as this proof, the deprecated base was called absent, or `ran` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Run used `UEditorUtilitySubsystem::TryRun` or `TryRunClass`
- [ ] Asset type is Blueprint, Object or Task (not a widget tab)
- [ ] Deprecated global base was not called absent
- [ ] Widget spawn APIs were left to the EUW skill

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UEditorUtilityBlueprint`, `UEditorUtilityObject`, `UEditorUtilityTask` and subsystem `TryRun` are present. A live utility run was not executed in this staging pass. |
| 5.8.4 | The same types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: a `UEditorUtilityBlueprint` is a `UBlueprint`, not a `UEditorUtilityWidgetBlueprint`.
- `UEditorUtilityTask` is defined in `EditorUtilityTask.h`; the subsystem is defined in `EditorUtilitySubsystem.h`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Editor/Blutility/Classes/EditorUtilityBlueprint.h`
- `Engine/Source/Editor/Blutility/Classes/EditorUtilityObject.h`
- `Engine/Source/Editor/Blutility/Classes/EditorUtilityTask.h`
- `Engine/Source/Editor/Blutility/Public/EditorUtilitySubsystem.h`
<!-- skill-contract:end -->

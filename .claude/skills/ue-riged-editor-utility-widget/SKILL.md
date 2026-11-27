---
name: ue-riged-editor-utility-widget
description: "MUST use when an Editor Utility Widget is spawned or run and proven with a CCGS_RIGED EUW line (UEditorUtilityWidget, UEditorUtilitySubsystem::SpawnAndRegisterTab). Complements ue-cpp-editor-tools."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / editor (official Blutility widget types and subsystem spawn API). Complements `ue-cpp-editor-tools` (C++ detail customizations and general EUW setup) and `ue-onlgeo-editor-utility-geo` (Geometry Script / Modeling Tools utilities only).

# Editor Utility Widgets

Own the types (module Blutility, both pins):

- `UEditorUtilityWidget` is declared in `EditorUtilityWidget.h` as `class UEditorUtilityWidget : public UUserWidget` (plus `IAssetRegistryTagProviderInterface`). Widget sizing APIs that live on `UUserWidget` stay on `UUserWidget`; do not invent them on `UWidget` or on `UEditorUtilityWidget` unless that subclass redeclares them.
- `UEditorUtilityWidgetBlueprint` is `class UEditorUtilityWidgetBlueprint : public UWidgetBlueprint`.
- `UEditorUtilitySubsystem` is declared in `EditorUtilitySubsystem.h` as `class UEditorUtilitySubsystem : public UEditorSubsystem`. Do not treat a forward-declare in `EditorUtilityTask.h` as the owner.

Official subsystem API on both pins (owner `UEditorUtilitySubsystem`): `TryRun(UObject* Asset)`, `TryRunClass(UClass*)`, `CanRun(UObject*)`, `SpawnAndRegisterTab(UEditorUtilityWidgetBlueprint*)`, `SpawnAndRegisterTabAndGetID`, `SpawnAndRegisterTabWithId`, `RegisterTabAndGetID`, `SpawnRegisteredTabByID(FName)`, `FindUtilityWidgetFromBlueprint`. Generated-class overloads (`SpawnAndRegisterTabGeneratedClass`, etc.) are also present.

`UDEPRECATED_GlobalEditorUtilityBase` is **present and deprecated** on both pins. Do not describe it as absent; do not use it for new utilities.

5.8-only Blutility types such as `UEditorUtilityDialogLibrary` / `UEditorUtilityDialogWidget` must not be required on 5.7.4.

This skill is not a Geometry Script proof and not a C++ `IDetailCustomization` tutorial. On 5.7.4 launch the editor with `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RIGED EUW pin=<5.7.4|5.8.4> widget_bp=<path> spawned=<0|1> tab=<name|->`

FAIL if the line is missing, if `SpawnAndRegisterTab` was attached to `UEditorUtilityWidget`, if `UDEPRECATED_GlobalEditorUtilityBase` was called absent, if 5.8-only dialog types were required on 5.7.4, or if `spawned` is 0 when a spawned tab was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, spawn Editor Utility Widget blueprint <EUW_BP> with UEditorUtilitySubsystem::SpawnAndRegisterTab or TryRun. Do not call SpawnAndRegisterTab on UEditorUtilityWidget. Do not require 5.8 dialog types on 5.7.4. Launch the editor on 5.7.4 with -RenderOffScreen. Emit CCGS_RIGED EUW and FAIL if spawned is 0.`
2. `Leave C++ IDetailCustomization to ue-cpp-editor-tools. Leave Geometry Script utilities to ue-onlgeo-editor-utility-geo. Leave Editor Utility Blueprint objects to ue-riged-editor-utility-blueprint.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an Editor Utility Widget must be spawned or run and emit `CCGS_RIGED EUW`. Do NOT use it for: C++ detail customizations (`ue-cpp-editor-tools`), Geometry Script utilities (`ue-onlgeo-editor-utility-geo`), or Editor Utility Blueprint objects (`ue-riged-editor-utility-blueprint`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UEditorUtilityWidgetBlueprint` path and whether a tab ID is required.
3. Confirm `UEditorUtilitySubsystem::SpawnAndRegisterTab` (or `TryRun`) on this pin. `UEditorUtilityWidget` is a `UUserWidget`. Do not require 5.8-only dialog types on 5.7.4. Treat `UDEPRECATED_GlobalEditorUtilityBase` as deprecated, not absent.
4. After a lock and "May I write this to [paths]?", run the widget only in an approved editor session. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED EUW`. FAIL if the spawn API was mis-owned or `spawned` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `SpawnAndRegisterTab` to `UEditorUtilityWidget`; it is on `UEditorUtilitySubsystem`.
- NEVER describe `UDEPRECATED_GlobalEditorUtilityBase` as absent; it is present and deprecated.
- NEVER require `UEditorUtilityDialogLibrary` on 5.7.4 (5.8-only).

### 4. Definition of Done (evidence required)

- Required evidence: the widget blueprint path, the subsystem method used, the tab ID if any, and a `CCGS_RIGED EUW pin=... widget_bp=... spawned=<0|1> tab=...` line.
- FAIL if the line is missing, the spawn API was mis-owned, the deprecated base was called absent, a 5.8-only dialog type was required on 5.7.4, or `spawned` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Spawn/run used `UEditorUtilitySubsystem`
- [ ] `UEditorUtilityWidget` quoted as a `UUserWidget`
- [ ] Deprecated global utility base was not called absent
- [ ] 5.8-only dialog types were not required on 5.7.4

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UEditorUtilityWidget`, `UEditorUtilityWidgetBlueprint` and `UEditorUtilitySubsystem` spawn/run APIs are present. `UEditorUtilityDialogLibrary` is not a 5.7 requirement. A live EUW spawn was not executed in this staging pass. |
| 5.8.4 | The same types are present, plus 5.8-only dialog types that must not be required on 5.7.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UEditorUtilityWidget` subclasses `UUserWidget`, not `UWidget` directly; do not move `UUserWidget` APIs onto the wrong owner.
- Forward-declares of `UEditorUtilitySubsystem` in `EditorUtilityTask.h` are not the defining header (`EditorUtilitySubsystem.h`).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Editor/Blutility/Classes/EditorUtilityWidget.h`
- `Engine/Source/Editor/Blutility/Classes/EditorUtilityWidgetBlueprint.h`
- `Engine/Source/Editor/Blutility/Public/EditorUtilitySubsystem.h`
- `Engine/Source/Editor/Blutility/Classes/GlobalEditorUtilityBase.h`
<!-- skill-contract:end -->

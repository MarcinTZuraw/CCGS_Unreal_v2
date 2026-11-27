---
name: ue-riged-editor-scripting-libs
description: "MUST use when Editor Scripting Utilities or UnrealEd editor subsystems are called and proven with a CCGS_RIGED SCRIPTLIBS line (UEditorAssetLibrary vs UEditorAssetSubsystem, UEditorActorSubsystem). Plugin Beta, off by default."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / editor (official EditorScriptingUtilities libraries and UnrealEd editor subsystems). Complements `ue-riged-editor-utility-widget` / `ue-riged-editor-utility-blueprint` (Blutility run/spawn) and `ue-cpp-editor-tools`.

# Editor Scripting Utilities and editor subsystems

Two official groups — do not merge them into one class.

Editor Scripting Utilities plugin (`EditorScriptingUtilities.uplugin`, both pins): `EnabledByDefault: false`, `IsBetaVersion: true`. The plugin is **Beta and not enabled by default**, not absent. Blueprint function libraries (each a `UBlueprintFunctionLibrary`):

- `UEditorAssetLibrary` — `EditorAssetLibrary.h`
- `UEditorLevelLibrary` — `EditorLevelLibrary.h`
- `UEditorFilterLibrary` — `EditorFilterLibrary.h`

UnrealEd editor subsystems (`UEditorSubsystem`, both pins; different module from the plugin):

- `UEditorActorSubsystem` — `Engine/Source/Editor/UnrealEd/Public/Subsystems/EditorActorSubsystem.h`
- `UEditorAssetSubsystem` — `Engine/Source/Editor/UnrealEd/Public/Subsystems/EditorAssetSubsystem.h`

`UEditorAssetLibrary` and `UEditorAssetSubsystem` are **different types**. Do not attach subsystem methods to the function library, or library methods to the subsystem. `UEditorActorSubsystem` is not in the EditorScriptingUtilities plugin.

Enable the Beta plugin in the project when the libraries are required. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RIGED SCRIPTLIBS pin=<5.7.4|5.8.4> plugin=EditorScriptingUtilities beta=1 lib_or_subsystem=<class> called=<0|1>`

FAIL if the line is missing, if `UEditorAssetLibrary` was confused with `UEditorAssetSubsystem`, if the plugin was called absent rather than Beta, if `UEditorActorSubsystem` was placed in EditorScriptingUtilities, or if `called` is 0 when a call was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable the Beta EditorScriptingUtilities plugin if libraries are required and call <UEditorAssetLibrary|UEditorLevelLibrary|UEditorFilterLibrary> or UnrealEd UEditorActorSubsystem / UEditorAssetSubsystem. Do not swap UEditorAssetLibrary with UEditorAssetSubsystem. Emit CCGS_RIGED SCRIPTLIBS and FAIL if owners are merged.`
2. `Leave Blutility TryRun / SpawnAndRegisterTab to the EUW and EUBP skills. Leave VS Code Python to vsc-ue-python-editor. Leave execute flags to ue-riged-python-editor.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Editor Scripting Utilities or UnrealEd editor subsystems must be called and emit `CCGS_RIGED SCRIPTLIBS`. Do NOT use it for: Blutility widget/blueprint run (`ue-riged-editor-utility-widget`, `ue-riged-editor-utility-blueprint`), VS Code (`vsc-ue-python-editor`), or Python execute flags (`ue-riged-python-editor`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: which library or subsystem must be called, and whether the Beta EditorScriptingUtilities plugin must be enabled.
3. Confirm owning classes and modules on this pin. Keep `UEditorAssetLibrary` (plugin BFL) distinct from `UEditorAssetSubsystem` (UnrealEd). The plugin is Beta and off by default, not absent.
4. After a lock and "May I write this to [paths]?", enable the plugin if needed and call only approved APIs. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED SCRIPTLIBS`. FAIL if the two asset types were swapped or the plugin was called absent.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER treat `UEditorAssetLibrary` and `UEditorAssetSubsystem` as the same class.
- NEVER place `UEditorActorSubsystem` in the EditorScriptingUtilities plugin; it lives in UnrealEd.
- NEVER describe EditorScriptingUtilities as absent; it is present, Beta, and disabled by default.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin enablement state, the exact class called and its module, and a `CCGS_RIGED SCRIPTLIBS pin=... plugin=EditorScriptingUtilities beta=1 lib_or_subsystem=<class> called=<0|1>` line.
- FAIL if the line is missing, library and subsystem types were swapped, the plugin was called absent, `UEditorActorSubsystem` was mis-moduled, or `called` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `UEditorAssetLibrary` vs `UEditorAssetSubsystem` owners are distinct
- [ ] `UEditorActorSubsystem` cited from UnrealEd
- [ ] Plugin labelled Beta / not enabled by default, not absent
- [ ] No VS Code workflow

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | EditorScriptingUtilities is present as Beta and disabled by default. The three libraries and both UnrealEd subsystems are present. A live library call was not executed in this staging pass. |
| 5.8.4 | The same plugin status and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UEditorAssetLibrary` is a Blueprint function library; `UEditorAssetSubsystem` is a `UEditorSubsystem`.
- Beta and EnabledByDefault false are support/opt-in limits, not absence.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Editor/EditorScriptingUtilities/EditorScriptingUtilities.uplugin`
- `EditorAssetLibrary.h`, `EditorLevelLibrary.h`, `EditorFilterLibrary.h`
- `Engine/Source/Editor/UnrealEd/Public/Subsystems/EditorActorSubsystem.h`
- `Engine/Source/Editor/UnrealEd/Public/Subsystems/EditorAssetSubsystem.h`
<!-- skill-contract:end -->

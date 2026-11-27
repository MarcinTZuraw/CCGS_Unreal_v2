---
name: ue-riged-scriptable-tools
description: "MUST use when Scriptable Tools are enabled or a tool class proven with a CCGS_RIGED SCRIPTTOOLS line (UScriptableInteractiveTool, UScriptableToolsEditorMode). Both plugins Beta and off by default on both pins."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / editor (official ScriptableToolsFramework and ScriptableToolsEditorMode). Complements `ue-cpp-editor-tools` (C++ interactive tools context in general) and `ue-riged-editor-utility-widget`.

# Scriptable Tools framework and editor mode

Official plugins present on both pins (do not call them absent):

- `Engine/Plugins/Runtime/ScriptableToolsFramework/ScriptableToolsFramework.uplugin` — `IsBetaVersion: true`, `EnabledByDefault: false`, `VersionName` 0.1
- `Engine/Plugins/Editor/ScriptableToolsEditorMode/ScriptableToolsEditorMode.uplugin` — same Beta / not-default flags

Owning types (both pins):

- `UScriptableInteractiveTool` is declared in `ScriptableInteractiveTool.h` as `class UScriptableInteractiveTool : public UInteractiveTool`.
- `UScriptableToolsEditorMode` is declared in `ScriptableToolsEditorMode.h`.
- Related builder types such as `UCustomScriptableToolBuilder` are present. Do not invent `UScriptableTool` (that short name is not the official class).

These plugins are **Beta and not enabled by default**. That is an opt-in/support limit, not absence. On 5.7.4 use `-RenderOffScreen` for the editor, never `-nullrhi`.

Proof line:

`CCGS_RIGED SCRIPTTOOLS pin=<5.7.4|5.8.4> framework=1 mode=1 beta=1 tool_class=<name|->`

FAIL if the line is missing, if the plugins were called absent rather than Beta, if `UScriptableTool` was invented as the base class, if `UScriptableInteractiveTool` was not quoted as a `UInteractiveTool` subclass, or if the plugins were required as EnabledByDefault.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable official ScriptableToolsFramework and ScriptableToolsEditorMode (Beta, not enabled by default) and identify or subclass UScriptableInteractiveTool (not an invented UScriptableTool). Emit CCGS_RIGED SCRIPTTOOLS and FAIL if the plugins are called absent.`
2. `Leave Editor Utility Widget tabs to ue-riged-editor-utility-widget. Leave C++ detail customizations to ue-cpp-editor-tools.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Scriptable Tools must be enabled or a tool class proven with `CCGS_RIGED SCRIPTTOOLS`. Do NOT use it for: general C++ editor modes (`ue-cpp-editor-tools`), or Editor Utility Widgets (`ue-riged-editor-utility-widget`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether the framework and editor mode plugins must be enabled, and the optional `UScriptableInteractiveTool` subclass.
3. Confirm both plugins and `IsBetaVersion` on this pin. Confirm `UScriptableInteractiveTool` in `ScriptableInteractiveTool.h`. Do not invent `UScriptableTool`.
4. After a lock and "May I write this to [paths]?", enable the Beta plugins only on the approved project. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED SCRIPTTOOLS`. FAIL if the plugins were called absent or the base class was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER describe ScriptableToolsFramework or ScriptableToolsEditorMode as absent; they are present and Beta, disabled by default.
- NEVER invent `UScriptableTool` as the official base class; use `UScriptableInteractiveTool`.
- NEVER require these plugins as EnabledByDefault (they are not).

### 4. Definition of Done (evidence required)

- Required evidence: plugin enablement and descriptor Beta flags, the tool class if any, and a `CCGS_RIGED SCRIPTTOOLS pin=... framework=1 mode=1 beta=1 tool_class=...` line.
- FAIL if the line is missing, the plugins were called absent, `UScriptableTool` was invented, or the plugins were required as EnabledByDefault.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Both official plugins were identified and labelled Beta
- [ ] Base class is `UScriptableInteractiveTool` (`UInteractiveTool`)
- [ ] `UScriptableTool` was not invented
- [ ] Editor Utility Widgets were not used as a substitute

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Both plugins are present as Beta and disabled by default. `UScriptableInteractiveTool` and `UScriptableToolsEditorMode` are present. A live Scriptable Tool was not executed in this staging pass. |
| 5.8.4 | The same plugin status and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: VersionName 0.1 and IsBetaVersion true mean opt-in Beta, not a missing plugin.
- Do not confuse this framework with a generic `UEditorInteractiveToolsContext` tutorial in `ue-cpp-editor-tools`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/ScriptableToolsFramework/ScriptableToolsFramework.uplugin`
- `Engine/Plugins/Runtime/ScriptableToolsFramework/Source/ScriptableToolsFramework/Public/ScriptableInteractiveTool.h`
- `Engine/Plugins/Editor/ScriptableToolsEditorMode/ScriptableToolsEditorMode.uplugin`
- `.../Public/ScriptableToolsEditorMode.h`
<!-- skill-contract:end -->

---
name: ue-aiinp-input-debug
description: "MUST use when Input Debugging is identified or the modular feature proven with a CCGS_AIINP INPDBG line: IInputDebuggingInterface in InputCore. No UInputDebugging; not PlayerInputDebugger or Enhanced Input mapping."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / QA (official InputDebugging plugin and InputCore interface). Complements `ue-enhanced-input` (actions and mapping contexts) and `ue-debugging-techniques` (Gameplay Debugger / Visual Logger, not this interface).

# Input Debugging modular feature

Plugin `InputDebugging` (`Engine/Plugins/Runtime/InputDebugging/InputDebugging.uplugin`) is present on both pins: not Beta, not Experimental, `EnabledByDefault: true`.

The public interface is **not** a UObject in the plugin. It is declared in InputCore:

- `IInputDebuggingInterface` in `Engine/Source/Runtime/InputCore/Public/IInputDebuggingInterface.h` as `class IInputDebuggingInterface : public IModuleInterface, public IModularFeature`.
- Modular feature name: `FName(TEXT("InputDebuggingInterface"))` from `GetModularFeatureName()`.
- Access: `IInputDebuggingInterface::IsAvailable()` and `IInputDebuggingInterface::Get()` via `IModularFeatures`.

The plugin also has `FInputDebuggingEditorModule` (`InputDebuggingEditorModule.h`). Do not invent `UInputDebugging`, `UInputDebuggingComponent`, or a subsystem wrapper.

A different plugin, Experimental `PlayerInputDebugger` (Slate `SPlayerInputDebugger`), is present in the trees. It is not the same plugin. Do not require `PlayerInputDebugger` as this proof; if mentioned, mark it Experimental and separate.

This skill does not redo Enhanced Input mapping contexts, triggers, or remapping.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP INPDBG pin=<5.7.4|5.8.4> feature=InputDebuggingInterface available=<0|1>`

FAIL if the line is missing, if `UInputDebugging` was invented, if `PlayerInputDebugger` was required as this interface, if the modular feature name was misspelled, or if `available` is 0 when the default-enabled plugin should have been present.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, prove official Input Debugging: plugin InputDebugging (EnabledByDefault true) and IInputDebuggingInterface in InputCore via modular feature InputDebuggingInterface (IsAvailable / Get). Do not invent UInputDebugging. Do not require Experimental PlayerInputDebugger as this proof. Emit CCGS_AIINP INPDBG and FAIL if the feature name is wrong.`
2. `Leave Enhanced Input mapping contexts and remapping to ue-enhanced-input. Leave Gameplay Debugger and Visual Logger to ue-debugging-techniques.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Input Debugging must be identified or the modular feature proved with `CCGS_AIINP INPDBG`. Do NOT use it for: Enhanced Input mapping (`ue-enhanced-input`), or Gameplay Debugger / Visual Logger (`ue-debugging-techniques`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether only the default `InputDebugging` plugin is in scope (yes, unless a brief explicitly adds the Experimental player-input debugger and signs off).
3. Confirm on this pin that the public type is `IInputDebuggingInterface` with modular feature `InputDebuggingInterface`, and that `UInputDebugging` does not exist. Do not require `PlayerInputDebugger`.
4. After a lock and "May I write this to [paths]?", enable only approved plugins. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP INPDBG`. FAIL if a UClass was invented or the feature name is wrong.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UInputDebugging` or `UInputDebuggingComponent`.
- NEVER require Experimental `PlayerInputDebugger` as this proof; it is a different plugin.
- NEVER misspell the modular feature name `InputDebuggingInterface`.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin and interface names, `IsAvailable`/`Get` result, and a `CCGS_AIINP INPDBG pin=... feature=InputDebuggingInterface available=<0|1>` line.
- FAIL if the line is missing, a UClass was invented, `PlayerInputDebugger` was required as this interface, the feature name was wrong, or `available` is 0 when the plugin should be present.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Public type is `IInputDebuggingInterface` (InputCore)
- [ ] Modular feature name is `InputDebuggingInterface`
- [ ] No invented `UInputDebugging` class
- [ ] Experimental `PlayerInputDebugger` was not required

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `InputDebugging` is present, not Beta/Experimental, enabled by default. `IInputDebuggingInterface` is present in InputCore. A live debugger session was not exercised in this staging pass. |
| 5.8.4 | The same plugin and interface are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the interface lives in InputCore, not as a UCLASS in the InputDebugging plugin.
- 5.7.4 and 5.8.4: `PlayerInputDebugger` is a separate Experimental plugin; do not merge the two names.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Runtime/InputDebugging/InputDebugging.uplugin`
- `Engine/Source/Runtime/InputCore/Public/IInputDebuggingInterface.h`
- `Engine/Plugins/Runtime/InputDebugging/Source/InputDebuggingEditor/Public/InputDebuggingEditorModule.h`
<!-- skill-contract:end -->

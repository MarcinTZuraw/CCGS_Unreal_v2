---
name: ue-audio-metasound-cpp-nodes
description: "MUST use when a custom native MetaSound node is registered in C++ (TNodeFacade, FVertexInterface, FNodeClassMetadata, METASOUND_REGISTER_NODE) with a CCGS_AUDIO META_NODE line. Existing node interfaces: ue-metasound-node-config."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, sound-designer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine programming (native MetaSound nodes). Complements `ue-metasound-node-config` and `ue-audio-metasound-assets`.

# Custom C++ MetaSound node registration

`ue-metasound-node-config` covers configuring existing nodes and 5.8 experimental templates. This skill is the native node pass: implement a node with `TNodeFacade`, declare the vertex layout with `FVertexInterface`, fill `FNodeClassMetadata`, and register it with `METASOUND_REGISTER_NODE` from `Engine/Plugins/Runtime/Metasound/Source/MetasoundFrontend/Public/MetasoundNodeRegistrationMacro.h` (the macro expands to `METASOUND_REGISTER_NODE_AND_CONFIGURATION(NodeClass, void)`).

The registration lives in the official `Metasound` plugin (enabled by default on both pins). Do not invent a `RegisterNode` free function or an `FNodeInterface` type — those identifiers were not found in the scoped official trees. Do not require `MetasoundExperimental` unless a pin-verified experimental API is explicitly in scope, and never on 5.7.4 if it is 5.8-only.

After the module loads, the node name must appear as registered. Proof host: no `-nosound`; commandlets need `-AllowCommandletAudio`; 5.7.4 uses `-RenderOffScreen`.

The host must print:

`CCGS_AUDIO META_NODE pin=<5.7.4|5.8.4> name=<node> registered=<0|1>`

FAIL if the line is missing or `registered` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `TNodeFacade`, `FVertexInterface`, `FNodeClassMetadata` | available | available |
| `METASOUND_REGISTER_NODE` in `MetasoundNodeRegistrationMacro.h` | available | available |
| `FNodeInterface`, free function `RegisterNode` | not found in scoped roots | not found in scoped roots |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a custom native MetaSound node is added or proven with `METASOUND_REGISTER_NODE` and `CCGS_AUDIO META_NODE`. Do NOT use it for: graph authoring of existing Sources/Patches/Presets (`ue-audio-metasound-assets`); node-configuration UI or 5.8 templates (`ue-metasound-node-config`); Audio Insights diagnosis (`ue-audio-insights`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the node class name, the module that will register it, the vertex types, and the expected registered name.
3. Confirm the official `Metasound` headers on this pin, especially `MetasoundNodeRegistrationMacro.h`. Do not call a guessed `RegisterNode` API.
4. Implement the node with `TNodeFacade`, `FVertexInterface` and `FNodeClassMetadata`, then register it with `METASOUND_REGISTER_NODE`. Lock and ask before writing source.
5. Load the module on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`) and capture `CCGS_AUDIO META_NODE`. On 5.7.4 use `-RenderOffScreen`. FAIL if `registered` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `FNodeInterface` or a free `RegisterNode` function; those were not found in the scoped official trees.
- NEVER require `MetasoundExperimental` APIs on 5.7.4, or any 5.8-only registration helper on the older pin.
- NEVER paste official StandardNodes source into the project as if it were original text; cite the engine path of a reference node instead.

### 4. Definition of Done (evidence required)

- Required evidence: the node class and module, the registration macro used, the launch command, and a `CCGS_AUDIO META_NODE pin=... name=... registered=...` line.
- FAIL if the line is missing, if the node was not registered, or if a non-sourceable registration API was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Node uses `TNodeFacade` and `FVertexInterface`
- [ ] Registration is `METASOUND_REGISTER_NODE`
- [ ] No guessed `RegisterNode` free function
- [ ] `MetasoundExperimental` was not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO META_NODE` shows `registered=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `METASOUND_REGISTER_NODE`, `TNodeFacade`, `FVertexInterface` and `FNodeClassMetadata` are in the official MetaSound frontend/standard-nodes trees. A live registration run was not executed in this staging pass. |
| 5.8.4 | The same registration macro and facade types are present. Experimental-only helpers stay out of scope unless separately verified. A live registration run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a commandlet without `-AllowCommandletAudio` never loads an audio module path you expected, so `registered=0` can be a host flag issue. Confirm the module actually loaded.
- 5.8.4: do not pull 5.8-only editor CVars such as `au.MetaSound.Editor.IgnoreTemplateVisibilitySettings` into a runtime node proof, and do not require them on 5.7.4.
- Both pins: `METASOUND_REGISTER_NODE` is the official macro. A hand-rolled registrar that was not found in engine headers is `NOT SOURCEABLE`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/Metasound/Source/MetasoundFrontend/Public/MetasoundNodeRegistrationMacro.h`. Reference uses in `MetasoundStandardNodes`.
<!-- skill-contract:end -->

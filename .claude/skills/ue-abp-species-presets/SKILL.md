---
name: ue-abp-species-presets
description: "MUST use when an Animation Blueprint is chosen, instanced or linked as a species or family preset (LinkAnimClassLayers, LinkAnimGraphByTag, UAnimLayerInterface, SetAnimInstanceClass). Complements ue-cpp-animation-system (AnimInstance C++)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, gameplay-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-cpp-animation-system` (AnimInstance, linked layers in C++); this skill is the species-preset wiring and verification step after meshes and animations exist.

# Animation Blueprint species presets

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Family characters (a cat preset reused for puma or lion, a horse-family preset, a hybrid that swaps only some layers) should share an Animation Blueprint structure through linked anim graphs and anim layers, not through a one-off copy of an entire AnimBP per mesh.

Identifiers present on both pins:

- `UAnimBlueprint`, `UAnimBlueprintFactory`, `UAnimLayerInterface`
- `LinkAnimClassLayers` and `LinkAnimGraphByTag` (declared on `UAnimBlueprint` headers reached from the engine tree)
- `SetAnimInstanceClass` (also reachable from `UControlRigComponent`, but the mesh-component binding is the one this skill uses)
- `UAnimationBlueprintLibrary`

C++ details of `NativeUpdateAnimation`, proxies and montages stay in `ue-cpp-animation-system`. This skill does not generate a fallback AnimBP during import (`ue-import-interchange` already forbids that).

A species preset is: a base AnimBP (or layer interface) plus a documented map of which layer or tagged graph each family member uses, and which skeletal mesh `AnimClass` points at that preset. Hybrids may swap individual layers; they may not silently leave `AnimClass` unset.

## Identifiers checked in the installed trees (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 | First hit |
|---|---|---|---|
| `UAnimBlueprint` | available | available | engine Animation headers / IK retarget batch header |
| `LinkAnimClassLayers`, `LinkAnimGraphByTag` | available | available | `Engine/Source/Runtime/Engine/Classes/Animation/AnimBlueprint.h` |
| `UAnimLayerInterface` | available | available | `Engine/Source/Editor/UnrealEd/Classes/Factories/AnimBlueprintFactory.h` |
| `UAnimBlueprintFactory` | available | available | same |
| `UAnimationBlueprintLibrary` | available | available | `Engine/Source/Editor/UnrealEd/Public/EditorAnimUtils.h` |
| `SetAnimInstanceClass` | available | available | among others `Engine/Plugins/Animation/ControlRig/Source/ControlRig/Public/ControlRigComponent.h` |

Confirm the mesh-component method used to assign `AnimClass` on the actual actor class in the project; do not invent a helper name.

## Editor invocation

Resolve the engine root with `python tools/ue_engine_path.py`. Run:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen -ExecutePythonScript="<abp_species_preset.py>"`

The script must inspect each mesh or actor in the preset table and log `CCGS_ABP_SPECIES pin=<pin> mesh=<path> anim_class=<path-or-none> layers=<names> tags=<names> result=PASS|FAIL`. A missing `AnimClass` on a mesh that is supposed to play the preset is FAIL. A layer interface mismatch (requested layer class does not implement the interface) is FAIL. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an Animation Blueprint is selected, instanced or linked as a species or family preset, including `LinkAnimClassLayers`, `LinkAnimGraphByTag`, `UAnimLayerInterface` or `SetAnimInstanceClass` for characters or animal families. Do NOT use it for: writing AnimInstance C++ (`ue-cpp-animation-system`); Motion Matching setup (`ue-motion-matching`); generating an AnimBP as an import fallback (`ue-import-interchange`); Control Rig authoring (`ue-control-rig-authoring`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the species or family name, the skeletal meshes in the preset, the base AnimBP or layer interface, and the per-member layer or tagged-graph map.
3. Confirm every mesh in the table already has a compatible skeleton (`ue-skeleton-reimport-compat`) and, if clips were retargeted, that the retarget output exists (`ue-ik-batch-retarget-python`).
4. Assign or verify `AnimClass` on each mesh or actor. Use `LinkAnimClassLayers` / `LinkAnimGraphByTag` only with classes that implement the agreed `UAnimLayerInterface` or the documented tag.
5. Do not create a new AnimBP as a silent fallback. Creating or editing an AnimBP package requires a lock and "May I write this to [path]?".
6. Run the editor command in the text above and write the `CCGS_ABP_SPECIES` log line for every mesh in the table.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER leave `AnimClass` unset on a mesh that is part of the preset and then report PASS.
- NEVER auto-generate an Animation Blueprint to paper over a missing asset.
- NEVER link a layer class that does not implement the agreed `UAnimLayerInterface`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER write AnimBP or mesh assets without a lock and "May I write this to [path]?".

### 4. Definition of Done (evidence required)

- Required evidence: the editor command, exit code 0, one `CCGS_ABP_SPECIES` line in `Saved/Logs` per mesh in the preset table, each naming `anim_class`, linked layers or tags, and `result=PASS`.
- FAIL if any required mesh has a missing `AnimClass`, if a linked layer fails the interface check, if a log line is missing for a listed mesh, or if the process crashed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every family member is in the written preset table (mesh, AnimClass, layers or tags)
- [ ] Hybrids swap only named layers; they do not fork an undocumented copy of the whole AnimBP
- [ ] Layer classes implement the agreed `UAnimLayerInterface`
- [ ] Skeleton compatibility was already judged, not assumed
- [ ] No import path was used to invent a fallback AnimBP
- [ ] The log contains one line per mesh and matches the table

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `LinkAnimClassLayers`, `LinkAnimGraphByTag`, `UAnimLayerInterface`, `UAnimBlueprintFactory`, `UAnimationBlueprintLibrary`, `SetAnimInstanceClass` present. Live AnimBP linking behaviour was not run. |
| 5.8.4 | The same identifiers are present. Live AnimBP linking behaviour was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor. Confirm the project-side mesh component method for `AnimClass` instead of copying a Control Rig component helper blindly.
- 5.8.4: do not assume new 5.8 animation plugins (see `ue-cpp-animation-system` for those) are required for a species preset; this skill uses the shared linking identifiers only.
- Both pins: `LinkAnimGraphByTag` does nothing useful if the graph tag in the AnimBP does not match the tag passed at runtime. A missing tag is FAIL, not a silent base-graph fallback unless that fallback is written in the preset table.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/Animation/AnimBlueprint.h` on both pins
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-animation-blueprint-linking-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-animation-blueprint-linking-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->

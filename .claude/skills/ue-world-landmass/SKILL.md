---
name: ue-world-landmass
description: "MUST use when Landmass brushes or Landscape Patch components sculpt a landscape and a CCGS_WORLD LANDMASS proof is required. The Landmass plugin is Beta; do not invent ALandmass."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** World building (official Beta Landmass actor and Landscape Patch components). Complements `ue-world-landscape-edit-layers` (layer counts) and `ue-landscape-and-foliage` (manual sculpt).

# Landmass brushes and Landscape Patch

Manual sculpt stays in `ue-landscape-and-foliage`. This skill is the brush/patch pass.

Plugin `Landmass` (`Engine/Plugins/Experimental/Landmass/Landmass.uplugin`) is Beta on both pins and has no `EnabledByDefault` field in the descriptor — treat it as off until the project enables it after sign-off, a lock, and "May I write this to [path]?". Record the Beta risk.

Official Landmass types on both pins (note the name):

- `ALandmassActor` (`LandmassActor.h`) — not `ALandmass` (that token is only a prefix of this class and of `ALandmassManagerBase`)
- `ALandmassManagerBase`, `ALandmassErosionBrushBase`, `ULandmassBlueprintFunctionLibrary`
- Brush host `ALandscapeBlueprintBrushBase` (and `ALandscapeBlueprintBrush`)
- `EBrushBlendMode`, `RenderLayer` / `RenderLayer_Native` on `ALandmassActor`

Plugin `LandscapePatch` (editor, both pins, no Beta/Experimental flag in the descriptor):

- `ULandscapePatchComponent`, `ULandscapeCircleHeightPatch`, `ULandscapeTextureBackedRenderTarget`
- Patch-aware edit layer API in `LandscapePatchEditLayer.h` (`RegisterPatchForEditLayer`)
- `ALandscapePatchActor` was not found

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_WORLD LANDMASS pin=<5.7.4|5.8.4> brushes=<int> patches=<int>`

FAIL if the line is missing, if `brushes + patches` is 0, or if `ALandmass` (without Actor) was used as a class name.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Enable the Beta Landmass plugin after sign-off and place an ALandmassActor brush on landscape <LANDSCAPE> in map <MAP> on pin <5.7.4|5.8.4>. Emit CCGS_WORLD LANDMASS brushes=<int> patches=<int> and FAIL if brushes+patches is 0. Do not invent ALandmass.`
2. `Add a ULandscapeCircleHeightPatch / ULandscapePatchComponent to <LANDSCAPE>. Register it with the patch edit layer. Do not invent ALandscapePatchActor.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Landmass brushes or Landscape Patch components sculpt a landscape and must emit `CCGS_WORLD LANDMASS`. Do NOT use it for: manual sculpt or foliage paint (`ue-landscape-and-foliage`), edit-layer counting only (`ue-world-landscape-edit-layers`), or 5.8 Mesh Terrain (`ue-mesh-terrain`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the landscape, whether a Landmass brush or a Landscape Patch is required, and the written minimum for `brushes + patches`.
3. Confirm plugin `Landmass` (Beta) and/or `LandscapePatch` on this pin. The official brush actor is `ALandmassActor`. Do not invent `ALandmass` or `ALandscapePatchActor`.
4. Place or verify brushes/patches (sign-off, lock, and "May I write this to [paths]?" before enabling a plugin or writing). On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_WORLD LANDMASS`. FAIL if `brushes + patches` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent the class `ALandmass`; the official type is `ALandmassActor`.
- NEVER invent `ALandscapePatchActor`; use `ULandscapePatchComponent` / `ULandscapeCircleHeightPatch`.
- NEVER enable Landmass without recording that it is Beta.
- NEVER treat a manual sculpt stroke as a brush/patch proof.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin enable state (Beta risk recorded), brush and patch paths, and a `CCGS_WORLD LANDMASS pin=... brushes=... patches=...` line.
- FAIL if the line is missing, `brushes + patches` is 0, or `ALandmass` / `ALandscapePatchActor` was used as a class name.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Landmass, if used, is the Beta plugin and the actor is `ALandmassActor`
- [ ] Patches, if used, are `ULandscapePatchComponent` / `ULandscapeCircleHeightPatch`
- [ ] `brushes + patches` is at least 1
- [ ] `ALandmass` was not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD LANDMASS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Landmass` is present and Beta (no EnabledByDefault field). `ALandmassActor`, manager/erosion-brush bases and Landscape Patch component types were found. `ALandmass` and `ALandscapePatchActor` are not official class names. A live brush/patch pass was not executed in this staging pass. |
| 5.8.4 | The same Landmass (still Beta) and Landscape Patch types are present. A live brush/patch pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: writing `ALandmass` in C++ will not match a UClass. Use `ALandmassActor`.
- 5.8.4: the same official names apply; do not invent a 5.8-only landmass actor.
- Both pins: counting edit layers is `ue-world-landscape-edit-layers`; this line counts brushes and patches.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/Landmass/Source/Editor/Public/LandmassActor.h`, `LandmassManagerBase.h`, `LandmassErosionBrushBase.h`, plugin `LandscapePatch` (`ULandscapePatchComponent`, `ULandscapeCircleHeightPatch`).

<!-- skill-contract:end -->

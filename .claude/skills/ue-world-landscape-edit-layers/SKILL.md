---
name: ue-world-landscape-edit-layers
description: "MUST use when Landscape edit layers are added, reordered or proven and a CCGS_WORLD LANDLAYERS line is required. Complements the create/sculpt overview in ue-landscape-and-foliage; do not redo heightmap import or painted foliage."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** World building (official Landscape edit-layer objects). Complements `ue-landscape-and-foliage` (create/import/sculpt/paint overview) and `ue-world-landmass` (brushes and patches).

# Landscape edit layers proof

`ue-landscape-and-foliage` already covers creating a landscape with Edit Layers enabled and the documented default maximum of 8 layers. This skill is the object-level proof: named edit layers exist on an `ALandscape` / `ALandscapeProxy` and can be counted.

Official types on both pins:

- `ALandscape`, `ALandscapeProxy`, `ALandscapeStreamingProxy`, `ULandscapeInfo`, `ULandscapeLayerInfoObject`
- `ULandscapeEditLayer` and the older identifier `FLandscapeLayer` (both present in Landscape / LandscapeEditor)

Count layers actually present on the landscape. Do not treat material layer-info assets (`ue-auto-landscape-materials`) or RVT / grass (`ue-landscape-rvt-and-grass`) as this proof. Landmass brushes and Landscape Patch components belong in `ue-world-landmass`.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_WORLD LANDLAYERS pin=<5.7.4|5.8.4> layers=<int> enabled=<int>`

FAIL if the line is missing, if `layers` is 0, or if `enabled` is 0 when edit layers were required.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On landscape <LANDSCAPE> in map <MAP>, prove edit layers via ULandscapeEditLayer / ULandscapeInfo on pin <5.7.4|5.8.4>. Emit CCGS_WORLD LANDLAYERS layers=<int> enabled=<int> and FAIL if layers is 0.`
2. `Rename or reorder edit layers on <LANDSCAPE> to match the written list. Do not import a heightmap here and do not paint foliage.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Landscape edit layers must be added, reordered or counted and emit `CCGS_WORLD LANDLAYERS`. Do NOT use it for: creating or sculpting the landscape or painting foliage (`ue-landscape-and-foliage`), landscape materials (`ue-auto-landscape-materials`), RVT/grass (`ue-landscape-rvt-and-grass`), or Landmass/patch brushes (`ue-world-landmass`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the landscape actor, the expected layer names, and the written minimum for `enabled` layers.
3. Confirm `ALandscape` / `ALandscapeProxy`, `ULandscapeEditLayer` and `ULandscapeInfo` on this pin. Do not count material-only layer-info assets as edit layers.
4. Add or verify the named edit layers (lock and ask before writes). On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_WORLD LANDLAYERS`. FAIL if `layers` is 0, or if `enabled` is 0 when edit layers were required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER treat this as a heightmap-import or foliage-paint skill (`ue-landscape-and-foliage`).
- NEVER count `ULandscapeLayerInfoObject` material weights as edit layers without an actual `ULandscapeEditLayer` / landscape layer entry.
- NEVER require 5.8-only Mesh Terrain (`ue-mesh-terrain`) as an edit-layer substitute.

### 4. Definition of Done (evidence required)

- Required evidence: the landscape path, the layer names, enabled vs present counts, and a `CCGS_WORLD LANDLAYERS pin=... layers=... enabled=...` line.
- FAIL if the line is missing, `layers` is 0, or `enabled` is 0 when edit layers were required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Landscape is `ALandscape` / `ALandscapeProxy`
- [ ] Edit layers are `ULandscapeEditLayer` (or documented landscape layer entries)
- [ ] `layers>=1`; required `enabled` meets the plan
- [ ] Material/RVT/grass work was not counted as this proof
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD LANDLAYERS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `ALandscape`, `ALandscapeProxy`, `ULandscapeEditLayer`, `FLandscapeLayer` and `ULandscapeInfo` were found. A live edit-layer pass was not executed in this staging pass. |
| 5.8.4 | The same Landscape edit-layer types are present. A live edit-layer pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: enabling Edit Layers on create (covered by `ue-landscape-and-foliage`) is not a `layers` count.
- 5.8.4: do not substitute Experimental Mesh Terrain modifiers for Landscape edit layers.
- Both pins: Landmass brushes write into layers; count those brushes in `ue-world-landmass`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Landscape/`, `Engine/Source/Editor/LandscapeEditor/Public/LandscapeEditorModule.h`.

<!-- skill-contract:end -->

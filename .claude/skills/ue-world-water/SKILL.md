---
name: ue-world-water
description: "MUST use when the official Water plugin places water bodies or a water zone and a CCGS_WORLD WATER proof is required. The plugin is experimental on both pins; do not invent AWaterSpline or require 5.8-only MeshPartitionWater on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** World building (official experimental Water plugin). Complements `ue-landscape-and-foliage` (terrain) and leaves PCG water interop as optional, not required.

# Water plugin bodies, zones and mesh

The official plugin is `Water` (`Engine/Plugins/Experimental/Water/Water.uplugin`): `EnabledByDefault` false, `IsExperimentalVersion` true on both pins. Enable it only after sign-off, a lock, and "May I write this to [path]?". Record the experimental risk in the verdict.

Official types on both pins:

- Bodies: `AWaterBody`, `AWaterBodyRiver`, `AWaterBodyLake`, `AWaterBodyOcean`, `AWaterBodyCustom`
- Zone and mesh: `AWaterZone`, `UWaterMeshComponent`, `UWaterBodyComponent`, `UWaterSubsystem`
- Spline on the body: `UWaterSplineComponent` — `AWaterSpline` was not found
- Waves: `UWaterWavesBase`, `UGerstnerWaterWaves`

Optional sibling plugins, also experimental and off by default: `WaterAdvanced`, `WaterExtras`, `PCGWaterInterop`. Do not require them for this proof.

5.8-only and forbidden as a requirement on 5.7.4: `MeshPartitionWater` (`Engine/Plugins/Experimental/MeshPartitionWater/`, experimental).

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi` (the water mesh needs a real RHI).

Proof line:

`CCGS_WORLD WATER pin=<5.7.4|5.8.4> bodies=<int> zones=<int> mesh=<0|1>`

FAIL if the line is missing, if `bodies` is 0, if `zones` is 0, if `mesh` is 0, or if `AWaterSpline` / `MeshPartitionWater` (on 5.7.4) was required.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Enable the official Water plugin (experimental, after sign-off) on pin <5.7.4|5.8.4> and place an AWaterBodyRiver or AWaterBodyLake plus AWaterZone with UWaterMeshComponent on map <MAP>. Launch with -RenderOffScreen. Emit CCGS_WORLD WATER bodies=<int> zones=<int> mesh=<0|1> and FAIL if any is 0.`
2. `Audit water actors on <MAP>. Use UWaterSplineComponent, never AWaterSpline. Do not require MeshPartitionWater on 5.7.4.`

## Execution pack: engine tests (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `Water`, `WaterEditor` | same | `Engine/Plugins/Experimental/Water/Source/*/*.Build.cs` |
| Engine automation tests | 2 editor tests: `Plugins.Water.Landscape` (water in a landscape edit layer) and `Editor.Plugins.Tools.Water` (water types in the content menu), both complex tests with `EditorContext` | same 2 | `Water/Source/Editor/Private/Tests` |

Engine tests on the pin: `python tools/ue_run.py test --filter Plugins.Water` and `--filter Editor.Plugins.Tools.Water`; they need the editor, not a game build. They show that the plugin and its landscape edit layer work on the pin; the project proof is still the water body check in this skill.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the official Water plugin places water bodies or a water zone and must emit `CCGS_WORLD WATER`. Do NOT use it for: landscape sculpting (`ue-landscape-and-foliage`), PCG water interop as a standalone graph, or 5.8-only `MeshPartitionWater` on a 5.7.4 pin.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the map, the expected body types, and whether a `AWaterZone` / `UWaterMeshComponent` must be present.
3. Confirm plugin `Water` on this pin (experimental, off by default). Enable it only after sign-off and a lock. Do not invent `AWaterSpline`. On 5.7.4 treat `MeshPartitionWater` as absent.
4. Place or verify at least one water body and a water zone with a mesh component. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.
5. Capture `CCGS_WORLD WATER`. FAIL if `bodies`, `zones` or `mesh` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `AWaterSpline`; use `UWaterSplineComponent`.
- NEVER require plugin `MeshPartitionWater` on 5.7.4 (5.8-only experimental).
- NEVER enable `Water` without sign-off; it is experimental and off by default.
- NEVER pass `-nullrhi` for a water-mesh proof.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin enable state (experimental risk recorded), body and zone paths, mesh-component presence, and a `CCGS_WORLD WATER pin=... bodies=... zones=... mesh=...` line.
- FAIL if the line is missing, `bodies` is 0, `zones` is 0, `mesh` is 0, `AWaterSpline` was invented, or `MeshPartitionWater` was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `Water` is present, experimental, and enabled only after sign-off
- [ ] At least one official `AWaterBody*` and one `AWaterZone`
- [ ] `UWaterMeshComponent` is present (`mesh=1`)
- [ ] `AWaterSpline` was not invented
- [ ] `MeshPartitionWater` was not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] Engine tests `Plugins.Water.Landscape` and `Editor.Plugins.Tools.Water` were run in the editor on the active pin

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Water` is present (experimental, off by default). Water body, zone, mesh, subsystem and `UWaterSplineComponent` types were found. `AWaterSpline` is absent. `MeshPartitionWater` is absent. A live water place was not executed in this staging pass. |
| 5.8.4 | The same Water plugin and types are present and still experimental. `MeshPartitionWater` exists as a 5.8-only experimental plugin and must not be required on 5.7.4. A live water place was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: requiring `MeshPartitionWater` is a pin miss. `-nullrhi` will not build a water mesh honestly.
- 5.8.4: `MeshPartitionWater` remains experimental and optional; do not silently enable it.
- Both pins: `WaterAdvanced` / `WaterExtras` / `PCGWaterInterop` are optional siblings, not this proof.
- Both pins: the Water engine tests are editor-only (`EditorContext`); running them in a game build reports zero tests.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/Water/Water.uplugin`, `Source/Runtime/Public/WaterSubsystem.h`, water body factories under `Source/Editor`. 5.8-only: `Engine/Plugins/Experimental/MeshPartitionWater/`.
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Experimental/Water/Source/Editor/Private/Tests/WaterInLandscapeEditLayerTest.cpp`, `Tests/Display/WaterExposedInContentMenu.cpp`.
<!-- skill-contract:end -->

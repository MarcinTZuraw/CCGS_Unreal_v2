---
name: ue-procedural-vegetation
description: "Procedural Vegetation Editor (Experimental, plugin ProceduralVegetationEditor): PCG-based vegetation graphs exporting Nanite foliage. 5.7 importer workflow. MUST use when vegetation is generated with the Procedural Vegetation editor."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, world-builder
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Procedural Vegetation Editor (PVE)

PVE is a node-based vegetation creation tool built on PCG. In 5.8 there are three creation workflows: the Grower node (pseudo-botanical growth, primary), Recursive Growth/Grafting, and Import of existing vegetation meshes. Output is a Nanite asset using Nanite Foliage (instancing, GPU skeletal-driven animation, voxels at distance).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (initial release: importer node + skeletal presets, gravity/carve/scale, export to skeletal/static mesh incl. Nanite foliage assemblies). |
| UE 5.8.4 | Experimental (Growth/Grower node, seed generation, skeletal extraction, grafting, object avoidance, trimming, mesher, trunk material compositor). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ProceduralVegetationEditor` | Procedural Vegetation Editor | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Building a tree/shrub library inside the engine.
- Planning vegetation for Nanite Foliage.

## When not to use

Scattering vegetation in the world -> `ue-pcg-framework`. Rendering/wind setup -> `ue-nanite-foliage`.

## Workflow

1. Decide the pin first: **5.7 PVE assets cannot be opened in 5.8** (Epic, "Important Changes 5.7 -> 5.8"). Author PVE graphs on the pin that will ship, or re-author after an engine move.
2. Enable the plugin (Edit > Plugins > Experimental > Other > Procedural Vegetation Editor), restart; per project.
3. Create a graph: Content Browser > Foliage > Procedural Vegetation > Procedural Vegetation Graph; pick a sample graph or blank.
4. 5.8 node categories: Import, Growth (Grower, Grafter Palette, Graft Distributor), Post Growth Modifier, Manual Editing (Trim, TRS, Object Avoidance), Meshing (Mesh Builder), Foliage (Foliage Palette, Foliage Distributor), Export.
5. Export baked assets and place only the exported assets in levels.
6. Generated trees are new binary assets: propose-and-ask per the asset policy and tag provenance as own/generated.

## Verify

- Inspect output in the graph viewport; check the exported asset in a level with Nanite Foliage enabled (`ue-nanite-foliage`).
- Profile foliage density on target hardware; unmeasured = `NOT ASSESSED`.

## Gotchas

- "Do not drop PVE graph output into the world - only exported assets should be added to the world."
- 5.8 removed the Preset Loader (use Growth Data Loader / Profile Loader) and external foliage import (use Foliage Distributor).
- Experimental: substantial architectural changes can happen between releases.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Procedural Vegetation Editor (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-in-unreal-engine?application_version=5.8)
- [Procedural Vegetation Editor (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-pve-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - PVE](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#proceduralvegetationeditor)
- [UE 5.8 release notes - PVE](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#proceduralvegetationeditor(experimental))

## Related skills

- `ue-nanite-foliage`
- `ue-pcg-framework`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when vegetation is generated with the Procedural Vegetation editor. Do NOT use it for: Scattering vegetation in the world -> `ue-pcg-framework`. Rendering/wind setup -> `ue-nanite-foliage`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Decide the pin first: 5.7 PVE assets cannot be opened in 5.8 (Epic, "Important Changes 5.7 -> 5.8"). Author PVE graphs on the pin that will ship, or ...
3. Enable the plugin (Edit > Plugins > Experimental > Other > Procedural Vegetation Editor), restart; per project.
4. Create a graph: Content Browser > Foliage > Procedural Vegetation > Procedural Vegetation Graph; pick a sample graph or blank.
5. 5.8 node categories: Import, Growth (Grower, Grafter Palette, Graft Distributor), Post Growth Modifier, Manual Editing (Trim, TRS, Object Avoidance), ...
6. Export baked assets and place only the exported assets in levels.
7. Generated trees are new binary assets: propose-and-ask per the asset policy and tag provenance as own/generated.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER rely on Experimental vegetation tools in shipping without sign-off.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the generated vegetation asset, its build log and a `stat startfile`/`stat stopfile` capture (Saved/Profiling) plus `stat unit` and `stat gpu` numbers from a Standalone or packaged build.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Feature status per pin is recorded
- [ ] LODs and Nanite settings are checked
- [ ] Performance is measured
- [ ] Inspect output in the graph viewport; check the exported asset in a level with Nanite Foliage enabled (`ue-nanite-foliage`).
- [ ] Profile foliage density on target hardware; unmeasured = `NOT ASSESSED`.
- [ ] "Do not drop PVE graph output into the world - only exported assets should be added to the world."

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental (initial release: importer node + skeletal presets, gravity/carve/scale, export to skeletal/static mesh incl. Nanite foliage assemblies). |
| 5.8.4 | Experimental (Growth/Grower node, seed generation, skeletal extraction, grafting, object avoidance, trimming, mesher, trunk material compositor). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `ProceduralVegetationEditor` (Procedural Vegetation Editor): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-pve-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#proceduralvegetationeditor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#proceduralvegetationeditor(experimental)
<!-- skill-contract:end -->

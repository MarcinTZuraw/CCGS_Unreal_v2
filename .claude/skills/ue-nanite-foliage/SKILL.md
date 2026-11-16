---
name: ue-nanite-foliage
description: "Nanite Foliage (Experimental 5.7+): Nanite Assemblies, Nanite Skinning, Nanite Voxels, Dynamic Wind plugin; enable in Project Settings > Rendering then restart; skeletal-mesh trees with procedural wind. MUST use when foliage uses Nanite."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, world-builder, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Nanite Foliage, Assemblies, Voxels and Dynamic Wind

Nanite Foliage combines three systems: Nanite Assemblies (instanced parts forming one asset), Nanite Skinning (skeletal-driven dynamic behaviour such as wind, avoiding per-material WPO raster bins) and Nanite Voxels (pixel-sized voxels for distant aggregate geometry). Epic targets lifelike animated foliage within a 60 fps budget on current-generation hardware.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (Nanite Assemblies + Blueprint API, Nanite Skinning, Nanite Voxels, USD assembly import, Dynamic Wind plugin, TSR thin geometry detection). |
| UE 5.8.4 | Experimental (doc page present for 5.8; see 5.8 notes for changes). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `DynamicWind` | Dynamic Wind | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `NaniteAssemblyEditorUtils` | Nanite Assembly Editor Utilities | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Dense forests on Nanite-capable targets.
- Replacing WPO wind with skeletal wind.

## When not to use

Authoring trees -> `ue-procedural-vegetation`. Scattering -> `ue-pcg-framework`.

## Workflow

1. Project Settings > Rendering > check **Nanite Foliage**; restart the editor (not on by default; a warning appears when an assembly is loaded without it).
2. Build assemblies from selections (editor tooling) or the Blueprint API; USD schemas can mark assemblies in DCCs.
3. Voxels: Static Mesh Details > Nanite Settings > Shape Preservation = Voxelize. Leave the extra voxel properties at defaults - Epic says some are not working yet.
4. Wind: enable **Dynamic Wind** (Plugins > Rendering, Experimental); create Dynamic Wind Skeletal Data (imported from JSON) classifying bones into Simulation Groups; on an Instanced Skinned Mesh Component select the Transform Provider Data.
5. Animation stops below a screen-size threshold (`r.Skinning.DefaultAnimationMinScreenSize`).

## Verify

- GPU profile of a dense view; compare WPO vs skinned wind cost; unmeasured = `NOT ASSESSED`.

## Gotchas

- Experimental: settings likely to change.
- Experimental features require `technical-director` sign-off before shipping.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Nanite Foliage (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.8)
- [Nanite Foliage (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.7)
- [UE 5.7 release notes - Nanite Foliage](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#nanitefoliageandskinning(experimental))

## Related skills

- `ue-procedural-vegetation`
- `ue-pcg-framework`
- `ue-world-partition`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when foliage uses Nanite. Do NOT use it for: Authoring trees -> `ue-procedural-vegetation`. Scattering -> `ue-pcg-framework`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Project Settings > Rendering > check Nanite Foliage; restart the editor (not on by default; a warning appears when an assembly is loaded without it).
3. Build assemblies from selections (editor tooling) or the Blueprint API; USD schemas can mark assemblies in DCCs.
4. Voxels: Static Mesh Details > Nanite Settings > Shape Preservation = Voxelize. Leave the extra voxel properties at defaults - Epic says some are not ...
5. Wind: enable Dynamic Wind (Plugins > Rendering, Experimental); create Dynamic Wind Skeletal Data (imported from JSON) classifying bones into ...
6. Animation stops below a screen-size threshold (`r.Skinning.DefaultAnimationMinScreenSize`).
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable Nanite foliage without checking overdraw and memory.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a `stat startfile`/`stat stopfile` capture (Saved/Profiling) plus `stat unit` and `stat gpu` numbers from a Standalone or packaged build with the foliage on and off.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Overdraw is measured
- [ ] Wind and WPO cost is checked
- [ ] Feature status per pin is recorded
- [ ] GPU profile of a dense view; compare WPO vs skinned wind cost; unmeasured = `NOT ASSESSED`.
- [ ] Experimental: settings likely to change.
- [ ] Experimental features require `technical-director` sign-off before shipping.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental (Nanite Assemblies + Blueprint API, Nanite Skinning, Nanite Voxels, USD assembly import, Dynamic Wind plugin, TSR thin geometry detection). |
| 5.8.4 | Experimental (doc page present for 5.8; see 5.8 notes for changes). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `DynamicWind` (Dynamic Wind): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `NaniteAssemblyEditorUtils` (Nanite Assembly Editor Utilities): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#nanitefoliageandskinning(experimental)
<!-- skill-contract:end -->

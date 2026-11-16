---
name: ue-landscape-and-foliage
description: "Landscape terrain and Foliage mode on 5.7.4/5.8.4: create/import heightmaps, edit layers, Nanite landscapes and rebuilds, static mesh vs actor foliage. MUST use when terrain is created, sculpted or covered with painted foliage."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, technical-artist, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Landscape and foliage

Landscapes are created from Landscape mode (Shift+2) in Manage: Create New, Import from File, Enable Edit Layers and Material. Edit layers are enabled by default on new landscapes; each layer has lock, visibility and separate heightmap and weightmap alpha, and the default maximum is 8 layers (Project Settings > Landscape: Max Number of Layers). Nanite can be enabled per landscape (Enable Nanite, then Build Data or Build > Build Landscape); both Nanite and non-Nanite data stream and stay in memory because RVT and collision still use the non-Nanite data. Foliage mode (Shift+3) paints Static Mesh Foliage (instanced, preferred for density) or Actor Foliage (Blueprint/native actors, costly at high density).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Creating Landscapes, Edit Layers, Using Nanite with Landscapes, Foliage Mode; text identical to 5.8). `ULandscapeGrassType`, `UFoliageType_InstancedStaticMesh` present. |
| UE 5.8.4 | Documented (same text); same identifiers present. |

## When to use

- A level needs terrain: creating, importing or sculpting a landscape.
- Non-destructive terrain edits by several people or tools (edit layers).
- Painting trees, rocks or props as foliage.

## When not to use

Landscape material layers (`ue-auto-landscape-materials`); procedural grass and RVT (`ue-landscape-rvt-and-grass`); procedural placement (`ue-pcg-framework`); Nanite foliage tuning (`ue-nanite-foliage`); large-world streaming (`ue-world-partition`).

## Workflow

1. Decide the landscape size and component layout from the level design brief and the World Partition plan before creating it.
2. Create the landscape in Manage mode with Enable Edit Layers on; assign the landscape material at creation.
3. Name edit layers by purpose (base, roads, gameplay blockout) and lock layers that are approved; keep within the configured maximum.
4. Import external heightmaps through Import from File rather than sculpting over them, so the source stays reproducible.
5. If Nanite is enabled, rebuild Nanite data (Build Data / Build Landscape) after sculpting and before saving; never leave the out-of-date warning on check-in.
6. Enable Nanite Skirt only when seams appear between Nanite landscape meshes, and record the setting.
7. Paint foliage with Static Mesh Foliage types; use Actor Foliage only for interactive objects, with a density budget.
8. Measure memory and GPU time in a packaged or Standalone build on target hardware.

## Verify

- Screenshot of the edit layer stack and landscape settings, plus a Standalone capture (`stat unit`, memory) on the active pin.
- No "Nanite meshes need to be rebuilt" warning in the saved level.

## Gotchas

- Out-of-date Nanite landscape data is rebuilt at cook time and slows cooks (Epic).
- Nanite landscapes keep both data sets in memory: budget for it.
- Deleting an edit layer deletes its heightmap, weightmap, visibility and Blueprint brush data.
- In-editor performance with non-Nanite rendering is not representative of runtime (Epic).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Creating Landscapes (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-landscapes-in-unreal-engine?application_version=5.8)
- [Creating Landscapes (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-landscapes-in-unreal-engine?application_version=5.7)
- [Landscape Edit Layers (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-edit-layers-in-unreal-engine?application_version=5.8)
- [Landscape Edit Layers (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-edit-layers-in-unreal-engine?application_version=5.7)
- [Using Nanite with Landscapes (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-nanite-with-landscapes-in-unreal-engine?application_version=5.8)
- [Using Nanite with Landscapes (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-nanite-with-landscapes-in-unreal-engine?application_version=5.7)
- [Foliage Mode (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine?application_version=5.8)
- [Foliage Mode (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-auto-landscape-materials`
- `ue-landscape-rvt-and-grass`
- `ue-world-partition`
- `ue-pcg-framework`
- `ue-nanite-foliage`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when terrain is created, imported or sculpted, or foliage is painted. Do NOT use it for: Landscape material layers (`ue-auto-landscape-materials`); procedural grass and RVT (`ue-landscape-rvt-and-grass`); procedural placement ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Decide the landscape size and component layout from the level design brief and the World Partition plan before creating it.
3. Create the landscape in Manage mode with Enable Edit Layers on; assign the landscape material at creation.
4. Name edit layers by purpose (base, roads, gameplay blockout) and lock layers that are approved; keep within the configured maximum.
5. Import external heightmaps through Import from File rather than sculpting over them, so the source stays reproducible.
6. If Nanite is enabled, rebuild Nanite data (Build Data / Build Landscape) after sculpting and before saving; never leave the out-of-date warning on ...
7. Enable Nanite Skirt only when seams appear between Nanite landscape meshes, and record the setting.
8. Paint foliage with Static Mesh Foliage types; use Actor Foliage only for interactive objects, with a density budget.
9. Measure memory and GPU time in a packaged or Standalone build on target hardware.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER check in a Nanite landscape with out-of-date Nanite data; NEVER paint dense Actor Foliage without a budget.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: edit-layer and landscape settings screenshots plus a Standalone stat unit and memory capture on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Edit layers are named and approved layers locked
- [ ] Static Mesh Foliage is used for dense cover
- [ ] Nanite data is rebuilt before save
- [ ] Screenshot of the edit layer stack and landscape settings, plus a Standalone capture (`stat unit`, memory) on the active pin.
- [ ] No "Nanite meshes need to be rebuilt" warning in the saved level.
- [ ] Out-of-date Nanite landscape data is rebuilt at cook time and slows cooks (Epic).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Creating Landscapes, Edit Layers, Using Nanite with Landscapes, Foliage Mode; text identical to 5.8). `ULandscapeGrassType`, `UFoliageType_InstancedStaticMesh` present. |
| 5.8.4 | Documented (same text); same identifiers present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-landscapes-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-landscapes-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-edit-layers-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-edit-layers-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-nanite-with-landscapes-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-nanite-with-landscapes-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

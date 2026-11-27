---
name: ue-niagara-mesh-disintegration
description: "Mesh disintegration/reconstruction in Niagara from documented modules: skeletal/static mesh sampling, Mesh Reproduction Sprite modules, kill volumes, curl noise, paired material dissolve. MUST use when a mesh breaks into or forms from particles."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer, performance-analyst, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Niagara mesh disintegration

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

No Epic page describes a complete disintegration effect; the recipe uses documented parts. Spawn on the mesh: Skeletal Mesh Location / Sample Skeletal Mesh Surface or Skeleton, Static Mesh Location / Sample Static Mesh, Static Mesh Velocity (data interfaces `UNiagaraDataInterfaceSkeletalMesh`, `UNiagaraDataInterfaceStaticMesh`). Initialize/Update Mesh Reproduction Sprite make sprites that reproduce the mesh surface: Render Alignment Custom, Facing Mode Custom Facing, Custom Facing Vector Mask 1,1,1, square skeletal mesh UVs assumed, Overwrite Intrinsic Variables for non-animating meshes, and `Niagara_MeshReproductionSpriteUVs` in the material. Motion and removal: Curl Noise Force, Kill Particles, Kill Particles in Volume. The mesh itself fades with a material dissolve driven by the same parameter.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Niagara module references, event handlers, collisions, linear content; text identical to 5.8). `UNiagaraEffectType`, `UNiagaraSimCache`, `UMovieSceneNiagaraSystemTrack` present in the 5.7.4 tree. |
| UE 5.8.4 | Documented (same text); same identifiers present in 5.8.4. |

## When to use

- A character or prop dissolves into particles (death, teleport, phase-out) or assembles from them.
- A destructible look is needed without physics fracture.

## When not to use

Physical fracture (`ue-physics-chaos`); generic effects (`ue-niagara-vfx`); material-only dissolves (`ue-material-graph-effects`).

## Workflow

1. Write the brief: mesh type (skeletal/static), duration, particle count budget, and whether the mesh is animating.
2. Add the mesh data interface as a User parameter so gameplay passes the target component at runtime.
3. Spawn with the matching Sample/Location module; add Static Mesh Velocity or inherited velocity if the mesh moves.
4. Add Initialize and Update Mesh Reproduction Sprite with the documented renderer settings and the `Niagara_MeshReproductionSpriteUVs` material setup; use Overwrite Intrinsic Variables for non-animating meshes.
5. Animate breakup with Curl Noise Force and age-based scale; remove with Kill Particles or Kill Particles in Volume.
6. Drive one shared progress parameter into both the Niagara User parameter and the mesh material dissolve so they stay in sync.
7. Cap particle count per scalability level and profile at the worst case.

## Verify

- Capture of the full sequence at minimum and maximum scalability on the active pin with particle counts.
- The mesh hides or is destroyed by gameplay after the effect ends (no invisible collider left).

## Gotchas

- Non-square skeletal mesh UVs break Mesh Reproduction Sprite UVs (Epic assumption).
- Sampling a skeletal mesh every frame on CPU is costly: prefer GPU sim when no events are needed.
- Leaving collision on the hidden mesh blocks players.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Particle Spawn Group Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Particle Spawn Group Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Particle Update Group Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Particle Update Group Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Render Module Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/render-module-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Render Module Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/render-module-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Debugging and Optimization in Niagara (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-and-optimization-in-niagara-for-unreal-engine?application_version=5.8)
- [Debugging and Optimization in Niagara (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-and-optimization-in-niagara-for-unreal-engine?application_version=5.7)

## Related skills

- `ue-niagara-vfx`
- `ue-material-graph-effects`
- `ue-niagara-sequenced-effects`
- `ue-physics-chaos`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a mesh dissolves into or forms from Niagara particles. Do NOT use it for: Physical fracture (`ue-physics-chaos`); generic effects (`ue-niagara-vfx`); material-only dissolves (`ue-material-graph-effects`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the brief: mesh type (skeletal/static), duration, particle count budget, and whether the mesh is animating.
3. Add the mesh data interface as a User parameter so gameplay passes the target component at runtime.
4. Spawn with the matching Sample/Location module; add Static Mesh Velocity or inherited velocity if the mesh moves.
5. Add Initialize and Update Mesh Reproduction Sprite with the documented renderer settings and the `Niagara_MeshReproductionSpriteUVs` material setup; ...
6. Animate breakup with Curl Noise Force and age-based scale; remove with Kill Particles or Kill Particles in Volume.
7. Drive one shared progress parameter into both the Niagara User parameter and the mesh material dissolve so they stay in sync.
8. Cap particle count per scalability level and profile at the worst case.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER leave collision on a mesh hidden by the effect; NEVER exceed the particle budget at maximum scalability.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: Niagara Debugger particle counts at minimum and maximum scalability and `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>.VFX;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed that the mesh is hidden or destroyed after the effect.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Mesh is passed as a User parameter
- [ ] One progress value drives Niagara and the material
- [ ] Mesh Reproduction Sprite settings follow the Epic module reference
- [ ] Capture of the full sequence at minimum and maximum scalability on the active pin with particle counts.
- [ ] The mesh hides or is destroyed by gameplay after the effect ends (no invisible collider left).
- [ ] Non-square skeletal mesh UVs break Mesh Reproduction Sprite UVs (Epic assumption).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Niagara module references, event handlers, collisions, linear content; text identical to 5.8). `UNiagaraEffectType`, `UNiagaraSimCache`, `UMovieSceneNiagaraSystemTrack` present in the 5.7.4 tree. |
| 5.8.4 | Documented (same text); same identifiers present in 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/render-module-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/render-module-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-and-optimization-in-niagara-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-and-optimization-in-niagara-for-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

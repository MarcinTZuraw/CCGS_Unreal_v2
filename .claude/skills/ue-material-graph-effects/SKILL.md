---
name: ue-material-graph-effects
description: "Material graph effects without C++: material functions, world-aligned texturing, panners, world position offset with VertexNormalWS, Fresnel-style camera terms, parameters for runtime change. MUST use when a material effect is built in the graph."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, performance-analyst, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Material graph effects

Effects in the Material Editor are built from documented expressions and material functions. Material Functions are reusable graph snippets saved as assets; an edit to a function propagates to every material that uses it. Epic groups shipped functions into Blend, Gradient, Image Adjustment, Math, Misc, Opacity, Particles, Procedurals, Reflections, Shading and Texturing categories. Useful documented building blocks: `WorldAlignedTexture` and `WorldAlignedNormal` (world-space tiling independent of mesh size), `Panner` and `Rotator` (UV animation), `VertexNormalWS` (vertex-shader only, for World Position Offset), `PixelNormalWS`, `CameraVectorWS`, `ObjectPositionWS`, `ActorPositionWS`, `WorldPosition` and `ScreenPosition`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Material Functions, Texturing functions, Coordinates and Vector expression references; text identical to 5.8). |
| UE 5.8.4 | Documented (same text). Substrate-specific nodes are covered by `ue-substrate`, not here. |

## When to use

- A surface effect (dissolve mask, world-aligned dirt, scrolling energy, rim glow, vertex wobble) is built in a material graph.
- A repeated node network should become a material function.
- An effect must change at runtime through parameters.

## When not to use

Parent/instance architecture for a whole project (`ue-master-material-authoring`); C++ dynamic instances and render targets (`ue-cpp-materials-rendering`); landscape layers (`ue-auto-landscape-materials`).

## Workflow

1. Write the effect as a short spec: inputs (parameters), outputs (which material pins), target platforms and shader budget.
2. Search the shipped function categories first; reuse a documented function instead of rebuilding its math.
3. Build the effect in a Material Function with named inputs/outputs so several parents can share it.
4. Expose every artist-tunable value as a Scalar/Vector/Texture parameter with Slider Min/Max; keep internal constants as constants.
5. Use `VertexNormalWS`/`VertexTangentWS` only on vertex-shader inputs such as World Position Offset (Epic restriction); use `PixelNormalWS` for per-pixel terms.
6. For world-scale tiling prefer `WorldAlignedTexture`/`WorldAlignedNormal` over manual UV math.
7. Check shader statistics and the platform preview in the Material Editor for each target feature level before review.
8. Drive runtime changes through a material instance (dynamic instance in C++/Blueprint), never by editing the parent at runtime.

## Verify

- Material Editor stats (instruction counts, samplers) recorded for the final graph on the active pin.
- A side-by-side capture of the effect at minimum and maximum parameter values.

## Gotchas

- World Position Offset moves pixels but not bounds or collision: enlarge bounds if the offset is large.
- Editing a widely used material function recompiles every material using it: schedule it.
- Pixel-shader-only nodes on vertex inputs fail to compile or give wrong results.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Material Functions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.8)
- [Material Functions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.7)
- [Texturing Material Functions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.8)
- [Texturing Material Functions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.7)
- [Coordinates Material Expressions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.8)
- [Coordinates Material Expressions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.7)
- [Vector Material Expressions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine?application_version=5.8)
- [Vector Material Expressions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-master-material-authoring`
- `ue-cpp-materials-rendering`
- `ue-substrate`
- `ue-niagara-mesh-disintegration`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a surface effect is built or changed in the Material Editor graph. Do NOT use it for: Parent/instance architecture for a whole project (`ue-master-material-authoring`); C++ dynamic instances and render targets ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the effect as a short spec: inputs (parameters), outputs (which material pins), target platforms and shader budget.
3. Search the shipped function categories first; reuse a documented function instead of rebuilding its math.
4. Build the effect in a Material Function with named inputs/outputs so several parents can share it.
5. Expose every artist-tunable value as a Scalar/Vector/Texture parameter with Slider Min/Max; keep internal constants as constants.
6. Use `VertexNormalWS`/`VertexTangentWS` only on vertex-shader inputs such as World Position Offset (Epic restriction); use `PixelNormalWS` for ...
7. For world-scale tiling prefer `WorldAlignedTexture`/`WorldAlignedNormal` over manual UV math.
8. Check shader statistics and the platform preview in the Material Editor for each target feature level before review.
9. Drive runtime changes through a material instance (dynamic instance in C++/Blueprint), never by editing the parent at runtime.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER plug vertex-shader-only expressions into pixel inputs; NEVER hard-code values artists must tune.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: Material Editor statistics for the final graph and captures at minimum and maximum parameter values on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Reusable networks live in Material Functions
- [ ] Tunable values are parameters with slider ranges
- [ ] Large World Position Offset has matching bounds
- [ ] Material Editor stats (instruction counts, samplers) recorded for the final graph on the active pin.
- [ ] A side-by-side capture of the effect at minimum and maximum parameter values.
- [ ] World Position Offset moves pixels but not bounds or collision: enlarge bounds if the offset is large.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Material Functions, Texturing functions, Coordinates and Vector expression references; text identical to 5.8). |
| 5.8.4 | Documented (same text). Substrate-specific nodes are covered by `ue-substrate`, not here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

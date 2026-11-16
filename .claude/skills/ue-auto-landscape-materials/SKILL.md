---
name: ue-auto-landscape-materials
description: "Landscape materials that blend layers automatically: Landscape Layer Blend (weight, alpha, height), Layer Sample/Weight/Switch, Layer Coords, world-aligned tiling and slope masks from documented nodes. MUST use when a landscape material is authored."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder, art-director, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Automatic landscape materials

Landscape materials blend target layers by painted weights. Each layer is identified by a case-insensitive name used in the landscape nodes and must be tied to a Landscape Layer Info asset to be paintable. Landscape Layer Blend supports LB Weight Blend (order-independent), LB Alpha Blend (ordered overlay, e.g. snow over rock and grass) and LB Height Blend (weight blend with a height map to break up transitions). Landscape Layer Sample returns the weight of one layer, and Landscape Layer Coords, Layer Switch, Layer Weight and Visibility Mask cover UVs, feature switching and holes. An "automatic" material derives masks in the graph (for example from `PixelNormalWS` for slope or `WorldPosition` for height) and feeds them into the blend so artists paint less; Epic documents the nodes, not a named auto-material feature.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Landscape Materials, Landscape Material Expressions; text identical to 5.8). |
| UE 5.8.4 | Documented (same text). |

A dedicated Epic 'auto material' feature is NOT SOURCEABLE on either pin; build masks only from documented expressions and write their math into the tech-art doc.

## When to use

- Authoring or reviewing the master landscape material.
- Adding slope-, height- or distance-driven layer masks.
- Adding holes (visibility) or a new paint layer.

## When not to use

Sculpting and foliage (`ue-landscape-and-foliage`); RVT and grass output (`ue-landscape-rvt-and-grass`); non-landscape materials (`ue-master-material-authoring`).

## Workflow

1. List the target layers and their Layer Info assets; layer names must be unique and match exactly between paint mode and material nodes.
2. Choose the blend type per layer: LB Weight Blend for base soils, LB Height Blend where texture height should break transitions, LB Alpha Blend for ordered overlays.
3. Derive automatic masks from documented expressions (`PixelNormalWS` for slope, `WorldPosition` for altitude) and expose thresholds as parameters.
4. Tile textures with Landscape Layer Coords or `WorldAlignedTexture`; add a distance-based scale change to hide repetition and record its cost.
5. Use Landscape Visibility Mask for holes and keep it in the parent only if holes are needed.
6. Keep sampler count within the platform limit; measure instructions per layer count in the Material Editor.
7. Create a material instance per biome and expose only thresholds, tints and tiling.
8. Test with paint tools on a test landscape before applying to production levels.

## Verify

- Material Editor stats for the landscape material at the maximum layer count on the active pin.
- Screenshots of a test landscape at flat, medium and steep slope showing the automatic masks.

## Gotchas

- Painting one weight-blend layer to 100% leaves nothing to replace it when erased (Epic).
- Unused target layers still cost memory if they are painted; remove unused paint data.
- Alpha-blend layers depend on list order; reordering changes the result.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Landscape Materials (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.8)
- [Landscape Materials (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.7)
- [Landscape Material Expressions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-material-expressions-in-unreal-engine?application_version=5.8)
- [Landscape Material Expressions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-material-expressions-in-unreal-engine?application_version=5.7)
- [Coordinates Material Expressions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.8)
- [Coordinates Material Expressions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.7)
- [Texturing Material Functions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.8)
- [Texturing Material Functions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-landscape-and-foliage`
- `ue-landscape-rvt-and-grass`
- `ue-master-material-authoring`
- `ue-material-graph-effects`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a landscape material with automatic or painted layer blending is authored or reviewed. Do NOT use it for: Sculpting and foliage (`ue-landscape-and-foliage`); RVT and grass output (`ue-landscape-rvt-and-grass`); non-landscape materials ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List the target layers and their Layer Info assets; layer names must be unique and match exactly between paint mode and material nodes.
3. Choose the blend type per layer: LB Weight Blend for base soils, LB Height Blend where texture height should break transitions, LB Alpha Blend for ...
4. Derive automatic masks from documented expressions (`PixelNormalWS` for slope, `WorldPosition` for altitude) and expose thresholds as parameters.
5. Tile textures with Landscape Layer Coords or `WorldAlignedTexture`; add a distance-based scale change to hide repetition and record its cost.
6. Use Landscape Visibility Mask for holes and keep it in the parent only if holes are needed.
7. Keep sampler count within the platform limit; measure instructions per layer count in the Material Editor.
8. Create a material instance per biome and expose only thresholds, tints and tiling.
9. Test with paint tools on a test landscape before applying to production levels.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER claim an Epic auto-material feature; NEVER exceed the platform sampler limit.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: Material Editor Stats panel numbers at maximum layer count, a `stat gpu` capture on the landscape, and slope/height screenshots on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Layer names match Layer Info assets exactly
- [ ] Blend type per layer is justified
- [ ] Automatic mask thresholds are parameters
- [ ] Material Editor stats for the landscape material at the maximum layer count on the active pin.
- [ ] Screenshots of a test landscape at flat, medium and steep slope showing the automatic masks.
- [ ] Painting one weight-blend layer to 100% leaves nothing to replace it when erased (Epic).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Landscape Materials, Landscape Material Expressions; text identical to 5.8). |
| 5.8.4 | Documented (same text). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-material-expressions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-material-expressions-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

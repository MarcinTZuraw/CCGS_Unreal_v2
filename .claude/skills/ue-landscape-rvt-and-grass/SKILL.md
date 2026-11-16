---
name: ue-landscape-rvt-and-grass
description: "Runtime Virtual Texturing and Landscape Grass on 5.7.4/5.8.4: RVT asset, volume, material types and output node; Landscape Grass Type and Grass Output driven by layer weights. MUST use when landscapes use RVT or procedural grass."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder, performance-analyst, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Landscape RVT and grass

Runtime Virtual Texturing (RVT) needs: a Runtime Virtual Texture asset (size, tile size and material type), a Runtime Virtual Texture Volume placing it in the world, materials that write to it (Runtime Virtual Texture Output) and sample it, and primitives or landscapes assigned to render into it. Material types include Base Color/Normal/Roughness/Specular, a YCoCg variant (less banding), a YCoCg variant with a mask channel, World Height, Displacement and Mask4. The landscape Grass system spawns static meshes from a Landscape Grass Type (Grass Varieties array) driven by a Landscape Grass Output node fed by Landscape Layer Sample; Epic states it works only on Landscape actors.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Runtime Virtual Texturing, Grass Quick Start; text identical to 5.8). `URuntimeVirtualTexture`, `ARuntimeVirtualTextureVolume`, `ULandscapeGrassType` present. |
| UE 5.8.4 | Documented (same text); same identifiers present. |

## When to use

- A landscape uses RVT to cache layer blending or to blend meshes into terrain.
- Grass or small ground cover is driven by landscape paint layers.
- Terrain shading or grass cost must be reduced.

## When not to use

Hand-painted foliage (`ue-landscape-and-foliage`); procedural scatter with PCG (`ue-pcg-framework`); landscape layer blending itself (`ue-auto-landscape-materials`).

## Workflow

1. Create the RVT asset and choose the material type for what the material writes (prefer YCoCg when base colour gradients band).
2. Place a Runtime Virtual Texture Volume covering the landscape and assign the RVT asset; set bounds from the landscape.
3. In the landscape material write with Runtime Virtual Texture Output and sample with Runtime Virtual Texture Sample; use Fix Material Usage after changing the RVT material type.
4. Assign the RVT asset to the landscape and to any mesh that must render into it; disable collision on primitives that only render to RVT (Epic: not automatic).
5. For grass create a Landscape Grass Type with Grass Varieties (mesh, density, scaling, random rotation, align to surface) and connect it via Landscape Grass Output fed by Landscape Layer Sample.
6. Set grass culling distances and density per scalability level; record the instance count budget.
7. Measure GPU time and memory with RVT and grass on and off in a Standalone build.

## Verify

- Standalone captures (`stat unit`, GPU) with RVT/grass on vs off on the active pin.
- Screenshot showing grass appearing only on the painted layer.

## Gotchas

- Grass does not work on non-landscape actors (Epic).
- Changing the RVT material type breaks sampling materials until Fix Material Usage is run.
- RVT stores what the output node receives with no hidden transforms: wrong normal space is written as-is.
- Nanite landscapes still need non-Nanite data for RVT (see `ue-landscape-and-foliage`).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Runtime Virtual Texturing (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine?application_version=5.8)
- [Runtime Virtual Texturing (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine?application_version=5.7)
- [Grass Quick Start (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/grass-quick-start-in-unreal-engine?application_version=5.8)
- [Grass Quick Start (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/grass-quick-start-in-unreal-engine?application_version=5.7)
- [Landscape Materials (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.8)
- [Landscape Materials (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-auto-landscape-materials`
- `ue-landscape-and-foliage`
- `ue-pcg-framework`
- `perf-profile`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a landscape uses Runtime Virtual Texturing or Landscape Grass Types. Do NOT use it for: Hand-painted foliage (`ue-landscape-and-foliage`); procedural scatter with PCG (`ue-pcg-framework`); landscape layer blending itself ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Create the RVT asset and choose the material type for what the material writes (prefer YCoCg when base colour gradients band).
3. Place a Runtime Virtual Texture Volume covering the landscape and assign the RVT asset; set bounds from the landscape.
4. In the landscape material write with Runtime Virtual Texture Output and sample with Runtime Virtual Texture Sample; use Fix Material Usage after ...
5. Assign the RVT asset to the landscape and to any mesh that must render into it; disable collision on primitives that only render to RVT (Epic: not ...
6. For grass create a Landscape Grass Type with Grass Varieties (mesh, density, scaling, random rotation, align to surface) and connect it via Landscape ...
7. Set grass culling distances and density per scalability level; record the instance count budget.
8. Measure GPU time and memory with RVT and grass on and off in a Standalone build.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER change an RVT material type without running Fix Material Usage; NEVER ship grass without culling distances.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: on/off `stat gpu` captures for RVT and grass in a Standalone build and a screenshot of layer-driven grass on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] RVT-only primitives have collision disabled
- [ ] Grass density and culling vary by scalability
- [ ] The RVT volume covers the landscape bounds
- [ ] Standalone captures (`stat unit`, GPU) with RVT/grass on vs off on the active pin.
- [ ] Screenshot showing grass appearing only on the painted layer.
- [ ] Grass does not work on non-landscape actors (Epic).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Runtime Virtual Texturing, Grass Quick Start; text identical to 5.8). `URuntimeVirtualTexture`, `ARuntimeVirtualTextureVolume`, `ULandscapeGrassType` present. |
| 5.8.4 | Documented (same text); same identifiers present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/grass-quick-start-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/grass-quick-start-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

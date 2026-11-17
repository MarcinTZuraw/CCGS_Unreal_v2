---
name: plugin-vrm4u-import-avatars
description: "Use when .vrm avatars are imported with VRM4U: import options, generated skeletal mesh, MToon-style materials (VrmBPFunctionLibrary material helpers), spring bones, and reading the avatar licence via GetVRMMeta before any use."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin VRM4U (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [VRM4U]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, art]
  content_kinds: [mesh, material]
  engine_574: "plugin installed (1.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["VRM4U", "VRM import", "VRoid", "avatar licence", "GetVRMMeta", "MToon"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `VRM4U`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VRM4U: importing VRM avatars with materials, physics and licence metadata

VRM files carry the mesh, materials, spring bones and the author's usage terms. The import is quick; checking those terms and fixing materials for the project's lighting is the real work.

## What the plugin contains (read-only analysis)

- `ULoaderBPFunctionLibrary`: `GetVRMMeta`, `VRMSetLoadMaterialType`, `CopyPhysicsAsset`, `CopyVirtualBone`, `CreateTailBone`, `VRMReTransformHumanoidBone`; `UVrmMetaObject::GetVRMVersion`.
- `UVrmBPFunctionLibrary`: `VRMChangeMaterialParent`, `VRMChangeMaterialShadingModel`, `VRMChangeMaterialBlendMode`, `VRMChangeMaterialTexture`, `VRMChangeMaterialScalarParameter`, `VRMChangeMaterialStaticSwitch`.
- Modules `VRM4U`, `VRM4ULoader`, `VRM4UCapture`, `VRM4URender`, `VRM4UImporter`, `VRM4UEditor`, `VRM4UMisc` (mostly Win64; loader/importer also Mac); depends on IKRig, OSC, LevelSequenceEditor, MovieRenderPipeline. Upstream VRM4U is published as MIT, but this Fab copy has no licence file, so it stays `licencja_nieznana` until checked. Each VRM avatar carries its own licence metadata, separate from the plugin.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/DYLOsVRM6ecbd0e631fdV3/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A VRoid or other VRM avatar must be used in Unreal.

## When not to use

retargeting animation to the avatar (`plugin-vrm4u-retarget-animation`), MetaHumans (`ue-metahuman-creator`).

## Workflow

1. Read the avatar licence fields with `GetVRMMeta` (allowed users, commercial use, modification) and record them; stop if the use is not allowed.
2. Import with an explicit material type and keep the import settings in the evidence.
3. Check spring bones and the physics asset on a walk cycle; fix collisions.
4. Adjust materials for project lighting with the material helpers rather than editing generated assets by hand.
5. Tag the avatar asset with its own licence, separate from the plugin tag.

## Verify

- Licence record per avatar, import settings, and a walk-cycle capture.

## Gotchas found in the plugin

- Avatar licences often forbid commercial or violent use.
- VRM 0.x and 1.0 files differ in metadata.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1/` (read-only; never copied into the project)

## Related skills

- `plugin-vrm4u-retarget-animation`
- `ue-ik-rig-setup`
- `ue-metahuman-creator`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a VRM avatar is imported with VRM4U. Do NOT use it for: retargeting animation to the avatar (`plugin-vrm4u-retarget-animation`), MetaHumans (`ue-metahuman-creator`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the avatar licence fields with `GetVRMMeta` (allowed users, commercial use, modification) and record them.
3. Import with an explicit material type and keep the import settings in the evidence.
4. Check spring bones and the physics asset on a walk cycle.
5. Adjust materials for project lighting with the material helpers rather than editing generated assets by hand.
6. Tag the avatar asset with its own licence, separate from the plugin tag.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); VRM4U (DYLO Fab build) is installed for both pins (1.0 on 5.7.4, 1.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER use an avatar whose licence fields forbid the intended use.
- NEVER merge the avatar licence into the plugin licence tag.
- NEVER ship content derived from this plugin while it is `licencja_nieznana`.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: per-avatar licence record and walk-cycle capture on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Avatar licence read
- [ ] Import settings
- [ ] Spring bones
- [ ] Materials
- [ ] Licence tag

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/DYLOsVRM6ecbd0e631fdV3/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: importer UncookedOnly; editor-only import.
- 5.8.4: same importer API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) VRM4U tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

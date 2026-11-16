---
name: ue-interchange-58
description: "Interchange import framework knowledge for 5.7.4 vs 5.8.4: pipelines, stacks, factories, preview/conflicts, reimport, Blueprint/Python/runtime import, FBX feature flags, 5.8 USD and dialog changes. MUST use when import settings or pipelines change."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, technical-artist, world-builder, devops-engineer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic comes from the CCGS UE 5.7/5.8 feature-coverage gap list; no third-party text or code was used. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Interchange import framework (5.7 vs 5.8)

Interchange is Unreal's format-agnostic, asynchronous, customizable import/export framework, usable at runtime. Imports convert source data into an intermediate node container, run it through a pipeline stack (ordered pipelines per format, configured in Project Settings > Interchange) and create assets with factories. Shipped pipelines: Default Assets, Material, Texture, Scene Assets, Scene Level and Graph Inspector. The import dialog offers basic/source-based filtering, Preview (assets to be created) and a Conflicts Preview on reimport; reimport remembers the stack and options. Imports can be scripted from Blueprint (Get Interchange Manager Scripted -> Import Asset) and Python, and used in cooked builds when the needed pipeline assets are added to Additional Asset Directories to Cook. Formats Interchange does not support fall back to the legacy importers.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Interchange Editor/Framework plugins enabled by default. 5.7 release notes: FBX level import through Interchange is the default path; USD through Interchange experimental for asset import; OBJ into level; Nanite triangle threshold on the generic assets pipeline. CVars `Interchange.FeatureFlags.Import.FBX` and `.FBX.ToLevel` registered in `InterchangeFbxTranslator.cpp`. |
| UE 5.8.4 | 5.8 release notes: import dialog regrouped/renamed (asset type conversion, material create vs reuse); uFBX library experimental for faster FBX import; FBX node visibility mapped to Hidden in Game on level import; USD through Interchange production ready for asset import, experimental for level import; USD Pregen experimental. Same FBX CVars present. |

This is the knowledge skill. Running the CCGS planner/executor importer is `ue-import-interchange`; never run imports on live assets from this skill.

## When to use

- Choosing or editing pipeline stacks for FBX, glTF, USD, OBJ or MaterialX.
- Writing a Python or Blueprint import script, or runtime import in a shipped app.
- Planning an engine upgrade from 5.7 to 5.8 that touches content import.

## When not to use

Executing CCGS import plans (`ue-import-interchange`); DCC export rules (`blender-city-builder` or the asset pipeline docs); asset naming and licensing (`ue-asset-pipeline`).

## Workflow

1. Record the active pin and the source formats; read the Project Settings > Interchange pipeline stacks before changing anything.
2. Prefer a project-owned copy of a default pipeline for custom options; never edit engine-content pipelines in place.
3. Run a first import with Preview on a sample file and check the asset list and types before importing a batch.
4. On reimport read the Conflicts Preview; material assignment changes must be done on the asset afterwards (Epic: the conflict window no longer swaps them).
5. For scripted imports use the Interchange manager from Python or Blueprint with explicit pipeline and content path, and log every created asset path.
6. For runtime import in a cooked app add the pipeline assets to Additional Asset Directories to Cook and test in a packaged build.
7. On 5.8 re-check dialog option names against the 5.8 UI (they were regrouped) and decide per format whether to adopt uFBX (experimental) or USD level import (experimental).
8. Write the chosen stacks and flags into the asset pipeline doc with the pin.

## Verify

- Import log or script output listing created assets with the pipeline stack name, from the active pin.
- A reimport of the same file produces no unexpected conflicts.

## Gotchas

- Import Into Level works only for some formats (Epic page lists glTF and MaterialX; release notes add FBX and OBJ level import).
- Experimental flags (uFBX, USD level import, USD Pregen) need sign-off before production use.
- Pipeline assets missing from the cook break runtime imports only in packaged builds.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Interchange Framework (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)
- [Interchange Framework (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)
- [Importing Assets Using Interchange (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-assets-using-interchange-in-unreal-engine?application_version=5.8)
- [Importing Assets Using Interchange (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-assets-using-interchange-in-unreal-engine?application_version=5.7)
- [Interchange Development Guides (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-development-guides?application_version=5.8)
- [Interchange Development Guides (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-development-guides?application_version=5.7)
- [Unreal Engine 5.8 Release Notes (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8)
- [Unreal Engine 5.7 Release Notes (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7)
- Engine source (both pins): `Engine/Plugins/Interchange/Runtime/Source/Import/Private/Fbx/InterchangeFbxTranslator.cpp` (FBX feature-flag CVars).

## Related skills

- `ue-import-interchange`
- `ue-pie-python`
- `ue-asset-pipeline`
- `ue-build-package`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Interchange pipelines, stacks, scripted or runtime imports change, or a 5.7 to 5.8 upgrade touches import. Do NOT use it for: Executing CCGS import plans (`ue-import-interchange`); DCC export rules (`blender-city-builder` or the asset pipeline docs); asset naming and ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record the active pin and the source formats; read the Project Settings > Interchange pipeline stacks before changing anything.
3. Prefer a project-owned copy of a default pipeline for custom options; never edit engine-content pipelines in place.
4. Run a first import with Preview on a sample file and check the asset list and types before importing a batch.
5. On reimport read the Conflicts Preview; material assignment changes must be done on the asset afterwards (Epic: the conflict window no longer swaps ...
6. For scripted imports use the Interchange manager from Python or Blueprint with explicit pipeline and content path, and log every created asset path.
7. For runtime import in a cooked app add the pipeline assets to Additional Asset Directories to Cook and test in a packaged build.
8. On 5.8 re-check dialog option names against the 5.8 UI (they were regrouped) and decide per format whether to adopt uFBX (experimental) or USD level ...
9. Write the chosen stacks and flags into the asset pipeline doc with the pin.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER edit engine-content pipelines in place; NEVER adopt experimental uFBX or USD level import without sign-off.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the editor import log listing created assets with the pipeline stack and a reimport without new assets on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Preview is checked before batch imports
- [ ] Runtime pipelines are added to the cook
- [ ] 5.8 dialog option names are re-checked
- [ ] Import log or script output listing created assets with the pipeline stack name, from the active pin.
- [ ] A reimport of the same file produces no unexpected conflicts.
- [ ] Import Into Level works only for some formats (Epic page lists glTF and MaterialX; release notes add FBX and OBJ level import).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Interchange Editor/Framework plugins enabled by default. 5.7 release notes: FBX level import through Interchange is the default path; USD through Interchange experimental for asset import; OBJ into level; Nanite triangle threshold on the generic assets pipeline. CVars `Interchange.FeatureFlags.Import.FBX` and `.FBX.ToLevel` registered in `InterchangeFbxTranslator.cpp`. |
| 5.8.4 | 5.8 release notes: import dialog regrouped/renamed (asset type conversion, material create vs reuse); uFBX library experimental for faster FBX import; FBX node visibility mapped to Hidden in Game on level import; USD through Interchange production ready for asset import, experimental for level import; USD Pregen experimental. Same FBX CVars present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written only from the Epic pages below and identifier checks in the installed 5.7.4 and 5.8.4 trees; no third-party text or code.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-assets-using-interchange-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-assets-using-interchange-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-development-guides?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-development-guides?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
<!-- skill-contract:end -->

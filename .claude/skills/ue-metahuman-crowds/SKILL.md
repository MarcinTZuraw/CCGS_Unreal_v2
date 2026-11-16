---
name: ue-metahuman-crowds
description: "UE 5.8 MetaHuman Crowd plugin (Experimental): Crowd Pipeline Collections, Instances, Mass Entity Config and Mass Spawner; card hair, reduced LODs, instanced skinned meshes at distance. MUST use when MetaHuman crowds are generated or rendered."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, technical-artist, world-builder]
engine-pin: "Unreal Engine 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** ai-programmer, technical-artist, world-builder
> **Pin:** Unreal Engine 5.8.4 only (not available on 5.7.4)

# MetaHuman Crowds

MetaHuman Crowds populate levels with large numbers of MetaHumans on top of the MetaHuman Collections system and Mass: you supply characters, grooms and clothing; the crowd pipeline builds optimized assets, spawns with Mass, manages LOD with camera distance (high-fidelity actors close, Instanced Skeletal/Skinned Meshes far) and animates them (Unreal Animation Framework or simple sequences depending on distance). Epic states it scales from tens to thousands of characters and runs on all UE target platforms.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Not available (MetaHumanCrowd plugin absent in 5.7.4). |
| UE 5.8.4 | Experimental. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MetaHumanCrowd` | MetaHuman Crowd | 5.8.4 | 5.8.4: false |
| `MetaHumanCharacter` | MetaHuman Creator | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. This feature exists only on 5.8.4 - on a 5.7 pin stop and report `NOT ASSESSED - not available on the 5.7.4 pin`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Dense background populations (streets, stadiums) in a 5.8 project.
- Budgeting crowd memory/CPU with Mass.

## When not to use

Hero characters -> `ue-metahuman-creator`. Crowd AI logic itself -> `/ue-mass-ai`. 5.7.4: not available.

## Workflow

1. Enable **MetaHuman Crowd** (Edit > Plugins), restart. Optional starting point: the free *MetaHuman Crowd Sample* on Fab (owner must add it to the Epic account; agents cannot).
2. Gather inputs: MetaHuman Characters, MetaHuman-compatible grooms (hair, brows, lashes, optional beards), MetaHuman-compatible clothing (Chaos Outfit or Skeletal Mesh).
3. Create a MetaHuman Collection using the **Crowd Pipeline** and fill its slots; build/generate optimized assets; adjust retained LOD indices in the Collection's build settings if crowds are seen closer than usual.
4. Create MetaHuman Instances (one per distinct appearance) referencing the Collection.
5. Create a Mass Entity Config (spawning, visualization, animation) and place a Mass Spawner in the level.
6. Record licence/provenance of every source character and garment per the project's asset policy before shipping.

## Verify

- Profile with Insights (`/ue-insights-profile`) at target density on the lowest target platform.
- Check the LOD transition distance visually in PIE; report what was not run as `NOT ASSESSED`.

## Gotchas

- Hair becomes card meshes: no strand detail or hair physics on crowd members.
- Higher LODs are stripped from generated meshes.
- Distant characters use the Instanced Skinned Mesh Component and do not run the post-process Anim Blueprint (no animation correctives).
- Experimental: use caution when shipping.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [MetaHuman Crowds](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-crowds-in-unreal-engine?application_version=5.8)
- [Getting Started with MetaHuman Crowds](https://dev.epicgames.com/documentation/en-us/metahuman/getting-started-with-metahuman-crowds-in-unreal-engine?application_version=5.8)
- [Create MetaHuman Crowds](https://dev.epicgames.com/documentation/en-us/metahuman/create-metahuman-crowds-in-unreal-engine?application_version=5.8)
- [UE 5.8 release notes - MetaHuman Crowd](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#populateyourworldwithametahumancrowd)

## Related skills

- `ue-metahuman-creator`
- `ue-mass-ai`
- `ue-mutable`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when MetaHuman crowds are generated or rendered. Do NOT use it for: Hero characters -> `ue-metahuman-creator`. Crowd AI logic itself -> `/ue-mass-ai`. 5.7.4: not available.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable MetaHuman Crowd (Edit > Plugins), restart. Optional starting point: the free *MetaHuman Crowd Sample* on Fab (owner must add it to the Epic ...
3. Gather inputs: MetaHuman Characters, MetaHuman-compatible grooms (hair, brows, lashes, optional beards), MetaHuman-compatible clothing (Chaos Outfit ...
4. Create a MetaHuman Collection using the Crowd Pipeline and fill its slots; build/generate optimized assets; adjust retained LOD indices in the ...
5. Create MetaHuman Instances (one per distinct appearance) referencing the Collection.
6. Create a Mass Entity Config (spawning, visualization, animation) and place a Mass Spawner in the level.
7. Record licence/provenance of every source character and garment per the project's asset policy before shipping.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER spawn crowds without a per-character cost budget.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a `stat startfile`/`stat stopfile` capture (Saved/Profiling) plus `stat unit` and `stat gpu` numbers from a Standalone or packaged build at the planned crowd size on 5.8.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Variety meets art direction
- [ ] LODs switch correctly
- [ ] Cost is measured
- [ ] Profile with Insights (`/ue-insights-profile`) at target density on the lowest target platform.
- [ ] Check the LOD transition distance visually in PIE; report what was not run as `NOT ASSESSED`.
- [ ] Hair becomes card meshes: no strand detail or hair physics on crowd members.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Not available (MetaHumanCrowd plugin absent in 5.7.4). |
| 5.8.4 | Experimental. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `MetaHumanCrowd` (MetaHuman Crowd): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `MetaHumanCharacter` (MetaHuman Creator): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-crowds-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/getting-started-with-metahuman-crowds-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/create-metahuman-crowds-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#populateyourworldwithametahumancrowd
<!-- skill-contract:end -->

---
name: ue-pcg-density-biomes
description: "MUST use when PCG placement density, filters or official Epic biome samples (PCGBiomeCore / PCGBiomeSample) are set up or judged. Complements ue-pcg-framework and ue-pcg-graph-authoring. Do not use third-party or ported biome plugins."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, world-builder, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer (rules, density, official biomes). Complements `ue-pcg-framework`.

# PCG density rules and official biome samples

Density is authored with sampler and filter settings that ship in the official `PCG` plugin, including `UPCGSurfaceSamplerSettings` and `UPCGDensityFilterSettings` (both pins). Official biome content, when needed, comes only from the engine plugins `PCGBiomeCore` and `PCGBiomeSample` under `Engine/Plugins/Experimental/`. Both exist on 5.7.4 and 5.8.4, are not enabled by default, and have no large native biome type surface: `PCGBiomeCore` is a small module (`FPCGBiomeCoreModule`); `PCGBiomeSample` is content-only (no runtime modules in the `.uplugin`). Treat them as Experimental: production use needs `technical-director` sign-off through `/architecture-decision`.

Do not base any step on a studio port, a Marketplace pack, or a plugin that is not in those official engine folders. If a project plugin is not `PCGBiomeCore` or `PCGBiomeSample` as shipped with the engine, it is out of scope and must not be cited as a source.

## Identifiers and plugins checked (2026-11-17)

| Item | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPCGSurfaceSamplerSettings`, `UPCGDensityFilterSettings` | available | available |
| Plugin `PCGBiomeCore` (Experimental, EnabledByDefault false, module `PCGBiomeCore`) | available | available |
| Plugin `PCGBiomeSample` (Experimental, EnabledByDefault false, no modules) | available | available |
| A native class named `UPCGBiome` | not found | not found |

## Proof

After density or official-sample wiring, run the headless generate from `ue-pcg-python-headless`. The `CCGS_PCG_GEN` line must include instance count (or point count) and generation time. FAIL if the count is outside the written density window, or if generation time exceeds the agreed threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCG density, placement filters or official Epic biome sample/core plugins are configured or judged. Do NOT use it for: graph wiring basics (`ue-pcg-graph-authoring`); vegetation editor assets (`ue-procedural-vegetation`); any biome plugin that is not `PCGBiomeCore` or `PCGBiomeSample` as shipped in the engine; the measurement command itself (`ue-pcg-python-headless`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the graph, the intended density window (min and max instance or point count), the official sample or filter nodes to use, and the generation-time threshold.
3. If biome sample content is requested, enable only `PCGBiomeCore` and/or `PCGBiomeSample` from the installed engine tree, with Experimental sign-off. Reject any other biome plugin as out of scope.
4. Express density with official sampler/filter settings (`UPCGSurfaceSamplerSettings`, `UPCGDensityFilterSettings`, or other official nodes confirmed on this pin). Write the expected count window before generating.
5. Enabling a plugin or saving a graph requires a lock and "May I write this to [path]?".
6. Run the headless generate from `ue-pcg-python-headless` and compare instance or point count and time to the written window and threshold.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER base a biome step on a ported, Marketplace, or studio plugin that is not `PCGBiomeCore` or `PCGBiomeSample` in the official engine tree.
- NEVER invent a native class named `UPCGBiome`; it was not found in either tree.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the counted instances fall outside the written window or the time exceeds the threshold.
- NEVER enable Experimental biome plugins in production without `technical-director` sign-off.

### 4. Definition of Done (evidence required)

- Required evidence: the written density window and time threshold, the plugin names actually enabled (official only), the headless command, exit code 0, and the `CCGS_PCG_GEN` line with instance or point count and `time_ms`.
- FAIL if the count is outside the window, if `time_ms` is above the threshold, if a non-official biome plugin was used, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The density window was written before the generate ran
- [ ] Only official sampler/filter nodes or official biome sample content were used
- [ ] Experimental biome plugins, if enabled, have a written sign-off
- [ ] Instance or point count was read from the generate output, not estimated
- [ ] Time over the threshold is FAIL
- [ ] Seeds are recorded so the same density can be reproduced

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UPCGSurfaceSamplerSettings`, `UPCGDensityFilterSettings` present. Official `PCGBiomeCore` and `PCGBiomeSample` present, Experimental, not enabled by default. No `UPCGBiome` class found. Live density generate was not run. |
| 5.8.4 | The same official identifiers and plugins are present. Live density generate was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: official biome plugins are off by default and Experimental. `-nullrhi` can abort the proof run. Do not copy density numbers from a 5.8 capture.
- 5.8.4: same Experimental status. Do not assume sample content paths are identical to 5.7 without opening the installed plugin Content folder.
- Both pins: `PCGBiomeSample` has no runtime module in its `.uplugin`; it is content. A missing sample asset is NOT ASSESSED or FAIL, not a reason to pull in a third-party biome pack.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier and `.uplugin` checks in the official 5.7.4 and 5.8.4 trees on 2026-11-17.
- `Engine/Plugins/PCG/Source/PCG/Public/Elements/PCGSurfaceSampler.h`
- `Engine/Plugins/PCG/Source/PCG/Public/Elements/PCGDensityFilter.h`
- `Engine/Plugins/Experimental/PCGBiomeCore/PCGBiomeCore.uplugin`
- `Engine/Plugins/Experimental/PCGBiomeSample/PCGBiomeSample.uplugin`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->

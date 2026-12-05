---
name: ue-pcg-framework
description: "PCG Framework: 5.7 Production Ready (Editor Mode, standalone graphs, custom types, Polygon2D, GPU nodes, FastGeo interop, Python node); 5.8 manual editing, complex attributes. MUST use when procedural content uses the PCG Framework."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, technical-artist, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** world-builder, level-designer, technical-artist, tools-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# PCG Framework (5.7 Production Ready, 5.8 additions)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

PCG is Epic's procedural content framework (graphs evaluated in-editor or at runtime). This skill covers what changed in 5.7/5.8; the kit's district generator and level tools should prefer these documented nodes over custom code.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Production Ready (plugin PCG not enabled by default on 5.7.4). PCG Python Interop and PCG Geometry Script Interop are separate plugins. |
| UE 5.8.4 | Production Ready (PCG enabled by default on 5.8.4); manual editing, complex attributes, embedded subgraphs, Graph Parameters Editor, faster GPU runtime scatter. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `PCG` | Procedural Content Generation Framework (PCG) | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: true |
| `PCGPythonInterop` | Procedural Content Generation Framework (PCG) Python Interop | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `PCGGeometryScriptInterop` | Procedural Content Generation Framework (PCG) Geometry Script Interop | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `PCGFastGeoInterop` | Procedural Content Generation Framework (PCG) FastGeo Interop | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Designing procedural placement, roads/city blocks, scatter, or asset-generation graphs.
- Choosing between CPU and GPU PCG execution.

## When not to use

Terrain generation on Mesh Terrain -> `ue-mesh-terrain`. Vegetation asset creation -> `ue-procedural-vegetation`.

## Workflow

1. Enable PCG if on 5.7 (plugin off by default there).
2. 5.7 PCG Editor Mode: library of tools (draw spline, paint, create volume) each backed by a PCG graph you can copy and extend.
3. Standalone graphs (5.7): set *Is Standalone Graph* in graph settings to execute without a world/component - for asset creation (meshes, textures, PCG Data Assets).
4. Polygon2D (5.7): Create Polygon 2D, Polygon Operations (union/intersection/difference, cut with splines - e.g. city blocks), Clip Paths, Offset Polygon, Create Surface From Polygon2D + Surface Sampler.
5. GPU (5.7): Scene Capture, Save Texture to Asset, overrides on GPU nodes. Dense static mesh scatter: enable PCG FastGeo Interop and set `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives 1`.
6. Python (5.7): PCG Python Interop adds an *Execute Python Script* node (editor scripting - review like any script).
7. 5.8: mark nodes for non-destructive manual editing (Data Overrides window); complex attributes (arrays, structs, sets, maps; Create/Add Complex Constant); embedded subgraphs; Graph Parameters Editor; new nodes such as Align Points, Apply Spline to Component, Teleport Actors and Components, Get Editor Cameras, metadata array operations.

## Verify

- Generate in a test level and inspect with the data viewport; time graph execution; deterministic seeds for reproducible output.
- Runtime generation: profile on lowest target platform.

## Gotchas

- If PCG Editor Mode shows an error after the 5.7 preview, Epic's note says to reset its settings via the Plugins - PCG Editor Mode entry.
- 5.7 -> 5.8 graphs: retest after upgrade; do not assume node parity backwards.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - PCG](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#proceduralcontentgeneration(pcg))
- [UE 5.8 release notes - PCG](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#proceduralcontentgeneration(pcg))
- [PCG Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [PCG Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)

## Related skills

- `ue-mesh-terrain`
- `ue-procedural-vegetation`
- `ue-world-partition`
- `ue-fast-geometry-streaming`
- `ue-pcg-custom-nodes-cpp`
- `ue-pcg-density-biomes`
- `ue-pcg-graph-authoring`
- `ue-pcg-landscape-splines`
- `ue-pcg-mesh-instancing`
- `ue-pcg-partitioned-world`
- `ue-pcg-perf-budgets`
- `ue-pcg-python-headless`
- `ue-pcg-runtime-generation`

## Merged references (quodsoler, MIT)

The former `ue-cpp-procedural-generation` skill (quodsoler/unreal-engine-skills `ue-procedural-generation`, MIT, Copyright (c) 2025 quodsoler) was merged here so this topic has one canonical skill. Its C++ guidance and per-pin availability table are in [references/quodsoler-ue-procedural-generation.md](references/quodsoler-ue-procedural-generation.md); the files it pointed to are next to it:

- [references/pcg-node-reference.md](references/pcg-node-reference.md)
- [references/procedural-mesh-patterns.md](references/procedural-mesh-patterns.md)

## Execution pack: engine tests and genre profiles (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `PCG`, `PCGCompute`, `PCGEditor` | same | `Engine/Plugins/PCG/Source/*/*.Build.cs` |
| Engine automation tests | 453 unique `Plugins.PCG.*` (largest groups: `AttributePropertySelector`, `Metadata`, `Accessor`, `CopyAttribute`, `AttributeReduce`) | 472 unique; adds the `Plugins.PCG.Compute.*` group | `PCG/Private/Tests`, `PCGEditor` |

Engine tests on the pin: `python tools/ue_run.py test --filter Plugins.PCG`; a narrower filter such as `Plugins.PCG.Metadata` is allowed when the task touches only that area. The count is a check that the plugin loaded, not proof of the project graph. The project test is the headless generation in `ue-pcg-python-headless`, with the seed and point counts logged.

Genre profiles (from `.claude/docs/genres/genres.json`, systems that list this skill):

| Genre | System |
|---|---|
| `roguelike` | Procedural layout from a seed |
| `sandbox_building` | World and terrain generation |

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when procedural content uses the PCG Framework. Do NOT use it for: Terrain generation on Mesh Terrain -> `ue-mesh-terrain`. Vegetation asset creation -> `ue-procedural-vegetation`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable PCG if on 5.7 (plugin off by default there).
3. 5.7 PCG Editor Mode: library of tools (draw spline, paint, create volume) each backed by a PCG graph you can copy and extend.
4. Standalone graphs (5.7): set *Is Standalone Graph* in graph settings to execute without a world/component - for asset creation (meshes, textures, PCG ...
5. Polygon2D (5.7): Create Polygon 2D, Polygon Operations (union/intersection/difference, cut with splines - e.g. city blocks), Clip Paths, Offset ...
6. GPU (5.7): Scene Capture, Save Texture to Asset, overrides on GPU nodes. Dense static mesh scatter: enable PCG FastGeo Interop and set ...
7. Python (5.7): PCG Python Interop adds an *Execute Python Script* node (editor scripting - review like any script).
8. 5.8: mark nodes for non-destructive manual editing (Data Overrides window); complex attributes (arrays, structs, sets, maps; Create/Add Complex ...
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER run heavy PCG graphs at runtime without measuring generation time.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the PCG generation time from the PCG debugger or `stat` output and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Graphs are deterministic with seeds
- [ ] Generation time is measured
- [ ] Feature status per pin is recorded
- [ ] Generate in a test level and inspect with the data viewport; time graph execution; deterministic seeds for reproducible output.
- [ ] Runtime generation: profile on lowest target platform.
- [ ] If PCG Editor Mode shows an error after the 5.7 preview, Epic's note says to reset its settings via the Plugins - PCG Editor Mode entry.
- [ ] Engine tests `Plugins.PCG` (or the narrower group for the task) were run on the active pin before the project generation proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Production Ready (plugin PCG not enabled by default on 5.7.4). PCG Python Interop and PCG Geometry Script Interop are separate plugins. |
| 5.8.4 | Production Ready (PCG enabled by default on 5.8.4); manual editing, complex attributes, embedded subgraphs, Graph Parameters Editor, faster GPU runtime scatter. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `PCG` (Procedural Content Generation Framework (PCG)): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `PCGPythonInterop` (Procedural Content Generation Framework (PCG) Python Interop): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `PCGGeometryScriptInterop` (Procedural Content Generation Framework (PCG) Geometry Script Interop): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `PCGFastGeoInterop` (Procedural Content Generation Framework (PCG) FastGeo Interop): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- 5.7.4: the `Plugins.PCG.Compute.*` test group does not exist; a filter that expects it reports zero tests.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#proceduralcontentgeneration(pcg)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#proceduralcontentgeneration(pcg)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/PCG/Source/PCG/Private/Tests`, `Engine/Plugins/PCG/Source/PCGEditor`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->

---
name: ue-pcg-graph-authoring
description: "MUST use when a PCG graph or subgraph is authored, parameterized or wired (nodes, pins, graph parameters, standalone-graph flag, Blueprint elements). Complements ue-pcg-framework (5.7/5.8 feature status)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [level-designer, world-builder, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer (graph authoring). Complements `ue-pcg-framework`.

# PCG graph authoring

A PCG graph is a `UPCGGraph` (or a `UPCGGraphInstance` on a `UPCGComponent`). Nodes are `UPCGSettings` objects connected as `UPCGNode`. Blueprint-authored logic uses `UPCGBlueprintSettings` / `UPCGBlueprintElement`. Standalone graphs (`bIsStandaloneGraph` / `IsStandaloneGraph`, present on both pins) can run without a world or component and are for asset creation, not level scatter.

This skill is the wiring and parameter step. Density and official biome samples: `ue-pcg-density-biomes`. Mesh spawn and instancing: `ue-pcg-mesh-instancing`. Headless generate-and-measure: `ue-pcg-python-headless`. Custom native nodes: `ue-pcg-custom-nodes-cpp`.

The plugin `PCG` is present on both pins. `EnabledByDefault` is false on 5.7.4 and true on 5.8.4. Enabling it on 5.7.4 edits the `.uproject` and needs a lock plus "May I write this to [path]?".

## Identifiers checked (official `Engine/Plugins/PCG` only, 2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPCGGraph`, `UPCGGraphInstance`, `UPCGNode`, `UPCGSettings` | available | available |
| `UPCGBlueprintSettings`, `UPCGBlueprintElement` | available | available |
| `bIsStandaloneGraph`, `IsStandaloneGraph`, `bUseHierarchicalGeneration` | available | available |
| 5.8 authoring extras such as `UPCGAlignPointsSettings` | not available | available |

## Proof

Resolve the engine root with `python tools/ue_engine_path.py`. After the graph is saved (only with approval), run the headless generate in `ue-pcg-python-headless` on a volume or component that references this graph, or a standalone-graph path if that is the authoring target. The log line `CCGS_PCG_GEN` must name the graph. A graph that cannot be generated is FAIL, not "authored".

On 5.7.4 NEVER pass `-nullrhi`; use `-RenderOffScreen`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG graph or subgraph is created, wired, parameterized or marked standalone, including Blueprint PCG elements. Do NOT use it for: the 5.7/5.8 status overview (`ue-pcg-framework`); density or official biome samples (`ue-pcg-density-biomes`); writing a new native node (`ue-pcg-custom-nodes-cpp`); the headless measurement command itself (`ue-pcg-python-headless`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the graph package path, whether it is standalone, the required node list, graph parameters, and the component or volume that will execute it (if any).
3. Confirm the `PCG` plugin is enabled for this pin (it is off by default on 5.7.4). Enabling it requires a lock and "May I write this to [path]?".
4. Author only nodes whose settings classes exist on the active pin. A 5.8-only node such as `UPCGAlignPointsSettings` on a 5.7.4 pin is forbidden.
5. For a level graph, assign it through `UPCGComponent::SetGraph` / `SetGraphLocal` (or the Python binding confirmed with `dir(unreal.PCGComponent)`). For asset creation, set the standalone-graph flag and do not pretend it scatters into a map.
6. Saving or creating the graph package requires a lock and "May I write this to [path]?".
7. Run the generate proof from `ue-pcg-python-headless` against this graph and keep the `CCGS_PCG_GEN` line.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER take node names from Marketplace or third-party PCG packs (including any studio port of a biome plugin that is not shipped in the engine tree).
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report an ungenerated graph as done.
- NEVER write graph or project files without a lock and "May I write this to [path]?".

### 4. Definition of Done (evidence required)

- Required evidence: the graph package path, the pin, the plugin-enabled state, and a `CCGS_PCG_GEN` log line from a headless generate of this graph (exit code 0) or a written reason the standalone-graph path produced a PCG Data Asset with a file size greater than zero.
- FAIL if generation was not run, if the log line is missing, if a 5.8-only node was placed on 5.7.4, or if the process crashed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every node settings class was confirmed on the active pin
- [ ] Graph parameters that designers will tune are documented on the graph, not hidden in node defaults
- [ ] Standalone versus component execution was an explicit choice
- [ ] 5.8-only nodes were not used on 5.7.4
- [ ] The headless generate log names this graph
- [ ] Seed or parameter values used in the proof are written down so the run can be repeated

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UPCGGraph`, `UPCGGraphInstance`, `UPCGNode`, `UPCGSettings`, `UPCGBlueprintSettings`, `UPCGBlueprintElement`, standalone-graph and hierarchical-generation flags present. Plugin `PCG` not enabled by default. Live graph compile was not run. |
| 5.8.4 | The same core identifiers are present. Additional authoring classes such as `UPCGAlignPointsSettings` are available on this pin only. Plugin `PCG` is enabled by default. Live graph compile was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the project will not load PCG graphs until the plugin is enabled. `-nullrhi` can abort the editor used for the proof. Do not use 5.8 authoring nodes.
- 5.8.4: do not assume a 5.7 project already has the plugin on. Embedded subgraphs and Graph Parameters Editor are documented for this pin; confirm a named node in the installed headers before using it.
- Both pins: `SetGraph` is the networked Blueprint call; `SetGraphLocal` is the local setter. A standalone graph will not fill a `UPCGComponent` in a level.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
- Complementary skill `ue-pcg-framework` for pin-level feature status
<!-- skill-contract:end -->

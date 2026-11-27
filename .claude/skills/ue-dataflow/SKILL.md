---
name: ue-dataflow
description: "Chaos Dataflow node graphs for Cloth, Destruction, Hair, Flesh and MetaHuman setups: 5.7 timeline/sim controls, paint/skin-weight/bone tools. MUST use when Dataflow graphs (Chaos Dataflow editor) are used for simulation or asset setup."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, engine-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Dataflow graphs (Chaos assets) and Chaos Flesh

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Dataflow is a pull-based node graph: nodes produce cached outputs from their inputs. It procedurally authors simulation assets; Chaos Cloth, Destruction, Flesh and Hair share it.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available (Dataflow editor plugin enabled by default); Chaos Flesh plugin available. |
| UE 5.8.4 | Runtime graph evaluation, skeletal mesh authoring, constraint toolkit, in-graph caching; Flesh: layer interactions (fat, muscle, skeletal). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Dataflow` | Editor DataflowGraph | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `ChaosFlesh` | Chaos Flesh | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `DataflowAgent` | DataflowAgent | 5.8.4 | 5.8.4: false |
| `DataflowVolumetricPlugin` | DataflowVolumetric | 5.8.4 | 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Building or debugging a cloth/hair/flesh/destruction asset graph.
- Deciding whether a Dataflow graph can run at runtime (5.8).

## When not to use

Cloth specifics -> `ue-chaos-cloth`; hair -> `ue-chaos-hair`; rigid-body physics -> `ue-physics-chaos`.

## Workflow

1. Open the asset's Dataflow graph; evaluate incrementally - each node caches output.
2. 5.7 tools: timeline and simulation controls, toolbar, Paint Weight Map, Edit Skin Weight, Edit Skeleton Bones (match Skeletal Mesh Editor tools); selection nodes are shared across Destruction/Flesh/Hair.
3. 5.8: runtime graph evaluation, skeletal mesh authoring, geometry merging, more constraint nodes, in-graph caching.
4. Flesh (5.8): procedural interactions between fat, muscle and skeletal layers; flesh nodes use the new Dataflow rendering.

## Verify

- Simulate in the Dataflow editor timeline; then test on a character in PIE; unmeasured cost = `NOT ASSESSED`.

## Gotchas

- Flesh is a sparse, specialised feature - get `technical-director` sign-off before relying on it for gameplay characters.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Dataflow Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/dataflow-overview?application_version=5.8)
- [Dataflow Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/dataflow-overview?application_version=5.7)
- [UE 5.7 release notes - Dataflow](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaosdatafloweditor)
- [UE 5.8 release notes - Dataflow / Flesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaosdatafloweditor)

## Related skills

- `ue-chaos-cloth`
- `ue-chaos-hair`
- `ue-physics-chaos`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Dataflow graphs (Chaos Dataflow editor) are used for simulation or asset setup. Do NOT use it for: Cloth specifics -> `ue-chaos-cloth`; hair -> `ue-chaos-hair`; rigid-body physics -> `ue-physics-chaos`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Open the asset's Dataflow graph; evaluate incrementally - each node caches output.
3. 5.7 tools: timeline and simulation controls, toolbar, Paint Weight Map, Edit Skin Weight, Edit Skeleton Bones (match Skeletal Mesh Editor tools); ...
4. 5.8: runtime graph evaluation, skeletal mesh authoring, geometry merging, more constraint nodes, in-graph caching.
5. Flesh (5.8): procedural interactions between fat, muscle and skeletal layers; flesh nodes use the new Dataflow rendering.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER rely on Dataflow nodes whose status on the active pin is not recorded.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a Dataflow graph evaluation screenshot with the output asset and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Graph outputs are validated in the editor
- [ ] Node status per pin is recorded
- [ ] Results are reproducible
- [ ] Simulate in the Dataflow editor timeline; then test on a character in PIE; unmeasured cost = `NOT ASSESSED`.
- [ ] Flesh is a sparse, specialised feature - get `technical-director` sign-off before relying on it for gameplay characters.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Available (Dataflow editor plugin enabled by default); Chaos Flesh plugin available. |
| 5.8.4 | Runtime graph evaluation, skeletal mesh authoring, constraint toolkit, in-graph caching; Flesh: layer interactions (fat, muscle, skeletal). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Dataflow` (Editor DataflowGraph): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `ChaosFlesh` (Chaos Flesh): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `DataflowAgent` (DataflowAgent): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `DataflowVolumetricPlugin` (DataflowVolumetric): present in 5.8.4; EnabledByDefault 5.8.4: not set - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/dataflow-overview?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/dataflow-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaosdatafloweditor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaosdatafloweditor
<!-- skill-contract:end -->

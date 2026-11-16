---
name: ue-dataflow
description: "Chaos Dataflow node graphs for Cloth, Destruction, Hair, Flesh and MetaHuman setups: 5.7 timeline/sim controls, paint/skin-weight/bone tools; 5.8 runtime evaluation, skeletal mesh authoring, caching; Chaos Flesh layers."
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

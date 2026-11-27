---
name: ue-aiinp-instanced-actors
description: "MUST use when Experimental Instanced Actors are identified or a manager proven with a CCGS_AIINP IACTORS line (AInstancedActorsManager : APartitionActor, UInstancedActorsComponent). Complements Mass spawning."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / world (official Experimental InstancedActors plugin). Complements `ue-mass-spawning` / `ue-mass-representation-lod` (Mass entity spawning and representation, not this manager) and `ue-world-packed-level-actors` (packed level actors, a different path).

# Instanced Actors manager (Experimental)

Plugin `InstancedActors` (`Engine/Plugins/Runtime/InstancedActors/InstancedActors.uplugin`) is present on both pins: `IsExperimentalVersion: true`, `EnabledByDefault: false`. It is Experimental (present-but-limited). Enable only after sign-off. Do not describe it as absent or as a production default.

Owning types (both pins):

- `AInstancedActorsManager` is declared in `InstancedActorsManager.h` as `class AInstancedActorsManager : public APartitionActor`. It is not an `AActor` with no partition parent, and it is not a Mass processor.
- `UInstancedActorsComponent` is declared in `InstancedActorsComponent.h` as `class UInstancedActorsComponent : public UActorComponent`.
- `UInstancedActorsData` is `class UInstancedActorsData : public UObject`.

The plugin also contains Mass processors (for example `UInstancedActorsInitializerProcessor : UMassProcessor`). Those types exist; this skill does not rewrite Mass fragment/processor authoring (`ue-mass-fragments-processors`, `ue-mass-spawning`). Do not invent `AInstancedActor` or require those processors as the only public entry.

`DespawnAllEntities` lives on `AInstancedActorsManager`. Do not attach it to `UInstancedActorsComponent` without checking that header; the manager is the spawn/despawn owner cited here.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP IACTORS pin=<5.7.4|5.8.4> experimental=1 manager=AInstancedActorsManager parent=APartitionActor present=<0|1>`

FAIL if the line is missing, if the manager parent was quoted as a bare `AActor` or as a Mass processor, if the plugin was called absent or treated as production, if this was used as a Mass spawning proof, or if `experimental` is not 1.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, identify official plugin InstancedActors as Experimental (EnabledByDefault false) and prove AInstancedActorsManager : APartitionActor plus UInstancedActorsComponent : UActorComponent. Do not treat the manager as a Mass processor. Do not rewrite Mass spawning here. Emit CCGS_AIINP IACTORS with experimental=1 and FAIL if the parent class is wrong.`
2. `Leave Mass entity spawning and fragments to ue-mass-spawning / ue-mass-fragments-processors. Leave packed level actors to ue-world-packed-level-actors.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Experimental Instanced Actors must be identified or a manager proved with `CCGS_AIINP IACTORS`. Do NOT use it for: Mass spawning or fragments (`ue-mass-spawning`, `ue-mass-fragments-processors`), or packed level actors (`ue-world-packed-level-actors`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether the Experimental plugin may be enabled (sign-off required) and which manager or data assets are in scope.
3. Confirm on this pin that `InstancedActors` is Experimental and off by default, that `AInstancedActorsManager` subclasses `APartitionActor`, and that this is not a Mass spawning proof.
4. After a lock and "May I write this to [paths]?", enable the plugin only with sign-off. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP IACTORS`. FAIL if the parent class was wrong or `experimental` is not 1.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER quote `AInstancedActorsManager` as a Mass processor or as a bare `AActor` without `APartitionActor`.
- NEVER treat the plugin as a production default; it is Experimental and `EnabledByDefault: false`.
- NEVER use this skill as a substitute for `ue-mass-spawning`.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin flag, the manager class and parent, and a `CCGS_AIINP IACTORS pin=... experimental=1 manager=AInstancedActorsManager parent=APartitionActor present=<0|1>` line.
- FAIL if the line is missing, the manager parent was wrong, the plugin was treated as production or absent, this was used as a Mass spawning proof, or `experimental` is not 1.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin marked Experimental, not absent
- [ ] Manager parent is `APartitionActor`
- [ ] Component type is `UInstancedActorsComponent` : `UActorComponent`
- [ ] Mass spawning skills were not used as this proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `InstancedActors` is present and Experimental, off by default. `AInstancedActorsManager`, `UInstancedActorsComponent` and `UInstancedActorsData` are present. A live manager was not spawned in this staging pass. |
| 5.8.4 | The same plugin status and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the manager subclasses `APartitionActor`, not a generic `AActor` and not `UMassProcessor`.
- 5.7.4 and 5.8.4: Mass processors exist inside this plugin; they do not make this a Mass-spawning skill.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Runtime/InstancedActors/InstancedActors.uplugin`
- `Engine/Plugins/Runtime/InstancedActors/Source/InstancedActors/Public/InstancedActorsManager.h`
- `Engine/Plugins/Runtime/InstancedActors/Source/InstancedActors/Public/InstancedActorsComponent.h`
<!-- skill-contract:end -->

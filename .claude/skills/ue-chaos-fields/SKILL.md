---
name: ue-chaos-fields
description: "MUST use when official Chaos Field System commands are authored or applied (UFieldSystemComponent, AFieldSystemActor, URadialFalloff, UOperatorField, UCullingField, AddFieldCommand, ResetFieldSystem). Fracture itself is ue-chaos-destruction."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, world-builder, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer (Field System commands). Complements `ue-chaos-destruction`.

# Chaos Field System

On both pins a field is applied through `UFieldSystemComponent` (`FieldSystemComponent.h`). The actor wrapper is `AFieldSystemActor`. The asset type is `UFieldSystem`. Official component APIs confirmed on both pins are `AddFieldCommand` and `ResetFieldSystem`. Field objects confirmed in `FieldSystemObjects.h` on both pins include `UUniformInteger`, `URadialFalloff`, `UOperatorField`, and `UCullingField`. Use only types you have confirmed in this pin's header; do not invent a `UChaosField` class.

The official plugin is `FieldSystemPlugin` (Beta, `EnabledByDefault` false on both pins). Enable it only after sign-off, a lock, and "May I write this to [path]?".

Fields are a command stream on a component. They do not replace Geometry Collection authoring (`ue-chaos-destruction`) or Dataflow graphs (`ue-dataflow`). After a test, call `ResetFieldSystem` when the written plan says the command list must start empty.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UFieldSystemComponent`, `AFieldSystemActor`, `UFieldSystem` | available | available |
| `AddFieldCommand`, `ResetFieldSystem` | available | available |
| `UUniformInteger`, `URadialFalloff`, `UOperatorField`, `UCullingField` | available | available |
| Plugin `FieldSystemPlugin` (Beta, `EnabledByDefault` false) | available | available |

## Proof

Apply a written field command to a target (usually a Geometry Collection from `ue-chaos-destruction`), run headless, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official affected-object or remaining-cluster count written in the plan. FAIL if the field command was not applied (no official evidence such as a post-command cluster/anchor change), if counts or `time_ms` miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Field System commands are built, applied, or reset against Chaos targets. Do NOT use it for: fracturing a Geometry Collection itself (`ue-chaos-destruction`); Dataflow graphs (`ue-dataflow`); inventing a `UChaosField` type.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the field component or actor, the field objects in the command, the target collection or primitive, and the `bodies` / `time_ms` thresholds.
3. Confirm `FieldSystemPlugin` on this pin and enable it only after sign-off, a lock, and "May I write this to [path]?". Use only official field object types from this pin's `FieldSystemObjects.h`.
4. Apply commands with `AddFieldCommand`. Call `ResetFieldSystem` when the written plan requires a clean command list.
5. Run the headless `CCGS_CHAOS` proof and record official evidence that the target responded.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `UChaosField` or a field type not in this pin's headers.
- NEVER enable `FieldSystemPlugin` without sign-off and a written "May I write".
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when there is no official evidence the field affected the target, or when the `CCGS_CHAOS` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the field component/actor and command list, official evidence the target responded, and a `CCGS_CHAOS` line with `bodies` and `time_ms` against pre-written thresholds.
- FAIL if the command has no official effect evidence, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Commands went through `UFieldSystemComponent::AddFieldCommand`
- [ ] Field objects are official types from this pin
- [ ] `FieldSystemPlugin` had sign-off when enabled
- [ ] `ResetFieldSystem` was used when the plan required a clean list
- [ ] Target response was measured with an official count or state
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Field System component, actor, asset, `AddFieldCommand` / `ResetFieldSystem`, and the listed field objects are present. The plugin is Beta and off by default. A live field run was not executed in this staging pass. |
| 5.8.4 | The same official types are present. A live field run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can hide a visual break even when the field ran. That is a host failure.
- 5.8.4: do not take a 5.9 field node as present on this pin. 5.9 features are not available on the pinned engines.
- Both pins: `AddFieldCommand` appends. Running the proof twice without `ResetFieldSystem` stacks commands and changes `bodies`. A field with no target collection looks like a Field System bug when the collection was never spawned.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 FieldSystem / FieldSystemPlugin trees on 2026-11-17.
- `FieldSystemComponent.h`, `FieldSystemActor.h`, `FieldSystemObjects.h`
<!-- skill-contract:end -->

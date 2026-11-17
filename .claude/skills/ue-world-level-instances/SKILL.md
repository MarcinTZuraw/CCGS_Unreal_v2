---
name: ue-world-level-instances
description: "MUST use when Level Instances are placed, loaded or streamed and a CCGS_WORLD LEVELINST proof is required. Complements World Partition overview; do not use it for Packed Level Actors or HLOD-only level-instance helpers."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [level-designer, world-builder, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Level design (official Level Instance actors and subsystem). Complements `ue-world-partition` (OFPA/map structure) and `ue-world-packed-level-actors` (packed form).

# Level Instances placement and load state

Level Instances are a first-class Engine feature (not a plugin): `ALevelInstance`, `ILevelInstanceInterface`, `ULevelInstanceSubsystem`, `ULevelInstanceComponent`, and `ELevelInstanceRuntimeBehavior` exist on both pins.

`ULevelInstance` as a standalone UClass name appears only as a token inside related headers (for example property-override assets). Author instances as `ALevelInstance` (or another type that implements `ILevelInstanceInterface`); do not invent a `ULevelInstance` actor class.

This skill counts placed instances and whether the subsystem has them loaded. Packed Level Actors (`APackedLevelActor`) belong in `ue-world-packed-level-actors`. HLOD-only helpers such as types in `HLODOnlyLevelInstanceActor.h` are not a substitute for a gameplay Level Instance.

On 5.7.4 use `-RenderOffScreen` for a load-state host, never `-nullrhi`.

Proof line:

`CCGS_WORLD LEVELINST pin=<5.7.4|5.8.4> instances=<int> loaded=<int>`

FAIL if the line is missing, if `instances` is 0, or if `loaded` is 0 when the plan required loaded instances.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Place Level Instance <SOURCE_LEVEL> in map <MAP> as ALevelInstance on pin <5.7.4|5.8.4>. Prove load state via ULevelInstanceSubsystem. Emit CCGS_WORLD LEVELINST instances=<int> loaded=<int> and FAIL if instances is 0.`
2. `List Level Instances in <MAP> that implement ILevelInstanceInterface. Do not count APackedLevelActor here and do not invent a ULevelInstance actor class.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Level Instances are placed, loaded or streamed and must emit `CCGS_WORLD LEVELINST`. Do NOT use it for: Packed Level Actors (`ue-world-packed-level-actors`), World Partition cell counts (`ue-world-wp-streaming`), or HLOD builds (`ue-world-hlod`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the parent map, the source levels to instance, and whether they must be loaded at the proof point.
3. Confirm `ALevelInstance`, `ILevelInstanceInterface` and `ULevelInstanceSubsystem` on this pin. Do not invent a `ULevelInstance` actor class.
4. Place or load the instances (lock and "May I write this to [paths]?" before writes). On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`, when proving load state.
5. Capture `CCGS_WORLD LEVELINST`. FAIL if `instances` is 0, or if `loaded` is 0 when loaded instances were required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a `ULevelInstance` actor class; use `ALevelInstance` / `ILevelInstanceInterface`.
- NEVER treat an `APackedLevelActor` pack as this proof line.
- NEVER pass `-nullrhi` when proving instance load state.

### 4. Definition of Done (evidence required)

- Required evidence: the instance actor paths, subsystem load state, host flags, and a `CCGS_WORLD LEVELINST pin=... instances=... loaded=...` line.
- FAIL if the line is missing, `instances` is 0, `loaded` is 0 when loaded instances were required, or a packed actor was counted as a Level Instance.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Instances are `ALevelInstance` (or `ILevelInstanceInterface`)
- [ ] `ULevelInstanceSubsystem` was used to read load state
- [ ] `instances>=1`; required `loaded` meets the plan
- [ ] Packed Level Actors were not counted here
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD LEVELINST` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `ALevelInstance`, `ILevelInstanceInterface`, `ULevelInstanceSubsystem`, `ULevelInstanceComponent` and `ELevelInstanceRuntimeBehavior` were found. A live instance-load run was not executed in this staging pass. |
| 5.8.4 | The same Level Instance types are present. A live instance-load run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can report an unloaded instance as a placement bug.
- 5.8.4: the same actor/subsystem names apply; do not invent a 5.8-only instance class.
- Both pins: packing the same level into `APackedLevelActor` is a different skill.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Public/LevelInstance/`, `Engine/Source/Runtime/Engine/Private/LevelInstance/LevelInstanceComponent.cpp`.

<!-- skill-contract:end -->

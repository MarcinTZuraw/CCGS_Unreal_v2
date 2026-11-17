---
name: ue-world-packed-level-actors
description: "MUST use when a level is packed into an APackedLevelActor and a CCGS_WORLD PLA proof is required. Complements ue-world-level-instances; do not invent UPackedLevelActor."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, world-builder, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / world (official pack builder and packed actors). Complements `ue-world-level-instances` (unpacked Level Instances) and `ue-world-hlod` (HLOD actors).

# Packed Level Actors

A Packed Level Actor is the packed form of a Level Instance. Official types on both pins:

- Actor `APackedLevelActor` (`Engine/Source/Runtime/Engine/Private/PackedLevelActor/PackedLevelActor.cpp`)
- Builder `FPackedLevelActorBuilder`

`UPackedLevelActor` was not found — do not invent it.

Packing collapses the source level's components into the packed actor. Count the packed actors and the component total the builder produced. This is not a Level Instance load-state proof and not an HLOD build.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_WORLD PLA pin=<5.7.4|5.8.4> packed=<int> components=<int>`

FAIL if the line is missing, if `packed` is 0, if `components` is 0, or if `UPackedLevelActor` was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Pack source level <SOURCE_LEVEL> into APackedLevelActor in map <MAP> on pin <5.7.4|5.8.4> using FPackedLevelActorBuilder. Emit CCGS_WORLD PLA packed=<int> components=<int> and FAIL if either is 0.`
2. `Audit packed actors in <MAP>. Count only APackedLevelActor. Do not invent UPackedLevelActor and do not count unpacked ALevelInstance.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a level is packed into `APackedLevelActor` and must emit `CCGS_WORLD PLA`. Do NOT use it for: Level Instance load state (`ue-world-level-instances`) or HLOD builds (`ue-world-hlod`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the source level, the destination packed-actor path, and the expected component floor.
3. Confirm `APackedLevelActor` and `FPackedLevelActorBuilder` on this pin. Do not invent `UPackedLevelActor`.
4. Run the pack builder only after a lock and "May I write this to [path]?". On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_WORLD PLA`. FAIL if `packed` is 0 or `components` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UPackedLevelActor`; the official actor is `APackedLevelActor`.
- NEVER treat an unpacked `ALevelInstance` as a packed proof.
- NEVER pass `-nullrhi` for a pack that must instantiate components.

### 4. Definition of Done (evidence required)

- Required evidence: the source level, the packed actor path, component count, and a `CCGS_WORLD PLA pin=... packed=... components=...` line.
- FAIL if the line is missing, `packed` is 0, `components` is 0, or `UPackedLevelActor` was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Actor is `APackedLevelActor` produced by `FPackedLevelActorBuilder`
- [ ] `packed>=1` and `components>=1`
- [ ] `UPackedLevelActor` was not invented
- [ ] Unpacked Level Instances were not counted as packed
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD PLA` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `APackedLevelActor` and `FPackedLevelActorBuilder` were found. `UPackedLevelActor` was not. A live pack was not executed in this staging pass. |
| 5.8.4 | The same packed-actor type and builder are present. A live pack was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: packing under `-nullrhi` can yield a component count of 0 that looks like a builder bug.
- 5.8.4: the same official names apply; do not invent a 5.8-only pack class.
- Both pins: an `ALevelInstance` that still points at the source level is not packed.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/PackedLevelActor/PackedLevelActor.cpp`.

<!-- skill-contract:end -->

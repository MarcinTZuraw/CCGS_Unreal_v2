---
name: ue-niagara-flamethrower
description: "Flamethrower-style continuous Niagara stream from documented modules: cone spawn/velocity, collision, curl noise, colour by speed, light renderer, gameplay-side damage traces. MUST use when a sustained fire or spray stream is built."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer, performance-analyst, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Niagara flamethrower-style stream

Epic has no flamethrower page; this recipe is assembled only from documented Niagara pieces. Spawn: Spawn Rate in Emitter Update, Cone Location and Add Velocity in Cone. Motion: Curl Noise Force, Drag/Gravity forces and the Collision module, which must sit immediately before the solver; on CPU it casts rays, on GPU it uses depth buffer, distance fields or GPU ray tracing collisions. Look: Scale Color by Speed, a light renderer for emitted light (Epic: particle effects that emit light) and a dark smoke secondary emitter (Epic: dark smoke effect). Damage MUST come from gameplay traces in Blueprint/C++, not from particles: Niagara events are CPU-only and particles are visual.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Niagara module references, event handlers, collisions, linear content; text identical to 5.8). `UNiagaraEffectType`, `UNiagaraSimCache`, `UMovieSceneNiagaraSystemTrack` present in the 5.7.4 tree. |
| UE 5.8.4 | Documented (same text); same identifiers present in 5.8.4. |

Anything not on the cited Epic pages (for example a named 'flamethrower' template) is NOT SOURCEABLE on both pins.

## When to use

- A weapon or hazard emits a continuous stream of fire, steam, foam or liquid.
- A stream must stop at walls and spread on surfaces.
- Fire light and smoke must stay within the VFX budget.

## When not to use

One-shot impacts and generic Niagara setup (`ue-niagara-vfx`); budget audit (`ue-niagara-vfx` budget audit section); damage, traces and collision channels (`ue-physics-chaos`).

## Workflow

1. Write the brief: range, cone angle, duration, on-screen count, target platforms and frame budget for the effect.
2. Create the system with a core flame emitter: Spawn Rate (Emitter Update), Cone Location, Add Velocity in Cone and lifetime tied to the brief range.
3. Add Curl Noise Force and Drag for turbulence; add Scale Color by Speed so slow particles cool down.
4. Add the Collision module directly before the solver; choose CPU ray collisions for few particles or GPU depth/distance-field collisions for many, and record the choice.
5. Add a secondary smoke emitter and a light renderer with a small light count; gate the light by scalability.
6. Expose User parameters for on/off and intensity; drive them from the weapon Blueprint, never by editing the asset.
7. Implement damage with a gameplay trace or overlap shape that matches the visual cone (`ue-physics-chaos`); never derive damage from particle events.
8. Assign an Effect Type with scalability and budget, then profile with the Niagara Debugger at worst-case count.

## Verify

- Niagara Debugger or `stat` capture at worst-case on-screen count on the active pin.
- A test shows damage applied by the gameplay trace with the effect disabled (visual and gameplay are decoupled).

## Gotchas

- GPU collisions only see what is in the depth buffer or distance fields: off-screen walls are missed.
- Lights from particles are expensive: cap them per scalability level.
- Fixed bounds are required for GPU emitters; a long stream needs bounds that cover the full range.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Particle Spawn Group Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Particle Spawn Group Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Particle Update Group Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Particle Update Group Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Collisions in Niagara (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.8)
- [Collisions in Niagara (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.7)
- [Particle effects that emit light (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-particle-effects-that-emit-light-in-unreal-engine?application_version=5.8)
- [Particle effects that emit light (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-particle-effects-that-emit-light-in-unreal-engine?application_version=5.7)
- [Dark smoke effect (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-a-dark-smoke-effect-in-unreal-engine?application_version=5.8)
- [Dark smoke effect (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-a-dark-smoke-effect-in-unreal-engine?application_version=5.7)
- [Effect Types (budgeting) (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/performance-budgeting-using-effect-types-in-niagara-for-unreal-engine?application_version=5.8)
- [Effect Types (budgeting) (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/performance-budgeting-using-effect-types-in-niagara-for-unreal-engine?application_version=5.7)

## Related skills

- `ue-niagara-vfx`
- `ue-niagara-vfx`
- `ue-physics-chaos`
- `ue-niagara-sequenced-effects`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a sustained fire, steam or spray stream effect is built in Niagara. Do NOT use it for: One-shot impacts and generic Niagara setup (`ue-niagara-vfx`); budget audit (`ue-niagara-vfx` budget audit section); damage, traces and collision ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the brief: range, cone angle, duration, on-screen count, target platforms and frame budget for the effect.
3. Create the system with a core flame emitter: Spawn Rate (Emitter Update), Cone Location, Add Velocity in Cone and lifetime tied to the brief range.
4. Add Curl Noise Force and Drag for turbulence; add Scale Color by Speed so slow particles cool down.
5. Add the Collision module directly before the solver; choose CPU ray collisions for few particles or GPU depth/distance-field collisions for many, and ...
6. Add a secondary smoke emitter and a light renderer with a small light count; gate the light by scalability.
7. Expose User parameters for on/off and intensity; drive them from the weapon Blueprint, never by editing the asset.
8. Implement damage with a gameplay trace or overlap shape that matches the visual cone (`ue-physics-chaos`); never derive damage from particle events.
9. Assign an Effect Type with scalability and budget, then profile with the Niagara Debugger at worst-case count.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER apply damage from particle events or particle collisions; NEVER leave particle lights uncapped.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a worst-case Niagara Debugger or stat capture and a test proving damage comes from the gameplay trace on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Collision sits directly before the solver
- [ ] Gameplay trace matches the visual cone
- [ ] Effect Type and scalability are assigned
- [ ] Niagara Debugger or `stat` capture at worst-case on-screen count on the active pin.
- [ ] A test shows damage applied by the gameplay trace with the effect disabled (visual and gameplay are decoupled).
- [ ] GPU collisions only see what is in the depth buffer or distance fields: off-screen walls are missed.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Niagara module references, event handlers, collisions, linear content; text identical to 5.8). `UNiagaraEffectType`, `UNiagaraSimCache`, `UMovieSceneNiagaraSystemTrack` present in the 5.7.4 tree. |
| 5.8.4 | Documented (same text); same identifiers present in 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-spawn-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-particle-effects-that-emit-light-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-particle-effects-that-emit-light-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

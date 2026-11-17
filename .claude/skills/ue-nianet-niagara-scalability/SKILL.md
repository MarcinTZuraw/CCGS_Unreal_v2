---
name: ue-nianet-niagara-scalability
description: "MUST use when a Niagara Effect Type or scalability settings must be proven with a CCGS_NIANET SCALE line under fx.Niagara.QualityLevel. Complements the budget-audit checklist in ue-niagara-vfx."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (official Effect Type and quality-level proof). Complements `ue-niagara-vfx` (which already requires an Effect Type in its audit) and `ue-nianet-niagara-perf`.

# Niagara Effect Types and scalability proof

`ue-niagara-vfx` already asks every system to have an Effect Type and mentions `stat Niagara`. This skill is the hard proof under a chosen quality level.

Official types and CVars on both pins:

- `UNiagaraEffectType`, `FNiagaraSystemScalabilitySettings`, `FNiagaraEmitterScalabilitySettings`, `FNiagaraPlatformSet`
- `CullProxyMode`, `MaxGlobalBudgetUsage` (on the effect type)
- CVar `fx.Niagara.QualityLevel` (`NiagaraPlatformSet.cpp`)
- Debug HUD `fx.Niagara.Debug.Hud` (already sourced in `ue-niagara-vfx`)

Set a quality level, confirm the system has an Effect Type, and record whether the system stays active or is culled. Written instance/cull expectations belong in the evidence. Numeric `time_ms` budgets stay in `ue-nianet-niagara-perf`.

Do not require 5.8-only `NiagaraInsights` on 5.7.4.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_NIANET SCALE pin=<5.7.4|5.8.4> systems=<int> effecttypes=<int> quality=<int> active=<int>`

FAIL if the line is missing, if `systems` is 0, if `effecttypes` is 0, or if a required system has no Effect Type.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Set fx.Niagara.QualityLevel=<N> on pin <5.7.4|5.8.4> for systems <NS_LIST>. Confirm each has a UNiagaraEffectType. Launch with -RenderOffScreen. Emit CCGS_NIANET SCALE systems=<int> effecttypes=<int> quality=<N> active=<int> and FAIL if any required system lacks an Effect Type.`
2. `Do not use this run as a millisecond budget. Hand time_ms to ue-nianet-niagara-perf. Do not require NiagaraInsights on 5.7.4.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Niagara Effect Type or scalability setting must be proven with `CCGS_NIANET SCALE` under `fx.Niagara.QualityLevel`. Do NOT use it for: the general VFX integration audit (`ue-niagara-vfx`) or written millisecond budgets (`ue-nianet-niagara-perf`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Niagara systems, the required `UNiagaraEffectType`, the `fx.Niagara.QualityLevel` value, and the expected `active` count at that quality.
3. Confirm `UNiagaraEffectType`, scalability structs and `fx.Niagara.QualityLevel` on this pin. Do not require `NiagaraInsights` on 5.7.4 (5.8-only plugin).
4. Apply the quality level on a host with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`). Confirm each system has an Effect Type and record `active` versus the plan.
5. Capture `CCGS_NIANET SCALE`. FAIL if `systems` is 0, if `effecttypes` is 0, or if a required system has no Effect Type.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER leave a required system without a `UNiagaraEffectType` and report PASS.
- NEVER require plugin `NiagaraInsights` on 5.7.4 (5.8-only).
- NEVER treat this line as a `time_ms` budget (`ue-nianet-niagara-perf`).
- NEVER pass `-nullrhi` when counting active systems.

### 4. Definition of Done (evidence required)

- Required evidence: the system paths, Effect Type assets, `fx.Niagara.QualityLevel` value, active count, and a `CCGS_NIANET SCALE pin=... systems=... effecttypes=... quality=... active=...` line.
- FAIL if the line is missing, `systems` is 0, `effecttypes` is 0, or a required system has no Effect Type.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every required system has a `UNiagaraEffectType`
- [ ] `fx.Niagara.QualityLevel` was set to the planned value
- [ ] `active` is recorded at that quality
- [ ] `NiagaraInsights` was not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET SCALE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UNiagaraEffectType`, scalability structs, `MaxGlobalBudgetUsage` and `fx.Niagara.QualityLevel` were found. Plugin `NiagaraInsights` is absent on this pin. A live quality-level run was not executed in this staging pass. |
| 5.8.4 | The same Effect Type and quality-level CVar are present. Plugin `NiagaraInsights` exists on 5.8.4 (default-on) and must not be required on 5.7.4. A live quality-level run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not call `NiagaraInsights`. `-nullrhi` will under-count active GPU systems.
- 5.8.4: `NiagaraInsights` is optional and must not be back-ported as a 5.7 requirement.
- Both pins: a tick in the `ue-niagara-vfx` audit checklist is not this proof line.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/FX/Niagara/Source/Niagara/Private/NiagaraEffectType.cpp`, `NiagaraPlatformSet.cpp` (`fx.Niagara.QualityLevel`).

<!-- skill-contract:end -->

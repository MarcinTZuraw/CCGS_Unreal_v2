---
name: ue-nianet-niagara-sim-stages
description: "MUST use when Niagara Simulation Stages are added or verified and a CCGS_NIANET SIMSTAGE proof is required. Complements ue-niagara-vfx module order; do not use it for custom HLSL modules alone."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, tools-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine (official simulation-stage objects). Complements `ue-niagara-vfx` (module order) and `ue-niagara-custom-modules`.

# Niagara Simulation Stages

Module order in a regular stack stays in `ue-niagara-vfx`. This skill proves Simulation Stages.

Official types on both pins:

- `UNiagaraSimulationStageBase`, `UNiagaraSimulationStageGeneric`
- Compile/shader identifiers `FNiagaraSimulationStage`, `FNiagaraSimulationStageGeneric`, `SimulationStageMetaData`

Count stages on the emitter/system and record iteration setup only from properties actually present on `UNiagaraSimulationStageGeneric` on this pin (do not invent a stage-count CVar). Custom modules without a simulation stage object do not satisfy this proof.

On 5.7.4, if an editor or GPU stage is proven, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_NIANET SIMSTAGE pin=<5.7.4|5.8.4> stages=<int> enabled=<int>`

FAIL if the line is missing, if `stages` is 0, or if `enabled` is 0 when stages were required.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Add UNiagaraSimulationStageGeneric stages to emitter <NE_ASSET> on pin <5.7.4|5.8.4>. Emit CCGS_NIANET SIMSTAGE stages=<int> enabled=<int> and FAIL if stages is 0.`
2. `Audit simulation stages on <NS_ASSET>. Count only UNiagaraSimulationStageBase subclasses, not loose custom modules.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Niagara Simulation Stages are added or verified and must emit `CCGS_NIANET SIMSTAGE`. Do NOT use it for: ordinary module-stack order (`ue-niagara-vfx`) or writing a custom module without a simulation stage (`ue-niagara-custom-modules`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the emitter or system, the expected stage count, and whether the stages must be enabled at the proof point.
3. Confirm `UNiagaraSimulationStageBase` / `UNiagaraSimulationStageGeneric` on this pin. Do not invent stage CVars. Do not count a loose custom module as a stage.
4. Add or verify the stages (lock and ask before writes). On 5.7.4, if a GPU stage is proven, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET SIMSTAGE`. FAIL if `stages` is 0, or if `enabled` is 0 when stages were required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a Simulation Stage console variable.
- NEVER treat a custom Niagara module alone as a simulation stage.
- NEVER pass `-nullrhi` for a GPU simulation-stage proof.

### 4. Definition of Done (evidence required)

- Required evidence: the system/emitter path, the stage class names, enabled vs present counts, and a `CCGS_NIANET SIMSTAGE pin=... stages=... enabled=...` line.
- FAIL if the line is missing, `stages` is 0, or `enabled` is 0 when stages were required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Stages are `UNiagaraSimulationStageBase` / `UNiagaraSimulationStageGeneric`
- [ ] `stages>=1`; required `enabled` meets the plan
- [ ] Custom modules without a stage object were not counted
- [ ] 5.7.4 GPU proofs used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET SIMSTAGE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UNiagaraSimulationStageBase`, `UNiagaraSimulationStageGeneric` and related compile identifiers were found. A live stage authoring pass was not executed in this staging pass. |
| 5.8.4 | The same Simulation Stage types are present. A live stage authoring pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a GPU stage under `-nullrhi` will not run honestly.
- 5.8.4: do not require 5.8-only `NiagaraToolsets` for this proof.
- Both pins: module order in `ue-niagara-vfx` is not a stage count.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/FX/Niagara` headers for `UNiagaraSimulationStageBase` / `UNiagaraSimulationStageGeneric`.

<!-- skill-contract:end -->

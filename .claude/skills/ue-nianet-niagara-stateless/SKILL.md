---
name: ue-nianet-niagara-stateless
description: "MUST use when a Niagara Stateless emitter is authored or proven and a CCGS_NIANET STATELESS line is required. Stateless types exist on both pins; do not invent LightweightEmitter or UNiagaraLightweightEmitter classes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, performance-analyst, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine (official UNiagaraStatelessEmitter, present on both pins). Complements `ue-niagara-vfx` (standard emitters, CPU vs GPU) and `ue-nianet-niagara-scalability`.

# Niagara Stateless emitters

Standard emitter authoring stays in `ue-niagara-vfx`. This skill is the Stateless emitter proof. Official types exist on both 5.7.4 and 5.8.4:

- `UNiagaraStatelessEmitter` (`UNiagaraEmitterBase`) in `NiagaraStatelessEmitter.h`
- `UNiagaraStatelessEmitterTemplate`, `UNiagaraStatelessModule`, `FNiagaraStatelessSpawnInfo`, `FNiagaraStatelessEmitterData`
- Identifier `bIsStateless` and `ENiagaraEmitterMode` (editor/validation)

The tokens `LightweightEmitter` and `UNiagaraLightweightEmitter` were not found in either official tree. Do not invent them. If a document says "lightweight", map the work to `UNiagaraStatelessEmitter` or report NOT SOURCEABLE.

On 5.7.4 use `-RenderOffScreen` for a spawn proof, never `-nullrhi`.

Proof line:

`CCGS_NIANET STATELESS pin=<5.7.4|5.8.4> emitters=<int> templates=<int>`

FAIL if the line is missing, if `emitters` is 0, or if a `UNiagaraLightweightEmitter` type was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Add a UNiagaraStatelessEmitter to system <NS_ASSET> on pin <5.7.4|5.8.4>. Emit CCGS_NIANET STATELESS emitters=<int> templates=<int> and FAIL if emitters is 0. Do not invent UNiagaraLightweightEmitter.`
2. `Audit <NS_ASSET> for bIsStateless / UNiagaraStatelessEmitter. Count only official Stateless types.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Niagara Stateless emitter is authored or proven and must emit `CCGS_NIANET STATELESS`. Do NOT use it for: ordinary Niagara emitters (`ue-niagara-vfx`), simulation stages (`ue-nianet-niagara-sim-stages`), or inventing a Lightweight emitter class.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Niagara system, the expected `UNiagaraStatelessEmitter` count, and any template asset.
3. Confirm `UNiagaraStatelessEmitter` / `UNiagaraStatelessEmitterTemplate` on this pin. Treat `UNiagaraLightweightEmitter` and `LightweightEmitter` as absent on both pins.
4. Author or verify the stateless emitter (lock and ask before writes). On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET STATELESS`. FAIL if `emitters` is 0 or an unsourced Lightweight class was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UNiagaraLightweightEmitter` or a `LightweightEmitter` class; those tokens were not found.
- NEVER count a standard (stateful) emitter as this proof.
- NEVER pass `-nullrhi` for a spawn/render check of a stateless emitter.

### 4. Definition of Done (evidence required)

- Required evidence: the system path, the `UNiagaraStatelessEmitter` count, template names, and a `CCGS_NIANET STATELESS pin=... emitters=... templates=...` line.
- FAIL if the line is missing, `emitters` is 0, or an unsourced Lightweight emitter class was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Emitters are `UNiagaraStatelessEmitter` (optionally with `UNiagaraStatelessEmitterTemplate`)
- [ ] `emitters>=1`
- [ ] `UNiagaraLightweightEmitter` was not invented
- [ ] Stateful emitters were not counted here
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET STATELESS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UNiagaraStatelessEmitter`, templates, modules and `FNiagaraStatelessSpawnInfo` were found. `UNiagaraLightweightEmitter` is absent. A live stateless authoring pass was not executed in this staging pass. |
| 5.8.4 | The same Stateless types are present. `UNiagaraLightweightEmitter` is still absent. A live stateless authoring pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Stateless is already in this tree; do not treat it as 5.8-only.
- 5.8.4: still do not invent a Lightweight class name.
- Both pins: a CPU/GPU choice in `ue-niagara-vfx` is not a Stateless proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/FX/Niagara/Source/Niagara/Internal/Stateless/NiagaraStatelessEmitter.h`.

<!-- skill-contract:end -->

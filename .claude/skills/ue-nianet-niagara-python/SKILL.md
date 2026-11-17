---
name: ue-nianet-niagara-python
description: "MUST use when headless Python validation inspects Niagara types (Data Channels, Stateless, Simulation Stages, Effect Types, Baker outputs) and emits CCGS_NIANET PY. Not for UMG or World Partition queries."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (Editor Python against Niagara objects). Complements `ue-ui-python-validation` (UMG/string tables) and `ue-world-python-validation` (World Partition, Water, Landscape).

# Python validation of official Niagara types

UI and World Python hosts already exist. This skill is only the Niagara-object query.

The script must import and query official Niagara types that this batch sources, for example:

- `unreal.NiagaraDataChannelAsset`, `unreal.NiagaraDataChannelLibrary`
- `unreal.NiagaraStatelessEmitter` (do not query a Lightweight emitter class)
- `unreal.NiagaraSimulationStageBase` / `unreal.NiagaraSimulationStageGeneric`
- `unreal.NiagaraEffectType`
- `unreal.NiagaraBakerOutputTexture2D` or another official `NiagaraBakerOutput` subclass

Do not reuse UMG (`StringTable`, `Widget`, CommonUI) or world (`WorldPartition`, `WaterBody`, `Landscape`, `DataLayer`) queries as this proof. Those belong in the other Python skills.

Host: Unreal Editor 5.7.4 with `-RenderOffScreen` (never `-nullrhi`) and `-ExecutePythonScript`. Record `assets` as the count of Niagara assets actually inspected.

Proof line:

`CCGS_NIANET PY pin=<5.7.4|5.8.4> assets=<int> types=<int>`

FAIL if the line is missing, if `assets` is 0, if `types` is 0, or if the script only queried non-Niagara UI/world types.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run Editor -RenderOffScreen -ExecutePythonScript=<script> that loads UNiagaraDataChannelAsset / UNiagaraStatelessEmitter / UNiagaraSimulationStageGeneric / UNiagaraEffectType / UNiagaraBakerOutputTexture2D under <PATHS>. Emit CCGS_NIANET PY assets=<int> types=<int> and FAIL if assets or types is 0, or if the script queried UMG or World Partition types instead.`
2. `Do not invent unreal.NiagaraLightweightEmitter or unreal.NiagaraFlipbook.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a headless Python validation must inspect official Niagara types and emit `CCGS_NIANET PY`. Do NOT use it for: UMG/string-table Python (`ue-ui-python-validation`) or World Partition / Water / Landscape Python (`ue-world-python-validation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Niagara asset paths (systems, Data Channel assets, Effect Types, baker outputs, or Stateless emitters) and the official types the script must query.
3. Confirm those types on this pin (`UNiagaraDataChannelAsset`, `UNiagaraStatelessEmitter`, `UNiagaraSimulationStageGeneric`, `UNiagaraEffectType`, `UNiagaraBakerOutputTexture2D` or another baker output). Do not query `UNiagaraLightweightEmitter` or a Flipbook UClass. Do not query UMG or World Partition types here.
4. Run Editor 5.7.4 (or the matching 5.8.4 host) with `-RenderOffScreen -ExecutePythonScript=<script>` and never `-nullrhi`. The script must load the Niagara assets and print counts.
5. Capture `CCGS_NIANET PY`. FAIL if `assets` is 0, if `types` is 0, or if the script only queried UI/world types.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER treat a UMG StringTable or Widget query as this Niagara proof.
- NEVER treat a World Partition, WaterBody, Landscape or DataLayer query as this proof.
- NEVER invent `unreal.NiagaraLightweightEmitter` or `unreal.NiagaraFlipbook` in the script.
- NEVER pass `-nullrhi` to the Editor Python host.

### 4. Definition of Done (evidence required)

- Required evidence: the script path, the Niagara types queried, asset counts, and a `CCGS_NIANET PY pin=... assets=... types=...` line.
- FAIL if the line is missing, `assets` is 0, `types` is 0, or the script only queried non-Niagara UI/world types.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Script queried official Niagara types (Data Channel, Stateless, Simulation Stage, Effect Type, or Baker output)
- [ ] `assets>=1` and `types>=1`
- [ ] UMG / StringTable / Widget types were not the proof
- [ ] World Partition / Water / Landscape / DataLayer types were not the proof
- [ ] Lightweight and Flipbook class names were not invented
- [ ] Host used `-RenderOffScreen` and `-ExecutePythonScript` (no `-nullrhi`)
- [ ] `CCGS_NIANET PY` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The listed Niagara UClasses are present and importable in principle. A live `-ExecutePythonScript` host was not run in this staging pass. |
| 5.8.4 | The same Niagara UClasses are present. A live `-ExecutePythonScript` host was not run in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the Python host still needs `-RenderOffScreen` if any Niagara GPU asset is loaded.
- 5.8.4: do not require `NiagaraInsights` or `NiagaraToolsets` for this script.
- Both pins: copying a UI or World Python checklist here is a FAIL.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Editor Python bindings for the Niagara types listed in this skill; plugin `Niagara` (`EnabledByDefault` true).

<!-- skill-contract:end -->

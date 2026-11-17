---
name: ue-nianet-niagara-data-channels
description: "MUST use when Niagara Data Channels are authored or read/written from gameplay and a CCGS_NIANET DATACHANNEL proof is required. Complements ue-niagara-vfx; do not use it for general system spawn/pool audits."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / gameplay (official Niagara Data Channel assets and library). Complements `ue-niagara-vfx` (system spawn, user parameters, budget audit).

# Niagara Data Channels

`ue-niagara-vfx` covers systems, emitters, User parameters and pooling. This skill is the Data Channel pass.

Official types on both pins (plugin `Niagara`, `EnabledByDefault` true):

- `UNiagaraDataChannel`, `UNiagaraDataChannelAsset`, `UNiagaraDataChannelHandler`
- Library `UNiagaraDataChannelLibrary` (`NiagaraDataChannelFunctionLibrary.h`): `WriteToNiagaraDataChannel`, `ReadFromNiagaraDataChannel`, `WriteToNiagaraDataChannelSingle`, `ReadFromNiagaraDataChannelSingle`, and the context variants `WriteToNiagaraDataChannel_WithContext` / `ReadFromNiagaraDataChannel_WithContext`
- Helpers: `UNiagaraDataChannelWriter`, `UNiagaraDataChannelReader`, `FNiagaraDataChannelSearchParameters`, `FNDCAccessContextInst`

Several library entries are labelled Legacy in their `DisplayName`. Prefer the `_WithContext` batch functions when they exist on this pin; Legacy functions remain official and may be used if the context API does not apply. Do not invent a `UNiagaraDataChannelWriter` factory name that is not in this header.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi` (GPU-visible writes need a real RHI).

Proof line:

`CCGS_NIANET DATACHANNEL pin=<5.7.4|5.8.4> channels=<int> writes=<int> reads=<int>`

FAIL if the line is missing, if `channels` is 0, or if `writes + reads` is 0.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, write <N> elements to UNiagaraDataChannelAsset <CHANNEL> via UNiagaraDataChannelLibrary (prefer WriteToNiagaraDataChannel_WithContext) and read them back. Emit CCGS_NIANET DATACHANNEL channels=<int> writes=<int> reads=<int> and FAIL if channels is 0 or writes+reads is 0.`
2. `List Data Channel assets used by system <NS_ASSET>. Do not count User parameters as channels.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Niagara Data Channels are authored or read/written from gameplay and must emit `CCGS_NIANET DATACHANNEL`. Do NOT use it for: general Niagara spawn/pool/User-parameter work (`ue-niagara-vfx`), custom modules (`ue-niagara-custom-modules`), or sim-cache baking (`ue-nianet-niagara-baker`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UNiagaraDataChannelAsset` paths, the Niagara systems that subscribe, and whether writes come from gameplay or from Niagara.
3. Confirm `UNiagaraDataChannelLibrary` and `UNiagaraDataChannelAsset` on this pin. Choose `WriteToNiagaraDataChannel_WithContext` / `ReadFromNiagaraDataChannel_WithContext` when applicable; Legacy `WriteToNiagaraDataChannel` / `ReadFromNiagaraDataChannel` remain official.
4. After a lock and "May I write this to [paths]?", perform at least one write and/or read. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET DATACHANNEL`. FAIL if `channels` is 0 or if `writes + reads` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent Data Channel function names that are not in `NiagaraDataChannelFunctionLibrary.h`.
- NEVER treat a User parameter set as a Data Channel proof.
- NEVER pass `-nullrhi` when a write is visible to Niagara GPU.

### 4. Definition of Done (evidence required)

- Required evidence: the channel asset paths, the library functions used, write/read counts, and a `CCGS_NIANET DATACHANNEL pin=... channels=... writes=... reads=...` line.
- FAIL if the line is missing, `channels` is 0, or `writes + reads` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Assets are `UNiagaraDataChannelAsset`
- [ ] Reads/writes used `UNiagaraDataChannelLibrary` functions sourced above
- [ ] `channels>=1` and `writes+reads>=1`
- [ ] User parameters were not counted as channels
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET DATACHANNEL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Niagara` is default-on. Data Channel asset, handler, library and writer/reader types were found. A live channel write/read was not executed in this staging pass. |
| 5.8.4 | The same Data Channel types and library functions are present. A live channel write/read was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a GPU-visible write under `-nullrhi` is not an honest readback.
- 5.8.4: still use the official library names; do not invent a 5.8-only channel type.
- Both pins: `ue-niagara-vfx` User-parameter wiring is not this proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/FX/Niagara/Source/Niagara/Public/NiagaraDataChannelFunctionLibrary.h`, `NiagaraDataChannelAsset.cpp`.

<!-- skill-contract:end -->

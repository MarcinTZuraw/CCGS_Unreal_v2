---
name: ue-nianet-niagara-baker
description: "MUST use when a Niagara Baker output (Texture2D atlas/frames, SimCache, volume, sparse volume, static mesh) needs a CCGS_NIANET BAKER proof. Flipbook = Texture2D output; UNiagaraFlipbook does not exist."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official baker outputs). Complements `ue-niagara-vfx` (live systems) and Movie Render Queue Niagara notes in cinematic skills.

# Niagara Baker / flipbook atlas

Live Niagara playback stays in `ue-niagara-vfx`. This skill is the baker output proof.

Official UCLASS outputs on both pins (`NiagaraBakerSettings.h` / baker output headers):

- `UNiagaraBakerOutput` (base)
- `UNiagaraBakerOutputTexture2D` — the official path for a flipbook-style atlas or frame sequence
- `UNiagaraBakerOutputSimCache`
- `UNiagaraBakerOutputSparseVolumeTexture`
- `UNiagaraBakerOutputStaticMesh`
- `UNiagaraBakerOutputVolumeTexture`
- Settings object: `UNiagaraBakerSettings`

The names `FNiagaraBakerOutputFlipbook`, `UNiagaraFlipbook` and `UMoviePipelineNiagaraSimCache` were not found. Do not invent them. A flipbook request maps to `UNiagaraBakerOutputTexture2D` (atlas or frames). Plugin `NiagaraSimCaching` is default-on on both pins and may accompany a SimCache output; it is not a substitute for a baker output class.

On 5.7.4, baking needs a real RHI: `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_NIANET BAKER pin=<5.7.4|5.8.4> outputs=<int> frames=<int>`

FAIL if the line is missing, if `outputs` is 0, or if an unsourced Flipbook UClass was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Bake system <NS_ASSET> to UNiagaraBakerOutputTexture2D (atlas or frames) on pin <5.7.4|5.8.4>. Emit CCGS_NIANET BAKER outputs=<int> frames=<int> and FAIL if outputs is 0. Do not invent UNiagaraFlipbook.`
2. `If a SimCache is required, use UNiagaraBakerOutputSimCache (plugin NiagaraSimCaching is default-on). Do not invent UMoviePipelineNiagaraSimCache.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Niagara Baker output is produced and must emit `CCGS_NIANET BAKER`. Do NOT use it for: live Niagara playback (`ue-niagara-vfx`) or inventing `UNiagaraFlipbook` / `FNiagaraBakerOutputFlipbook`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Niagara system, the official baker output class, the expected frame or atlas count, and the output path.
3. Confirm the output is a `UNiagaraBakerOutput` subclass sourced above. Map flipbook requests to `UNiagaraBakerOutputTexture2D`. Treat `UNiagaraFlipbook`, `FNiagaraBakerOutputFlipbook` and `UMoviePipelineNiagaraSimCache` as absent.
4. After a lock and "May I write this to [paths]?", run the baker. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET BAKER`. FAIL if `outputs` is 0 or an unsourced Flipbook class was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UNiagaraFlipbook`, `FNiagaraBakerOutputFlipbook` or `UMoviePipelineNiagaraSimCache`.
- NEVER treat a live Niagara preview as a baker output.
- NEVER pass `-nullrhi` when baking GPU-visible frames.

### 4. Definition of Done (evidence required)

- Required evidence: the system path, the official `UNiagaraBakerOutput` subclass, frame/atlas counts, written paths, and a `CCGS_NIANET BAKER pin=... outputs=... frames=...` line.
- FAIL if the line is missing, `outputs` is 0, or an unsourced Flipbook UClass was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Output is a sourced `UNiagaraBakerOutput` subclass
- [ ] Flipbook work used `UNiagaraBakerOutputTexture2D` (atlas/frames)
- [ ] `outputs>=1`
- [ ] Invented Flipbook classes were not used
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET BAKER` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Baker output UClasses and `UNiagaraBakerSettings` were found. Flipbook-named UClasses are absent. Plugin `NiagaraSimCaching` is default-on. A live bake was not executed in this staging pass. |
| 5.8.4 | The same baker output UClasses are present. Flipbook-named UClasses are still absent. A live bake was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: baking under `-nullrhi` is not an honest Texture2D atlas.
- 5.8.4: still map flipbook to `UNiagaraBakerOutputTexture2D`.
- Both pins: a Movie Render Queue shot is not this baker proof unless it actually wrote one of the official baker outputs.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/FX/Niagara` baker headers (`UNiagaraBakerOutputTexture2D`, `UNiagaraBakerSettings`).

<!-- skill-contract:end -->

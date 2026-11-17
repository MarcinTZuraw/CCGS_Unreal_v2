---
name: ue-render-substrate-proof
description: "MUST use when Substrate must be proven enabled with a CCGS_RENDER SUBSTRATE line (r.Substrate plus official quality/view CVars). Complements ue-substrate; do not redo Adaptive vs Blendable opt-in or 5.8 AxF/Toon as the main proof."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, engine-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Art / rendering (official r.Substrate enable and quality CVars). Complements `ue-substrate` (Adaptive vs Blendable GBuffer, project opt-in, AxF) and `ue-master-material-authoring`.

# Substrate materials enablement proof

`ue-substrate` already covers Adaptive vs Blendable GBuffer, project opt-in, `r.Substrate.BytesPerPixel` / `DBufferPass` / `MaxClosureCount`, and 5.8 X-Rite AxF. This skill is a hard enablement proof on official CVars not used as that skill's primary checklist.

Official CVars on both pins (exact registered names):

- Enable: `r.Substrate` (renderer setting `bEnableSubstrate`)
- Quality / view (this proof): `r.Substrate.ShadingQuality`, `r.Substrate.ViewMode`, `r.Substrate.ClosuresPerPixel`
- Related project settings exist (`r.Substrate.ProjectGBufferFormat`, `r.Substrate.ProjectClosuresPerPixel`) — do not redo the Adaptive vs Blendable decision here

`ESubstrateStorageFormat` (Blendable vs Adaptive) is present on both pins. Adaptive GBuffer is **supported on certain platforms**; unsupported platforms fall back to Blendable GBuffer. That is a platform support limit, not an absent enum.

Do not require 5.8-only experimental Toon CVars (`r.Substrate.Experimental.ToonReflectionQuantizationEnabled`, `r.Substrate.Experimental.ToonUnifiedDiffuse`, `r.Substrate.ToonProfile.*`) on 5.7.4. Do not require 5.7-only `r.Substrate.SheenQuality` on 5.8.4. Experimental settings such as `r.Substrate.OpaqueMaterialRoughRefraction` and `r.Substrate.EnableLayerSupport` must be labelled experimental and must not be required as this proof.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER SUBSTRATE pin=<5.7.4|5.8.4> enabled=<0|1> quality=<int> viewmode=<int>`

FAIL if the line is missing, if `enabled` is 0, or if 5.8-only Toon/AxF was required on 5.7.4.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.Substrate=1 and read back r.Substrate.ShadingQuality, r.Substrate.ViewMode and r.Substrate.ClosuresPerPixel. Launch with -RenderOffScreen. Emit CCGS_RENDER SUBSTRATE enabled=1 quality=<int> viewmode=<int> and FAIL if enabled is 0. Do not require 5.8 Toon/AxF on 5.7.4 or r.Substrate.SheenQuality on 5.8.4. Do not describe Adaptive GBuffer as absent (unsupported platforms fall back to Blendable).`
2. `Leave Adaptive vs Blendable opt-in to ue-substrate.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Substrate must be proven enabled with `CCGS_RENDER SUBSTRATE`. Do NOT use it for: Adaptive vs Blendable opt-in or 5.8 AxF (`ue-substrate`), or requiring experimental Toon/layer/rough-refraction CVars as this proof.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `r.Substrate` enable state, and the planned `r.Substrate.ShadingQuality` / `r.Substrate.ViewMode` / `r.Substrate.ClosuresPerPixel` values.
3. Confirm those CVars on this pin. Treat Adaptive GBuffer as present but platform-limited (unsupported platforms fall back to Blendable), not as an absent format. Do not require 5.8-only Toon CVars on 5.7.4 or 5.7-only `r.Substrate.SheenQuality` on 5.8.4.
4. After a lock and "May I write this to [paths]?", enable Substrate and read the CVars back. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER SUBSTRATE`. FAIL if `enabled` is 0 or a pin-only Toon/Sheen/AxF requirement was applied to the wrong pin.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER treat Adaptive GBuffer as an absent enum; it is not supported on all platforms and falls back to Blendable.
- NEVER require 5.8-only Toon or AxF CVars on 5.7.4, or 5.7-only `r.Substrate.SheenQuality` on 5.8.4.
- NEVER require experimental layer/rough-refraction CVars as this enablement proof.
- NEVER pass `-nullrhi` when proving Substrate.

### 4. Definition of Done (evidence required)

- Required evidence: the `r.Substrate` enable state, quality/view/closures read-back, and a `CCGS_RENDER SUBSTRATE pin=... enabled=<0|1> quality=... viewmode=...` line.
- FAIL if the line is missing, `enabled` is 0, or a 5.8-only Toon/AxF requirement was applied on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `r.Substrate` is on (`enabled=1`)
- [ ] `r.Substrate.ShadingQuality` / `ViewMode` / `ClosuresPerPixel` were read back when planned
- [ ] Adaptive GBuffer was not called absent
- [ ] Pin-only Toon/Sheen/AxF CVars were not required on the wrong pin
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER SUBSTRATE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.Substrate`, `r.Substrate.ShadingQuality`, `r.Substrate.ViewMode` and `r.Substrate.ClosuresPerPixel` are present. `r.Substrate.SheenQuality` exists on this pin (5.7-only) and must not be required on 5.8.4. A live Substrate enablement was not executed in this staging pass. |
| 5.8.4 | The same enable and quality CVars are present. 5.8-only experimental Toon CVars exist and must not be required on 5.7.4. `r.Substrate.SheenQuality` is not a 5.8 requirement. A live Substrate enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not require Toon/AxF CVars. `r.Substrate.SheenQuality` may exist but is not this proof.
- 5.8.4: do not require `r.Substrate.SheenQuality`. Toon CVars are experimental and optional.
- Both pins: Adaptive GBuffer fallback is documented in `ue-substrate`; this line is enablement.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `RendererSettings.h` (`ConsoleVariable="r.Substrate"`); `r.Substrate.ShadingQuality` / `ViewMode` / `ClosuresPerPixel` in RenderCore/Engine.

<!-- skill-contract:end -->

---
name: ue-render-python-cvar
description: "MUST use when official render CVars from this batch must be read back from a headless Editor host and a CCGS_RENDER PYCVAR line is required. Do not use it for UMG, World Partition, Niagara, or Geometry Script Python queries."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (Editor Python or -ExecCmds CVar read-back). Complements `ue-ui-python-validation`, `ue-world-python-validation`, `ue-nianet-niagara-python`, and `ue-onlgeo-dynamic-mesh-bp-python`.

# Python / console validation of official render CVars

UI, World, Niagara and Geometry Script Python hosts already exist. This skill only reads official **render** CVars listed in this batch, for example:

- `r.DynamicGlobalIlluminationMethod`, `r.Lumen.HardwareRayTracing`, `r.ReflectionMethod`, `r.Lumen.Reflections.Allow`
- `r.Shadow.Virtual.Enable`, `r.Nanite.ShowStats`, `r.Substrate`, `r.PathTracing`, `r.AntiAliasingMethod`, `r.VirtualTextures`, `r.DefaultFeature.AutoExposure`

Use exact registered CVar spelling (the `TEXT("...")` / `ConsoleVariable` name). Host: Editor 5.7.4 with `-RenderOffScreen` (never `-nullrhi`) and either `-ExecutePythonScript` or `-ExecCmds` that prints the values into the log.

Do not invent a Python getter or set it on the wrong class. If a Python binding is used, it must be a type actually present on this pin (name the owning class). If the owner cannot be sourced, use console read-back (`-ExecCmds`) and report NOT SOURCEABLE for the binding. Do not query UMG, World Partition, Niagara or Geometry Script types as this proof. Do not require `r.Lumen.FinalGatherMethod` on 5.7.4 (5.8-only).

Proof line:

`CCGS_RENDER PYCVAR pin=<5.7.4|5.8.4> cvars=<int> mismatches=<int>`

FAIL if the line is missing, if `cvars` is 0, if `mismatches` is not 0, if the script only queried non-render UI/world/Niagara/geometry types, or if an unsourced Python API was treated as the read-back.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run Editor -RenderOffScreen with -ExecCmds or -ExecutePythonScript that reads back official render CVars (for example r.DynamicGlobalIlluminationMethod, r.Lumen.HardwareRayTracing, r.Shadow.Virtual.Enable, r.AntiAliasingMethod, r.VirtualTextures, r.Substrate, r.PathTracing, r.DefaultFeature.AutoExposure) using exact registered spelling. Emit CCGS_RENDER PYCVAR cvars=<int> mismatches=<int> and FAIL if cvars is 0, mismatches is not 0, or an unsourced Python getter was used. Do not query UMG, World Partition, Niagara or Geometry Script types. Do not require r.Lumen.FinalGatherMethod on 5.7.4.`
2. `If a Python binding is used, name its owning class as sourced on this pin; otherwise use -ExecCmds.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official render CVars from this batch must be read back from a headless Editor host and emit `CCGS_RENDER PYCVAR`. Do NOT use it for: UMG/string-table Python, World Partition Python, Niagara Python, or Geometry Script Python hosts.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the official render CVar list and expected values (exact registered spelling), and whether the host is `-ExecutePythonScript` or `-ExecCmds`.
3. Confirm each CVar on this pin. Do not require `r.Lumen.FinalGatherMethod` on 5.7.4. Do not invent a Python getter or attach it to the wrong class; if the owner is not sourceable, use console read-back.
4. Run Editor with `-RenderOffScreen` (never `-nullrhi`) and capture the printed values. Count matches against the plan.
5. Capture `CCGS_RENDER PYCVAR`. FAIL if `cvars` is 0, if `mismatches` is not 0, if only UI/world/Niagara/geometry types were queried, or if an unsourced Python API was the read-back.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a Python CVar getter or put it on an unsourced class.
- NEVER treat a UMG, World Partition, Niagara or Geometry Script query as this proof.
- NEVER require 5.8-only `r.Lumen.FinalGatherMethod` on 5.7.4.
- NEVER pass `-nullrhi` to the Editor host.

### 4. Definition of Done (evidence required)

- Required evidence: the host command, the official CVars and values read back, mismatch count, and a `CCGS_RENDER PYCVAR pin=... cvars=... mismatches=...` line.
- FAIL if the line is missing, `cvars` is 0, `mismatches` is not 0, the script only queried non-render UI/world/Niagara/geometry types, or an unsourced Python API was treated as the read-back.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] CVars were official render names from this batch, spelled as registered
- [ ] `cvars>=1` and `mismatches=0`
- [ ] UMG / World Partition / Niagara / Geometry Script queries were not the proof
- [ ] Any Python API used a sourced owning class, or console `-ExecCmds` was used instead
- [ ] 5.7.4 used `-RenderOffScreen` and no `-nullrhi`
- [ ] `CCGS_RENDER PYCVAR` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The listed render CVars are present and can be read from the editor console. A live `-ExecutePythonScript` / `-ExecCmds` host was not run in this staging pass. |
| 5.8.4 | The same CVars are present. Do not require 5.8-only `r.Lumen.FinalGatherMethod` on 5.7.4. A live host was not run in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `r.Lumen.FinalGatherMethod` is not a 5.7 requirement.
- 5.8.4: that CVar exists and may be read, but this skill is not the Lumen Lite proof (`ue-lumen-gi`).
- Both pins: copying a UI/World/Niagara/Geometry Python checklist here is a FAIL.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Official `TEXT("r.*")` registrations cited in this batch; Editor `-ExecCmds` or sourced Python on this pin.

<!-- skill-contract:end -->

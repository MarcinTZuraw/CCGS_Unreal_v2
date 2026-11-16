---
name: ue-lumen-gi
description: "Lumen global illumination scalability: High (60fps PS5) vs Medium/Lumen Lite Irradiance Field Gather (5.8 Beta, r.Lumen.FinalGatherMethod 0). MUST use when global illumination or reflections use Lumen."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Lumen GI scalability and Lumen Lite

Lumen quality is driven by scalability groups. In 5.8 the Medium GI quality uses a dedicated final gather (Irradiance Field Gather) branded Lumen Lite in the release notes; it places World Space Radiance Cache probes, pre-computes irradiance and interpolates with probe occlusion, targeting low-end PC and Switch 2 at 60 fps.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Lumen production; no Lumen Lite in 5.7 release notes. |
| UE 5.8.4 | Lumen Lite (Beta): medium-quality GI via Irradiance Fields with probe occlusion, ~2x faster than High; default for current-gen handheld consoles; also on PC. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| (engine renderer feature - no plugin) | - | 5.7.4 and 5.8.4 | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Choosing per-platform GI quality and budgets.
- Planning handheld/low-end targets.

## When not to use

Direct lighting cost -> `ue-megalights`.

## Workflow

1. Define per-platform targets in device profiles, e.g. `+CVars=sg.GlobalIlluminationQuality=2` and `+CVars=sg.ReflectionQuality=2` for 60 fps High on PS5 (Epic example).
2. 5.8 Medium (`sg.GlobalIlluminationQuality 1`) uses Irradiance Field Gather (`r.Lumen.FinalGatherMethod 0`); Medium reflections (`sg.ReflectionQuality 1`) disable Lumen Reflections and use SSR plus rough specular from Lumen GI.
3. Where Irradiance Fields are unsupported, Medium falls back to SSAO + Distance Field AO; Low uses only unshadowed skylight (defaults in Engine/Config/BaseScalability.ini).
4. Use the irradiance-probe debug view: green = moved out of geometry, red = stuck and unused - fix geometry/placement for red probes.
5. Config edits (`DefaultScalability.ini`, device profiles) need lock + "May I write".

## Verify

- Compare High vs Medium captures of the same view; profile each target with `/ue-insights-profile`.

## Gotchas

- Lumen Lite is Beta on 5.8 and absent on 5.7.4 - on a 5.7 pin report it `NOT ASSESSED`.
- Keep art direction consistent across levels; Epic's scalability defaults aim to keep indirect lighting similar.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Lumen Performance Guide (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine?application_version=5.8)
- [Lumen Technical Details (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine?application_version=5.8)
- [UE 5.8 release notes - Lumen Lite (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#lumenlite(beta))

## Related skills

- `ue-megalights`
- `ue-insights-profile`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when global illumination or reflections use Lumen. Do NOT use it for: Direct lighting cost -> `ue-megalights`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define per-platform targets in device profiles, e.g. `+CVars=sg.GlobalIlluminationQuality=2` and `+CVars=sg.ReflectionQuality=2` for 60 fps High on ...
3. 5.8 Medium (`sg.GlobalIlluminationQuality 1`) uses Irradiance Field Gather (`r.Lumen.FinalGatherMethod 0`); Medium reflections (`sg.ReflectionQuality ...
4. Where Irradiance Fields are unsupported, Medium falls back to SSAO + Distance Field AO; Low uses only unshadowed skylight (defaults in ...
5. Use the irradiance-probe debug view: green = moved out of geometry, red = stuck and unused - fix geometry/placement for red probes.
6. Config edits (`DefaultScalability.ini`, device profiles) need lock + "May I write".
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER set scalability CVars that the skill's sources do not document.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a `stat startfile`/`stat stopfile` capture (Saved/Profiling) plus `stat unit` and `stat gpu` numbers from a Standalone or packaged build, the Lumen CVars named in this skill read back in the console, and Lumen visualisation-mode screenshots.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] GI and reflection cost is measured per quality level
- [ ] Per-platform targets are set in device profiles
- [ ] Content follows the Lumen content guidance on the cited Epic pages
- [ ] Compare High vs Medium captures of the same view; profile each target with `/ue-insights-profile`.
- [ ] Lumen Lite is Beta on 5.8 and absent on 5.7.4 - on a 5.7 pin report it `NOT ASSESSED`.
- [ ] Keep art direction consistent across levels; Epic's scalability defaults aim to keep indirect lighting similar.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Lumen production; no Lumen Lite in 5.7 release notes. |
| 5.8.4 | Lumen Lite (Beta): medium-quality GI via Irradiance Fields with probe occlusion, ~2x faster than High; default for current-gen handheld consoles; also on PC. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#lumenlite(beta)
<!-- skill-contract:end -->

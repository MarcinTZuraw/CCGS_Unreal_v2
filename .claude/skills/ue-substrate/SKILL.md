---
name: ue-substrate
description: "Substrate (production-ready, default for new projects from 5.7): Adaptive vs Blendable GBuffer, opting in existing projects, r.Substrate.* settings; 5.8 X-Rite AxF import and experimental Toon/NPR shading. MUST use when materials use Substrate."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, art-director
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Substrate materials

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Substrate is a modular, physically grounded material framework replacing fixed shading models. Two rendering paths: Adaptive GBuffer (per-pixel topology, layered closures on modern hardware) and Blendable GBuffer (simplified fallback for broad platform support).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Production-ready, enabled by default for new projects; upgraded projects stay non-Substrate until opted in. |
| UE 5.8.4 | Production-ready; adds AxF measured-material import and Substrate Toon/NPR shading (Experimental, Blendable GBuffer only). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| (engine material system - no plugin) | - | 5.7.4 and 5.8.4 | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Starting a project's material library or deciding whether to opt an upgraded project in.
- Stylized/toon looks on 5.8.

## When not to use

Shader compile/packaging issues -> `/ue-build-package`.

## Workflow

1. Check the project: new 5.7+ projects have Substrate on; existing projects opt in via Project Settings > Rendering (Substrate materials) and restart. Decide via `/architecture-decision` - it changes every material.
2. Pick the GBuffer format per platform (Adaptive vs Blendable).
3. Budget with Project Settings / cvars `r.Substrate.BytesPerPixel` and `r.Substrate.MaxClosureCount`.
4. Decals: Blendable GBuffer supports blendable and DBuffer decals (DBuffer default on); normal read in DBuffer is experimental via `r.Substrate.DBufferPass`.
5. 5.8 NPR: Substrate Toon BSDF + Toon Profile asset (Experimental, built on Blendable GBuffer). 5.8 AxF: import X-Rite AxF (from Pantora) as Substrate.

## Verify

- Review materials on the lowest target platform; shader complexity view; unmeasured = `NOT ASSESSED`.

## Gotchas

- Opting in an old project is a project-wide visual change - snapshot reference shots first.
- Toon shading is Experimental and Blendable-only.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Overview of Substrate Materials (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.8)
- [Overview of Substrate Materials (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - Substrate](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#substrate)
- [UE 5.8 release notes - Substrate NPR](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#substratenprshading(experimental))

## Related skills

- `ue-asset-pipeline`
- `ue-import-interchange`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when materials use Substrate. Do NOT use it for: Shader compile/packaging issues -> `/ue-build-package`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Check the project: new 5.7+ projects have Substrate on; existing projects opt in via Project Settings > Rendering (Substrate materials) and restart. ...
3. Pick the GBuffer format per platform (Adaptive vs Blendable).
4. Budget with Project Settings / cvars `r.Substrate.BytesPerPixel` and `r.Substrate.MaxClosureCount`.
5. Decals: Blendable GBuffer supports blendable and DBuffer decals (DBuffer default on); normal read in DBuffer is experimental via ...
6. 5.8 NPR: Substrate Toon BSDF + Toon Profile asset (Experimental, built on Blendable GBuffer). 5.8 AxF: import X-Rite AxF (from Pantora) as Substrate.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mix Substrate and legacy material assumptions without recording the pin status.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: Material Editor Stats with Substrate on, a `stat gpu` capture and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Feature status per pin is recorded
- [ ] Material cost is measured
- [ ] Legacy conversion is reviewed
- [ ] Review materials on the lowest target platform; shader complexity view; unmeasured = `NOT ASSESSED`.
- [ ] Opting in an old project is a project-wide visual change - snapshot reference shots first.
- [ ] Toon shading is Experimental and Blendable-only.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Production-ready, enabled by default for new projects; upgraded projects stay non-Substrate until opted in. |
| 5.8.4 | Production-ready; adds AxF measured-material import and Substrate Toon/NPR shading (Experimental, Blendable GBuffer only). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#substrate
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#substratenprshading(experimental)
<!-- skill-contract:end -->

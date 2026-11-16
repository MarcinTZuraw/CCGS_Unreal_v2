---
name: ue-volumetrics
description: "Niagara Heterogeneous Volumes (Beta 5.7: cascaded directional shadows, Beer Shadow Maps) and 5.8 Fog Screen Space Scattering on Exponential Height Fog (Experimental). MUST use when volumetric clouds, fog or heterogeneous volumes are used."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Heterogeneous Volumes and Fog Screen Space Scattering

Heterogeneous Volumes render Niagara-driven volumetric media (smoke, fire). Fog Screen Space Scattering (5.8) approximates multiple scattering so dense fog, smoke and dust look blurrier and integrated with the scene.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Heterogeneous Volumes Beta (shadow casting improvements; enabling shadows no longer needs restart/shader compile). |
| UE 5.8.4 | FSSS Experimental on Exponential Height Fog (Volumetric Fog and Local Fog Volumes; not Volumetric Clouds or Heterogeneous Volumes). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| (engine renderer + Niagara - no extra plugin) | - | 5.7.4 and 5.8.4 | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Hero smoke/fire volumes; dense atmospheric fog shots.

## When not to use

Sprite-based VFX -> `ue-niagara-vfx`.

## Workflow

1. Heterogeneous Volumes (5.7 Beta): use cascaded shadows for the directional light and Beer Shadow Maps for Epic scalability (faster creation, constant-time query); a Shadow Mask pre-pass reduces deferred-lighting VGPR pressure.
2. FSSS (5.8): enable on the Exponential Height Fog component; tune scene-color integration and scattering spread.
3. Gate both behind a scalability level and the `technical-director` sign-off (Beta/Experimental).

## Verify

- GPU timing per volume at target resolution; visual check for FSSS artifacts (single blur quality only).

## Gotchas

- FSSS may show visual artifacts and has one quality level.
- No FSSS on the 5.7.4 pin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Heterogeneous Volumes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#niagaraheterogeneousvolumes)
- [UE 5.8 release notes - FSSS](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#fsss-fogscreenspacescattering(experimental))

## Related skills

- `ue-niagara-vfx`
- `ue-megalights`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when volumetric clouds, fog or heterogeneous volumes are used. Do NOT use it for: Sprite-based VFX -> `ue-niagara-vfx`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Heterogeneous Volumes (5.7 Beta): use cascaded shadows for the directional light and Beer Shadow Maps for Epic scalability (faster creation, ...
3. FSSS (5.8): enable on the Exponential Height Fog component; tune scene-color integration and scattering spread.
4. Gate both behind a scalability level and the `technical-director` sign-off (Beta/Experimental).
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable volumetrics without measuring their GPU cost.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a `stat startfile`/`stat stopfile` capture (Saved/Profiling) plus `stat unit` and `stat gpu` numbers from a Standalone or packaged build with the volumes on and off.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Cost per quality level is measured
- [ ] Scalability is configured
- [ ] Feature status per pin is recorded
- [ ] GPU timing per volume at target resolution; visual check for FSSS artifacts (single blur quality only).
- [ ] FSSS may show visual artifacts and has one quality level.
- [ ] No FSSS on the 5.7.4 pin.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Heterogeneous Volumes Beta (shadow casting improvements; enabling shadows no longer needs restart/shader compile). |
| 5.8.4 | FSSS Experimental on Exponential Height Fog (Volumetric Fog and Local Fog Volumes; not Volumetric Clouds or Heterogeneous Volumes). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Heterogeneous Volumes Beta (shadow casting improvements; enabling shadows no longer needs restart/shader compile).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-volumetrics` before relying on them.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#niagaraheterogeneousvolumes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#fsss-fogscreenspacescattering(experimental)
<!-- skill-contract:end -->

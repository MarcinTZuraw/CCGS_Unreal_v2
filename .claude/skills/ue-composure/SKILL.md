---
name: ue-composure
description: "New Composure (plugin Composite; Experimental 5.7, Beta 5.8) vs Legacy Composure: Composite Actor, layers and passes, keyer, shadow/reflection catchers, Sequencer support. MUST use when real-time compositing with Composure is set up."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, art-director
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Composure (real-time compositing)

The new Composure is a layer-based real-time compositing system for live video or media plates: a **Composite Actor** orchestrates layers (Main Render, Plate, Scene Capture, Shadow Reflection Catcher, Single Light Shadow, Processing) and passes (e.g. Color Keyer, Color Grade, Distortion, FXAA, SMAA, OpenColorIO, Post-Process Material). Epic targets greenscreen-over-CG and CG-over-plate shots, on-set Simulcam preview, post-vis and broadcast; final CG compositing remains best in offline tools.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (new layer-based Composure reintroduced; Legacy Composure still available, unmaintained). |
| UE 5.8.4 | Beta (Sequencer support, more passes, Luma keyer, Ultimatte pass, clean plate capture). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Composite` | Composure | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `Composure` | Legacy Composure | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ComposureShared` | Composure Shared | 5.8.4 | 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Trailers or in-engine cinematics mixing live-action footage.
- Virtual-production style previews.

## When not to use

Pure game rendering - not needed. Offline final comp - Nuke/After Effects per Epic.

## Workflow

1. Enable **Composure** (plugin `Composite`), not Legacy Composure, unless maintaining an old setup.
2. Add a Cine Camera Actor that mirrors the real camera (projection source).
3. Add a Composite Actor; configure layers and passes. Prefer the 3D workflow with composite meshes on the plate layer (holdouts + plate contributing to indirect light/reflections); 2D-only loses plausible indirect lighting.
4. 5.8: drive composite actors from Sequencer (spawnables supported); passes can be on any layer; keyer extras (clean plate from live feed, Luma keyer, Ultimatte pass, dilation).

## Verify

- Check the Alpha channel with the 5.8 viewport channel visualization.
- Render a test shot through Movie Render Graph (`ue-movie-render-graph`).

## Gotchas

- Experimental in 5.7, Beta in 5.8 - graph structure is fairly rigid in the initial release.
- Legacy Composure docs are no longer updated.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Composure (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/composure?application_version=5.8)
- [Composure (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/composure?application_version=5.7)
- [UE 5.7 release notes - Composure](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#composure)
- [UE 5.8 release notes - Composure (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#composure(beta))

## Related skills

- `ue-movie-render-graph`
- `ue-live-link-hub`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when real-time compositing with Composure is set up. Do NOT use it for: Pure game rendering - not needed. Offline final comp - Nuke/After Effects per Epic.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable Composure (plugin `Composite`), not Legacy Composure, unless maintaining an old setup.
3. Add a Cine Camera Actor that mirrors the real camera (projection source).
4. Add a Composite Actor; configure layers and passes. Prefer the 3D workflow with composite meshes on the plate layer (holdouts + plate contributing to ...
5. 5.8: drive composite actors from Sequencer (spawnables supported); passes can be on any layer; keyer extras (clean plate from live feed, Luma keyer, ...
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mix colour spaces without a defined pipeline.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a rendered composite frame from the Composure pipeline and the layer setup screenshot, labelled with pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Colour pipeline is defined
- [ ] Latency is measured
- [ ] Layers are documented
- [ ] Check the Alpha channel with the 5.8 viewport channel visualization.
- [ ] Render a test shot through Movie Render Graph (`ue-movie-render-graph`).
- [ ] Experimental in 5.7, Beta in 5.8 - graph structure is fairly rigid in the initial release.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental (new layer-based Composure reintroduced; Legacy Composure still available, unmaintained). |
| 5.8.4 | Beta (Sequencer support, more passes, Luma keyer, Ultimatte pass, clean plate capture). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Composite` (Composure): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `Composure` (Legacy Composure): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `ComposureShared` (Composure Shared): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/composure?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/composure?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#composure
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#composure(beta)
<!-- skill-contract:end -->

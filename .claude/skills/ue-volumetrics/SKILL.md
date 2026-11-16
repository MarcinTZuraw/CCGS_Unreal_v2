---
name: ue-volumetrics
description: "Niagara Heterogeneous Volumes (Beta 5.7: cascaded directional shadows, Beer Shadow Maps) and 5.8 Fog Screen Space Scattering on Exponential Height Fog (Experimental). Dense smoke/fog look and cost."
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

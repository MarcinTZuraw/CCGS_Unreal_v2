---
name: ue-fast-geometry-streaming
description: "Fast Geometry Streaming plugin (Experimental): World Partition runtime cell transformer turning static components into lightweight FastGeo primitives. MUST use when Fast Geometry Streaming is used for large static worlds."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** engine-programmer, world-builder, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Fast Geometry Streaming (FastGeo)

Fast Geometry Streaming transforms eligible components in World Partition cells into lightweight primitives during runtime cell transformation to cut streaming and game-thread cost; PCG GPU can spawn into it via PCG FastGeo Interop.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (plugin present in 5.7.4, initial release 5.6). |
| UE 5.8.4 | Experimental (decal/point/spot/rect light components, mesh paint textures, physics resolver functions, config renamed). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `FastGeoStreaming` | FastGeo Streaming | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `PCGFastGeoInterop` | Procedural Content Generation Framework (PCG) FastGeo Interop | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Open worlds with heavy static content streaming hitches.

## When not to use

Small or linear levels; Mesh Terrain specifics -> `ue-mesh-terrain`.

## Workflow

1. Get `technical-director` sign-off (Experimental).
2. Enable the plugin; in 5.8 the config file is `DefaultFastGeoStreaming.ini` (was `FastGeoStreaming.ini`).
3. Check which components are transformable; Blueprint actors that are not fully transformable were a source of duplicated ISM instances (fixed in 5.8).
4. Measure streaming before/after with `/ue-insights-profile` and `/ue-world-partition`.

## Verify

- PIE and packaged runs; check for primitives incorrectly visible after ejecting (fixed in 5.8).

## Gotchas

- Experimental API (`IPhysicsBodyInstanceOwnerResolver` gained functions in 5.8) - expect change.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.8 release notes - Fast Geometry Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#fastgeometrystreaming(experimental))
- [UE 5.7 release notes - PCG GPU Fast Geo Interop](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#gpufastgeointerop)

## Related skills

- `ue-world-partition`
- `ue-pcg-framework`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Fast Geometry Streaming is used for large static worlds. Do NOT use it for: Small or linear levels; Mesh Terrain specifics -> `ue-mesh-terrain`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Get `technical-director` sign-off (Experimental).
3. Enable the plugin; in 5.8 the config file is `DefaultFastGeoStreaming.ini` (was `FastGeoStreaming.ini`).
4. Check which components are transformable; Blueprint actors that are not fully transformable were a source of duplicated ISM instances (fixed in 5.8).
5. Measure streaming before/after with `/ue-insights-profile` and `/ue-world-partition`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable an Experimental streaming feature without TD sign-off.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: an Unreal Insights trace (`-trace=default,gpu`) from a Standalone or packaged build while streaming the test area.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Streaming hitches are measured
- [ ] Feature status per pin is recorded
- [ ] Fallback exists
- [ ] PIE and packaged runs; check for primitives incorrectly visible after ejecting (fixed in 5.8).
- [ ] Experimental API (`IPhysicsBodyInstanceOwnerResolver` gained functions in 5.8) - expect change.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental (plugin present in 5.7.4, initial release 5.6). |
| 5.8.4 | Experimental (decal/point/spot/rect light components, mesh paint textures, physics resolver functions, config renamed). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `FastGeoStreaming` (FastGeo Streaming): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `PCGFastGeoInterop` (Procedural Content Generation Framework (PCG) FastGeo Interop): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#fastgeometrystreaming(experimental)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#gpufastgeointerop
<!-- skill-contract:end -->

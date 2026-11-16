---
name: ue-chaos-hair
description: "Groom / Chaos Hair (plugin HairStrands): Dataflow groom setup, guide-spline simulation, kinematic/sim blending, painting; 5.8 Nanite-compatible rendering and simulation, card generation. MUST use when hair or grooms are simulated with Chaos."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Groom and Chaos Hair

The Hair and Groom initiative builds a hair simulation pipeline with Dataflow, skeletal meshes and guide splines: animation-driven simulation, blending kinematic and simulated strands, guide deformers and painting.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available; Dataflow-based groom nodes (selection-aware, cached), guide simulation, blending, painting/skin weights/guide swapping. |
| UE 5.8.4 | Adds Nanite-compatible rendering and simulation, card generation to skeletal mesh, groom cut/curl tools, prototype strand rendering. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `HairStrands` | Groom | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Hero character hair; deciding strands vs cards per platform.

## When not to use

Crowds - cards only, see `ue-metahuman-crowds`.

## Workflow

1. Enable Groom; build the groom Dataflow graph using selection-aware nodes.
2. Simulate guides; blend animated vs simulated states.
3. 5.8: generate cards to skeletal mesh for lower LODs/platforms; evaluate Nanite-compatible path ("prototype strand rendering" is not production).

## Verify

- GPU cost of strands at target resolution; LOD switch to cards.

## Gotchas

- Strand rendering is expensive; plan card fallback early.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoshair)
- [UE 5.8 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoshair)

## Related skills

- `ue-dataflow`
- `ue-metahuman-creator`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when hair or grooms are simulated with Chaos. Do NOT use it for: Crowds - cards only, see `ue-metahuman-crowds`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable Groom; build the groom Dataflow graph using selection-aware nodes.
3. Simulate guides; blend animated vs simulated states.
4. 5.8: generate cards to skeletal mesh for lower LODs/platforms; evaluate Nanite-compatible path ("prototype strand rendering" is not production).
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable hair simulation without a cost budget per character.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a Standalone capture of the groom at the target LOD with `stat gpu` numbers before and after.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Strand and card LODs exist
- [ ] Simulation cost per character is measured
- [ ] Collision is tested
- [ ] GPU cost of strands at target resolution; LOD switch to cards.
- [ ] Strand rendering is expensive; plan card fallback early.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Available; Dataflow-based groom nodes (selection-aware, cached), guide simulation, blending, painting/skin weights/guide swapping. |
| 5.8.4 | Adds Nanite-compatible rendering and simulation, card generation to skeletal mesh, groom cut/curl tools, prototype strand rendering. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `HairStrands` (Groom): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoshair
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoshair
<!-- skill-contract:end -->

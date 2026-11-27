---
name: ue-motion-matching
description: "Motion Matching via the Pose Search plugin: Pose Search Schema, Database, Motion Matching node, debugging. MUST use when character locomotion uses Motion Matching (Pose Search) and Choosers."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** gameplay-programmer, technical-artist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Motion Matching (Pose Search) and Chooser integration

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Motion Matching is a query-based pose selection system in the Pose Search plugin: the Motion Matching Anim Blueprint node queries channels defined by a schema (e.g. bone position and velocity) against animation stored in a Database asset; adding animation data increases fidelity without new state-machine logic.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Pose Search available; Motion Matching Chooser integration Experimental. |
| UE 5.8.4 | Available (doc page for 5.8; ChaosMover adds trajectory prediction for motion-matching workflows). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `PoseSearch` | Pose Search | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `Chooser` | Chooser | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Next-gen locomotion for player characters.
- Filtering motion-matching candidates by gameplay state (5.7 Chooser).

## When not to use

Simple NPCs where state machines suffice; retargeting -> `ue-ik-retargeting`.

## Workflow

1. Enable Pose Search (Edit > Plugins > Animation), restart.
2. Create a Pose Search Schema (Content Browser > Animation > Motion Matching > Pose Search Schema) for the skeleton; create a Database; add the Motion Matching node in the Anim Blueprint.
3. Use Epic's Game Animation Sample project for advanced setups (owner downloads Fab/samples).
4. 5.7: use the Pose Search field in Choosers to filter per-asset results by game logic (Experimental).

## Verify

- Use the Rewind Debugger / motion matching debug tools to inspect chosen poses and costs.
- Memory budget of databases on target platforms.

## Gotchas

- Database size grows with data; profile memory.
- Chooser integration is Experimental in 5.7.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Motion Matching (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.8)
- [Motion Matching (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - Motion Matching Chooser](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motionmatchingchooserintegration(experimental))

## Related skills

- `ue-mover`
- `ue-motion-pose-search-db`
- `ue-motion-chooser`
- `ue-motion-warping`
- `ue-motion-anim-warping`
- `ue-ik-retargeting`
- `ue5-cpp-programmer`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when character locomotion uses Motion Matching (Pose Search) and Choosers. Do NOT use it for: Simple NPCs where state machines suffice; retargeting -> `ue-ik-retargeting`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable Pose Search (Edit > Plugins > Animation), restart.
3. Create a Pose Search Schema (Content Browser > Animation > Motion Matching > Pose Search Schema) for the skeleton; create a Database; add the Motion ...
4. Use Epic's Game Animation Sample project for advanced setups (owner downloads Fab/samples).
5. 5.7: use the Pose Search field in Choosers to filter per-asset results by game logic (Experimental).
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER add animation to a database without checking its tags and costs.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the Pose Search debugger capture in PIE and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Database coverage is checked for gaps
- [ ] Search cost is measured
- [ ] Transitions are reviewed in motion
- [ ] Use the Rewind Debugger / motion matching debug tools to inspect chosen poses and costs.
- [ ] Memory budget of databases on target platforms.
- [ ] Database size grows with data; profile memory.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Pose Search available; Motion Matching Chooser integration Experimental. |
| 5.8.4 | Available (doc page for 5.8; ChaosMover adds trajectory prediction for motion-matching workflows). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `PoseSearch` (Pose Search): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `Chooser` (Chooser): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motionmatchingchooserintegration(experimental)
<!-- skill-contract:end -->

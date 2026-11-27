---
name: ue-character-locomotion
description: "AAA character locomotion pack: ControlRig, MotionWarping, PoseSearch/AnimationWarping, GameplayCameras. Use when building traversal and camera feel on UE 5.7.4/5.8.4."
owners: [gameplay-programmer, technical-artist, unreal-specialist]
argument-hint: "[plan|execute|audit]"
user-invocable: false
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Bash(python tools/ue_engine_path.py *), Bash(py tools/ue_engine_path.py *), Bash(python tools/ask.py *), Bash(py tools/ask.py *)
model: sonnet
---

# ue-character-locomotion

**Responsible agents:** `gameplay-programmer`, `technical-artist`, `unreal-specialist`.
Unreal-only AAA workflow pack. Pins: **5.7.4** and **5.8.4**. Runner: `python tools/ue_run.py` (new, build, python, test, package, launch, shot). Editor bridge: on 5.8.4 the built-in MCP server ([docs/UNREAL-MCP-58.md](../../../docs/UNREAL-MCP-58.md)); on 5.7.4 headless editor Python through `tools/ue_run.py python`; UnrealClaude is optional (auto-approve stays false).

## Availability per engine pin

| Pin | Status |
|---|---|
| 5.7.4 | MotionWarping, PoseSearch, AnimationWarping, ControlRig family present. Verify exact .uplugin name on disk (UAF wrappers may appear in CSV). |
| 5.8.4 | Same plus Layer B Chooser may assist selection — NOT ASSESSED on 5.7.4. |

## Required plugins (allowlist gate)

The allowlist is the `engine_plugins` list for the active pin in `project.yaml` (`ue_5_7_4` / `ue_5_8_4`).

- `ControlRig`
- `MotionWarping`
- `PoseSearch`
- `AnimationWarpingRuntime`
- `GameplayCameras`

If `project.yaml` `engine_plugins` has no list for the active pin, propose this pack's plugins to the owner: `python tools/ask.py ask --section engine_plugins --question "Enable <plugins> for <pin>?" --by <agent> --why "<pack> needs them"`. After the owner approves, write the list to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then continue. Until then produce the plan and gaps only; never enable a plugin or invent Content without that approval.

## Deep skills (consult, do not duplicate)

- `ue-motion-matching`
- `ue-cpp-animation-system`
- `ue-cpp-gameplay-cameras`
- `ue-control-rig-physics`
- `ue-ik-retargeting`

## Before you start

1. Read `docs/engine-reference/unreal/VERSION.md` and the `engine_plugins` list for the pin in `project.yaml`.
2. `python tools/ue_engine_path.py` → must be CONSISTENT.
3. Lock edit paths: `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
4. Missing design facts → `python tools/ask.py` / `/gap-fill`. Never invent.

## Steps

1. Pin + allowlist gate for locomotion plugins.
2. Locomotion architecture: CMC vs Mover — cite existing design; gap if undecided (`/ue-mover` only if allowlisted/tasked).
3. Animation: PoseSearch / motion matching plan via `/ue-motion-matching`; MotionWarping windows for vault/mantle.
4. ControlRig / IK: retarget and procedural fixes via `/ue-ik-retargeting` and `/ue-control-rig-physics` as needed.
5. Cameras: `/ue-cpp-gameplay-cameras` — no invented camera actors.
6. Perf: no per-frame allocations on anim notify hot paths; defer to `ue-cpp-memory-perf`.

## Output

Locomotion/camera plan + plugin matrix + verdict.

## Next step

Hand the verdict to the reviewer in `hierarchy.json`. For packaging claims use `/ue-build-package`.

## AAA quality gate (Unreal-only)

- Pins: Unreal Engine **5.7.4** and **5.8.4** only (`project.yaml` `engine.version`).
- No multi-engine fallbacks. Owners and reviewers come from `production/team/hierarchy.json`.
- UnrealClaude script auto-approve stays **false**; editor actions require consent.
- Evidence required for done: files, logs, or `python tools/step.py ok` proof.
- Performance: respect budgets in `docs/standards/performance-budgets.md` when claiming PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when character locomotion, ControlRig, MotionWarping, PoseSearch, or camera follow setup is in scope.

### 2. Mandatory steps (in order)

1. Resolve the pin; stop unless CONSISTENT.
2. Inventory existing skeletons/anims from KEEP before proposing new clips.
3. Plan ControlRig/MotionWarping/PoseSearch usage against allowlisted plugins only.
4. Link `/ue-ik-retargeting` when imported character bodies exist; a project-specific reimport procedure comes from the project's own design documents, otherwise log a gap.
5. Produce locomotion plan evidence with plugin status.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent animation sequences when KEEP clips exist.
- NEVER enable animation plugins outside allowlist.
- NEVER edit live E character Content without owner order.

### 4. Definition of Done (evidence required)

- Required evidence: skeleton/anim inventory, plugin allowlist rows, and locomotion plan path; FAIL without inventory.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] KEEP anims listed
- [ ] Plugins allowlisted
- [ ] Retarget skill linked
- [ ] No invented clips

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | ControlRig/MotionWarping/PoseSearch per inventory and the pin's `engine_plugins` list. |
| 5.8.4 | Same; verify 5.8 PoseSearch API names before citing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: retargeting without naming source/target skeletons.
- 5.8.4: citing 5.8-only mover APIs on a 5.7 pin.

### 8. Sources

- CCGS-authored skill (this repository)
- `project.yaml` (`engine_plugins`)
- `tools/ue_run.py`
- `docs/engine-reference/unreal/VERSION.md`
- `tools/ue_engine_path.py`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/?application_version=5.8
<!-- skill-contract:end -->


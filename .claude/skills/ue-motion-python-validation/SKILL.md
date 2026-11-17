---
name: ue-motion-python-validation
description: "MUST use when headless or Python validation of Pose Search, Chooser, warping, Mover, deformers or imported animation must emit a CCGS_MOTION PYVAL line (PythonScriptPlugin, -ExecutePythonScript). Feature work: ue-motion-* skills."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (headless Python motion proofs and host flags). Complements `ue-automation-tests` and the feature-specific `ue-motion-*` skills.

# Headless and Python validation for official motion features

Feature skills emit their own `CCGS_MOTION` lines (`POSEDB`, `CHOOSER`, `MWARP`, and the others). This skill is the shared host: run a pin-confirmed Python or headless editor pass that can load the official plugins in scope and report counts.

On both pins the official Python plugin is `PythonScriptPlugin` (`Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`): Beta, `EnabledByDefault` false. Enable it only after sign-off, a lock, and "May I write this to [path]?". Editor hosts use `-ExecutePythonScript=`. A commandlet cannot use that token; use `-run=PythonScript` only after confirming it on this pin.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Do not require 5.8-only CVars (`a.MotionWarping.UseMeshScale`, `a.MotionMatch.UseRawAnimationData`, `a.Budget.BudgetPressureBeforeEmergencyReducedWork`, and similar) in a script that also runs on 5.7.4. Do not require 5.7-only CVars (`a.MotionMatch.PartialKeyHashesMode`, `a.Budget.GBudgetPressureBeforeEmergencyReducedWork`) on 5.8.4.

Do not copy Game Animation Sample scripts. If a sample script is already present, cite it as `pochodny_od_producenta` and do not paste it into the repository.

The host must print:

`CCGS_MOTION PYVAL pin=<5.7.4|5.8.4> plugins=<int> assets=<int> ok=<0|1>`

FAIL if the line is missing, if Python was unavailable, or if `ok` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `PythonScriptPlugin` (Beta, `EnabledByDefault` false) | available | available |
| `-ExecutePythonScript`; `-RenderOffScreen` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a headless or Python motion validation host must emit `CCGS_MOTION PYVAL`. Do NOT use it for: feature-specific asset proofs (`ue-motion-pose-search-db` and the other `ue-motion-*` skills); general non-motion automation (`ue-automation-tests`); requiring 5.8-only CVars on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the script or editor command, whether the host is an editor or a commandlet, the plugins and assets in scope, and the written `ok` expectation.
3. Confirm `PythonScriptPlugin` on this pin. Enable it only after sign-off and a lock. Choose `-ExecutePythonScript` on an editor host, or a pin-confirmed commandlet token (never pass `-ExecutePythonScript` to a commandlet).
4. Build the command line. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Keep the script free of pin-foreign CVars. Do not paste Game Animation Sample source.
5. Run the host and capture `CCGS_MOTION PYVAL`. FAIL if Python was unavailable or `ok` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION PYVAL` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-ExecutePythonScript` to a commandlet; the official executer rejects it.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER require 5.8-only motion CVars on 5.7.4, or 5.7-only CVars on 5.8.4.
- NEVER copy Game Animation Sample scripts into the repository.

### 4. Definition of Done (evidence required)

- Required evidence: the launch command (host flags visible), plugin enable state, proof the host ran, and a `CCGS_MOTION PYVAL pin=... plugins=... assets=... ok=...` line.
- FAIL if the line is missing, if Python was unavailable, if `-nullrhi` was used on 5.7.4, if a pin-foreign CVar was required, or if `ok` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `PythonScriptPlugin` is present and enabled only after sign-off
- [ ] Editor hosts used `-ExecutePythonScript`; commandlets did not
- [ ] 5.7.4 used `-RenderOffScreen` (never `-nullrhi`)
- [ ] No pin-foreign CVars were required
- [ ] Game Animation Sample scripts were not copied
- [ ] `CCGS_MOTION PYVAL` shows `ok=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `PythonScriptPlugin` is present (Beta, off by default). `-RenderOffScreen` is in LaunchEngineLoop. A live Python motion run was not executed in this staging pass. |
| 5.8.4 | The same plugin and host flags are present. A live Python motion run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python starts, so a missing line looks like a script bug. Shared scripts must not call 5.8-only MotionMatch or Budget CVars.
- 5.8.4: `a.MotionMatch.PartialKeyHashesMode` and `a.Budget.GBudgetPressureBeforeEmergencyReducedWork` are not on this pin.
- Both pins: this host skill does not replace a feature proof line (`POSEDB`, `CHOOSER`, and the others).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`, `LaunchEngineLoop.cpp` (`-RenderOffScreen`), pin-specific CVar lists in the official Animation and Budget allocator sources.
<!-- skill-contract:end -->

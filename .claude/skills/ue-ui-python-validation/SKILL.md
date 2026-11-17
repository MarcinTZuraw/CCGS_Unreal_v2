---
name: ue-ui-python-validation
description: "MUST use when official headless or Python validation of Unreal UI must emit a CCGS_UI PYVAL line. Covers PythonScriptPlugin and -ExecutePythonScript host rules; complements feature-specific ue-ui-* proofs."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, ui-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (headless Python UI proofs and host flags). Complements `ue-automation-tests` and the feature-specific `ue-ui-*` / `ue-ui-accessibility-*` skills.

# Headless and Python validation for official UI

Feature skills emit their own `CCGS_UI` lines. This skill is the shared host: run a pin-confirmed Python or headless editor pass that can actually paint Slate/UMG, and count widgets plus labelled-accessible coverage.

On both pins the official Python plugin is `PythonScriptPlugin` (`Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`): Beta, `EnabledByDefault` false. Enable it only after sign-off, a lock, and "May I write this to [path]?".

Host rules, both pins:

- Editor hosts may use `-ExecutePythonScript`. Commandlets must not: the official executer rejects that token on a commandlet.
- Use a real RHI. On 5.7.4 pass `-RenderOffScreen`. Never pass `-nullrhi` (Slate/UMG proofs are not honest without a renderer).
- `unreal.load_asset` is present in the official typestubs. Do not invent a typestub module that was not found on this pin.

The script should load the in-scope widget blueprints, count them, and report how many expose non-empty `GetAccessibleText()` (or the stored `AccessibleText`) versus issues (missing labels, missing string tables, CommonUI screens without a focus target). Feature-specific FAIL thresholds stay in those skills; this line fails on host or count problems.

Proof line:

`CCGS_UI PYVAL pin=<5.7.4|5.8.4> widgets=<int> labeled=<int> issues=<int>`

FAIL if the line is missing, if Python was unavailable, if `widgets` is 0, or if `issues` is above the written maximum (default 0).

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `PythonScriptPlugin` (Beta, off by default) | available | available |
| `-ExecutePythonScript` on an editor host (not a commandlet) | available | available |
| `-RenderOffScreen` / real RHI | required | required (never `-nullrhi`) |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a headless or Python UI validation host must emit `CCGS_UI PYVAL`. Do NOT use it for: feature-specific CommonUI, MVVM, accessibility or import proofs (those keep their own `CCGS_UI` lines), or audio-host flags from `ue-audio-python-validation`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the widget or asset list, the Python script or `-ExecutePythonScript` argument, and the written maximum for `issues`.
3. Confirm `PythonScriptPlugin` on this pin (Beta, off by default). Enable it only after sign-off and a lock. Choose `-ExecutePythonScript` on an editor host; never pass that token to a commandlet.
4. Build the command line with a real RHI. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Run the host and count widgets, labelled-accessible widgets, and issues.
5. Capture `CCGS_UI PYVAL`. FAIL if Python was unavailable, if `widgets` is 0, or if `issues` is above the written maximum.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-ExecutePythonScript` to a commandlet; the official executer rejects it.
- NEVER pass `-nullrhi` on either pin for a UI Python proof; 5.7.4 must use `-RenderOffScreen`.
- NEVER invent a typestub or Python type that is not present on this pin.
- NEVER treat this host line as a substitute for a feature-specific `CCGS_UI` proof.

### 4. Definition of Done (evidence required)

- Required evidence: the launch command (RHI flags visible), plugin enable state, proof the host ran, and a `CCGS_UI PYVAL pin=... widgets=... labeled=... issues=...` line compared to the written maximum.
- FAIL if the line is missing, Python was unavailable, `widgets` is 0, `-nullrhi` was used, a commandlet was given `-ExecutePythonScript`, or `issues` is above the written maximum.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `PythonScriptPlugin` is present and enabled only after sign-off
- [ ] Editor hosts used `-ExecutePythonScript`; commandlets did not
- [ ] 5.7.4 used `-RenderOffScreen`; no `-nullrhi` on either pin
- [ ] `widgets` is at least 1
- [ ] `issues` is at or under the written maximum
- [ ] `CCGS_UI PYVAL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `PythonScriptPlugin` is present (Beta, off by default). `-ExecutePythonScript` and `-RenderOffScreen` are official host flags. A live Python UI run was not executed in this staging pass. |
| 5.8.4 | The same plugin and the same official host flags are present. A live Python UI run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python starts, so a missing line looks like a script bug. Always use `-RenderOffScreen`.
- 5.8.4: the same RHI rule applies; a widget count of 0 is still FAIL.
- Both pins: this is the host. CommonUI activation, MVVM binds and a11y labels still need their own feature lines.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`. Official typestubs include `unreal.load_asset`.

<!-- skill-contract:end -->

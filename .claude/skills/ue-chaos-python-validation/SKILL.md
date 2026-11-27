---
name: ue-chaos-python-validation
description: "MUST use when official headless or Python validation of Chaos scenes is run (PythonScriptPlugin, -ExecutePythonScript, -run=PythonScript, ExecutePythonCommand / IsPythonAvailable, optional AChaosCacheManager). Emits CCGS_CHAOS."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools Programmer (headless / Python Chaos validation). Complements `ue-automation-tests` and `ue-chaos-perf-budgets`.

# Headless and Python validation for Chaos

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

On both pins the official Python plugin is `PythonScriptPlugin` (Beta, `EnabledByDefault` false). Enable it only after sign-off, a lock, and "May I write this to [path]?". Official library APIs on `UPythonScriptLibrary` include `IsPythonAvailable`, `IsPythonConfigured`, `IsPythonInitialized`, and `ExecutePythonCommand`. Confirm `IsPythonAvailable` before treating a script failure as a Chaos failure.

Command line, confirmed in `EditorPythonExecuter.cpp` on both pins:

- Editor host (including `UnrealEditor-Cmd` with a map, not a commandlet): `-ExecutePythonScript=<script>`.
- A commandlet cannot use `-ExecutePythonScript` (the official log says so). Use `-run=PythonScript` for a commandlet, after confirming that token on this pin.
- `-ScriptErrorsAreFatal` is parsed by the same official executer.

The script or host must print a single proof line:

`CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`

`bodies` and `time_ms` follow `ue-chaos-perf-budgets` (official count and confirmed stat or named wall-clock). FAIL if the line is missing, if `bodies` is outside min/max, if `time_ms` exceeds the cap, or if Python was not available. On 5.7.4 NEVER pass `-nullrhi`; use `-RenderOffScreen`.

Optional Chaos Caching (Experimental, `EnabledByDefault` false on both pins) can play a recorded sim through official types `UChaosCache`, `UChaosCacheCollection`, and `AChaosCacheManager` (`CacheManagerActor.h`; `AChaosCachePlayer` is a subclass). Enable Caching only after sign-off. Caching is not required for a valid proof.

General Unreal automation (Gauntlet, test framework) stays in `ue-automation-tests`. This skill only covers the Python/headless host that emits `CCGS_CHAOS` for official Chaos types.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `PythonScriptPlugin` (Beta, `EnabledByDefault` false) | available | available |
| `-ExecutePythonScript`, `-run=PythonScript` (commandlet note), `UPythonScriptLibrary::ExecutePythonCommand`, `IsPythonAvailable` | available | available |
| `UChaosCache`, `UChaosCacheCollection`, `AChaosCacheManager` (plugin `ChaosCaching`, Experimental, default off) | available | available |

## Proof

Launch the official headless editor host with `-ExecutePythonScript` (or the confirmed commandlet token), print `CCGS_CHAOS`, and compare thresholds. FAIL on a missing line, unavailable Python, or a missed bound. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official headless or Python validation of a Chaos scene must emit `CCGS_CHAOS`. Do NOT use it for: general automation that is not Chaos (`ue-automation-tests`); writing the numeric budget itself (`ue-chaos-perf-budgets`); passing `-ExecutePythonScript` to a commandlet.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the map or scene, the Python script, the host kind (editor vs commandlet), the official count and time source, and the `bodies` / `time_ms` thresholds.
3. Confirm `PythonScriptPlugin` on this pin. Enable it only after sign-off, a lock, and "May I write this to [path]?". Check `IsPythonAvailable` (or official equivalent) before blaming Chaos.
4. Choose the official launch token: `-ExecutePythonScript` for the editor host, `-run=PythonScript` only for a commandlet after confirming it. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.
5. Run the host, capture the `CCGS_CHAOS` line, and compare it to the written budget. If Chaos Caching is used, confirm `AChaosCacheManager` / `UChaosCacheCollection` on this pin and sign off the Experimental plugin.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-ExecutePythonScript` to a commandlet; the official executer rejects it.
- NEVER treat a missing Python plugin as a Chaos solver failure.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_CHAOS` line is missing, when Python was unavailable, or when `bodies` / `time_ms` miss the written budget.

### 4. Definition of Done (evidence required)

- Required evidence: the launch command (with the official Python token), proof that Python was available, and a `CCGS_CHAOS pin=... bodies=... time_ms=...` line compared to pre-written thresholds.
- FAIL if the line is missing, if Python was unavailable, if `bodies` is outside min/max, or if `time_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `PythonScriptPlugin` had sign-off when enabled
- [ ] Editor host used `-ExecutePythonScript`; commandlets used the confirmed `-run=PythonScript` token
- [ ] `IsPythonAvailable` (or official equivalent) was checked
- [ ] The script printed `CCGS_CHAOS` with official counts and time
- [ ] Caching, if used, went through official `AChaosCacheManager` types after sign-off
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official `PythonScriptPlugin`, `-ExecutePythonScript`, `UPythonScriptLibrary`, and Chaos Caching types are present. A live headless Python Chaos run was not executed in this staging pass. |
| 5.8.4 | The same official types and tokens are present. A live headless Python Chaos run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python initializes, so the line is missing and looks like a script bug. That is a host failure. Paths with spaces must follow the official `-ExecutePythonScript` quoting examples in `EditorPythonExecuter.cpp`.
- 5.8.4: do not take a 5.9 Python executer flag as present on this pin. 5.9 features are not available on the pinned engines.
- Both pins: `ExecutePythonCommand` is the library function; `-ExecutePythonScript` is the command-line token. Mixing the two names in a runbook causes a false "API missing" report. Passing `-ExecutePythonScript` with `-run=` as a commandlet is rejected by the official executer, which tells you to use `-run=PythonScript` instead.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PythonScriptPlugin and ChaosCaching trees on 2026-11-17.
- `EditorPythonExecuter.cpp` (`-ExecutePythonScript`, commandlet note for `-run=PythonScript`, `-ScriptErrorsAreFatal`)
- `PythonScriptLibrary.h` (`UPythonScriptLibrary`)
- `CacheManagerActor.h` (`AChaosCacheManager`, `AChaosCachePlayer`)
<!-- skill-contract:end -->

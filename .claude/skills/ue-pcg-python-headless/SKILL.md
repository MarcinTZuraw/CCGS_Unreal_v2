---
name: ue-pcg-python-headless
description: "MUST use when a PCG graph is generated headless on 5.7.4 or 5.8.4 via UnrealEditor-Cmd and a Python script, logging instance count and generation time, failing above a written threshold. Shared hard proof for PCG skills."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer / tools (Python and headless generation). Complements `ue-pcg-framework`. This file owns the proof command; other PCG skills call it.

# Headless PCG generate proof

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

There is no official `PCGCommandlet` in the installed 5.7.4 or 5.8.4 PCG trees. Headless proof uses the editor command-line process `UnrealEditor-Cmd` with `-ExecutePythonScript=` pointing at a project-local Python file. On 5.7.4 NEVER pass `-nullrhi` (Null can be assigned to TNotNull and abort the run). Use `-RenderOffScreen` on both pins unless a later, sourced check on that exact binary says otherwise.

The script must resolve a `UPCGComponent`, call its Blueprint-callable generate API, wait until generation finishes, count spawned instances from managed resources or ISM components, measure wall time, and print one machine-readable line:

`CCGS_PCG_GEN pin=<5.7.4|5.8.4> graph=<name> instances=<int> time_ms=<int>`

FAIL if that line is missing, if `instances` is above the written cap or zero when spawn was required, or if `time_ms` is above the written threshold. Thresholds are written down before the run, never after seeing the log.

The C++ methods on both pins are `UPCGComponent::Generate(bool bForce)`, `GenerateLocal(bool bForce)`, `Cleanup` / `CleanupLocal`, and `GetGeneratedGraphOutput()`. Editor Python typically exposes BlueprintCallable functions in snake_case. Confirm the exact Python spelling on this pin with `help(unreal.PCGComponent)` or the generated stub before writing the script; do not invent a wrapper name.

The in-graph node `UPCGExecutePythonScriptSettings` / `FPCGExecutePythonScriptElement` lives in the official `PCGPythonInterop` plugin (both pins). That node is not the command-line proof. `UPCGPythonDataProcessorSettings` (header `PCGPythonDataProcessor.h`) exists only on 5.8.4 in that same plugin; it is forbidden on 5.7.4.

The official `PCG` plugin is not enabled by default on 5.7.4 and is enabled by default on 5.8.4. If the plugin is off, enable it only after a lock and "May I write this to [path]?".

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPCGComponent::Generate(bool)`, `GenerateLocal(bool)`, `GetGeneratedGraphOutput` | available | available |
| Command-line switch `-ExecutePythonScript` (editor, not a PCG commandlet) | use this; do not invent `PCGCommandlet` or an unsourced `-run=PythonScript` alias | same |
| `-RenderOffScreen` required; `-nullrhi` forbidden on 5.7.4 | required | use `-RenderOffScreen` unless a sourced check says otherwise |
| Official plugin `PCGPythonInterop`; `UPCGExecutePythonScriptSettings` | available (in-graph node, not the CLI proof) | available |
| `UPCGPythonDataProcessorSettings` / `PCGPythonDataProcessor.h` | not available | available (5.8-only; do not use on 5.7.4) |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG graph has to be generated headless, when another official PCG skill asks for the `CCGS_PCG_GEN` proof, or when instance count and generation time must be logged against a threshold. Do NOT use it for: writing a custom native node (`ue-pcg-custom-nodes-cpp`); World Partition builder commandlet runs (`ue-pcg-partitioned-world`); authoring the graph itself (`ue-pcg-graph-authoring`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `.uproject`, optional map, the actor/component or graph to generate, the instance cap, and the `time_ms` threshold. Write those two numbers down before launching the editor.
3. Confirm the official `PCG` plugin is enabled for this project on this pin. If it must be turned on, take a lock and ask "May I write this to [path]?".
4. Confirm the Python callable on this pin (`help(unreal.PCGComponent)` or the generated stub) maps to `Generate(bool bForce)` / `GenerateLocal(bool bForce)`. If the name cannot be confirmed, stop with NOT SOURCEABLE.
5. Write a project-local script that generates, waits, counts instances from managed ISM / ISM components / `GetGeneratedGraphOutput`, and prints exactly one `CCGS_PCG_GEN` line with `pin`, `graph`, `instances` and `time_ms`.
6. Launch `UnrealEditor-Cmd` with `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen -ExecutePythonScript=<script>`. On 5.7.4 NEVER add `-nullrhi`. Do not invent a `PCGCommandlet`.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER invent a `PCGCommandlet` or silently replace `-ExecutePythonScript` with an unsourced alias.
- NEVER use `UPCGPythonDataProcessorSettings` on 5.7.4.
- NEVER report PASS when the `CCGS_PCG_GEN` line is missing, when `instances` is above the cap or zero when spawn was required, or when `time_ms` is above the threshold.
- NEVER write the script or enable the plugin without a lock and "May I write this to [path]?".

### 4. Definition of Done (evidence required)

- Required evidence: the exact `UnrealEditor-Cmd` line, process exit code 0, the `CCGS_PCG_GEN` line with `pin`, `graph`, `instances` and `time_ms`, and the two thresholds that were written before the run.
- FAIL if the process exits non-zero, if the log line is missing, if `instances` is above the cap or zero when spawn was required, or if `time_ms` is above the threshold.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Engine path came from `python tools/ue_engine_path.py` and was CONSISTENT
- [ ] Instance cap and `time_ms` threshold were recorded before launch
- [ ] Python method names were confirmed on this pin, not guessed
- [ ] 5.7.4 command used `-RenderOffScreen` and did not use `-nullrhi`
- [ ] One `CCGS_PCG_GEN` line contains pin, graph, instances and time_ms
- [ ] `UPCGPythonDataProcessorSettings` was not used on 5.7.4

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UPCGComponent` generate APIs and official `PCGPythonInterop` (`UPCGExecutePythonScriptSettings`) present. `UPCGPythonDataProcessorSettings` not present. Live headless generate was not run in this staging pass. |
| 5.8.4 | Same generate APIs and Execute Python Script node, plus 5.8-only `UPCGPythonDataProcessorSettings`. Live headless generate was not run in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor before generate runs. The `PCG` plugin is off by default; a script that imports `unreal.PCGComponent` then fails is not a graph failure. `UPCGPythonDataProcessorSettings` does not exist here.
- 5.8.4: `UPCGPythonDataProcessorSettings` is not a substitute for the command-line `-ExecutePythonScript` proof. Do not treat a 5.8-only processor as portable.
- Both pins: the in-graph Execute Python Script node runs on the game/editor thread and is a different path from this CLI proof. Counting preview points instead of managed instances makes the cap meaningless.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG and `PCGPythonInterop` trees on 2026-11-17.
- `Engine/Plugins/PCG/Source/PCG/Public/PCGComponent.h`
- `Engine/Plugins/PCGInterops/PCGPythonInterop/` (`PCGExecutePythonScript.h` on both pins; `PCGPythonDataProcessor.h` on 5.8.4 only)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->

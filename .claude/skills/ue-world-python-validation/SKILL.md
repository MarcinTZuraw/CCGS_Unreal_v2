---
name: ue-world-python-validation
description: "MUST use when official headless or Python validation of a World Partition map or world actors must emit a CCGS_WORLD PYVAL line. Covers PythonScriptPlugin and -ExecutePythonScript host rules; complements feature-specific CCGS_WORLD proofs."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (headless Python world proofs and host flags). Complements `ue-automation-tests` and the feature-specific `ue-world-*` skills.

# Headless and Python validation for official world features

Feature skills emit their own `CCGS_WORLD` lines. This skill is the shared host: run a pin-confirmed Python or headless editor pass that can actually stream and paint the world, and count maps plus issues (missing partition, unloaded required cells, missing water zone, unsourced types).

On both pins the official Python plugin is `PythonScriptPlugin` (`Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`): Beta, `EnabledByDefault` false. Enable it only after sign-off, a lock, and "May I write this to [path]?".

Host rules, both pins:

- Editor hosts may use `-ExecutePythonScript`. Commandlets must not.
- Use a real RHI. On 5.7.4 pass `-RenderOffScreen`. Never pass `-nullrhi` (World Partition cell state and water/landscape proofs are not honest without a renderer).
- If a World Partition builder commandlet is used instead of Python, do not pass `-ExecutePythonScript` to it; use the official builder tokens and `-AllowCommandletRendering` when required.

Proof line:

`CCGS_WORLD PYVAL pin=<5.7.4|5.8.4> maps=<int> issues=<int>`

FAIL if the line is missing, if Python was unavailable (when Python was the chosen host), if `maps` is 0, or if `issues` is above the written maximum (default 0).


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Run a Python editor host with -ExecutePythonScript on map <MAP>, pin <5.7.4|5.8.4>, flags -RenderOffScreen and never -nullrhi. Emit CCGS_WORLD PYVAL maps=<int> issues=<int> and FAIL if maps is 0 or issues exceed the written maximum.`
2. `Do not pass -ExecutePythonScript to UWorldPartitionBuilderCommandlet. If a builder is used instead, follow that feature skill and still never use -nullrhi.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a headless or Python world validation host must emit `CCGS_WORLD PYVAL`. Do NOT use it for: feature-specific streaming, HLOD, water, landscape or foliage proofs (those keep their own `CCGS_WORLD` lines).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the partitioned or world map list, the Python script path, and the written maximum for `issues` (missing partition, unloaded required cells, `Unloaded` runtime data layers, water zone without mesh, empty procedural-foliage volumes).
3. Confirm `PythonScriptPlugin` (Beta, off by default) and that the script will query sourced world types (`UWorldPartition` / `UWorldPartitionSubsystem`, `ALandscape`, `AWaterZone`, `AProceduralFoliageVolume`, `ALevelInstance`, `UDataLayerManager`) rather than UMG widgets. Enable the plugin only after sign-off and a lock. `-ExecutePythonScript` is for an editor host; never pass it to `UWorldPartitionBuilderCommandlet`.
4. Launch the editor against those maps with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`). The script must print per-map counts of the sourced world types and an issue list. A missing `UWorldPartition` on a map that is supposed to be partitioned is an issue, not a silent skip.
5. Capture `CCGS_WORLD PYVAL`. FAIL if the host did not load Python when Python was chosen, if `maps` is 0, if a required partitioned map reported no `UWorldPartition`, or if `issues` is above the written maximum.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-ExecutePythonScript` to a commandlet; the official executer rejects it.
- NEVER pass `-nullrhi` on either pin for a world Python proof; 5.7.4 must use `-RenderOffScreen`.
- NEVER treat this host line as a substitute for a feature-specific `CCGS_WORLD` proof.

### 4. Definition of Done (evidence required)

- Required evidence: the launch command (RHI flags visible), plugin enable state, proof the host ran, and a `CCGS_WORLD PYVAL pin=... maps=... issues=...` line compared to the written maximum.
- FAIL if the line is missing, Python was required but unavailable, `maps` is 0, `-nullrhi` was used, a commandlet was given `-ExecutePythonScript`, or `issues` is above the written maximum.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Script queried world types (`UWorldPartition`, landscape, water, foliage volumes, level instances or data layers), not UMG widgets
- [ ] `PythonScriptPlugin` was enabled only after sign-off when Python was the host
- [ ] `-ExecutePythonScript` was not passed to `UWorldPartitionBuilderCommandlet`
- [ ] A required partitioned map reported a `UWorldPartition` object
- [ ] 5.7.4 used `-RenderOffScreen`; no `-nullrhi` on either pin
- [ ] `maps>=1` and `issues` is at or under the written cap; `CCGS_WORLD PYVAL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `PythonScriptPlugin` is present (Beta, off by default). `-ExecutePythonScript` and `-RenderOffScreen` are official host flags. A live Python world run was not executed in this staging pass. |
| 5.8.4 | The same plugin and official host flags are present. A live Python world run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python starts or report empty cell counts. Always use `-RenderOffScreen`.
- 5.8.4: the same RHI rule applies; a map count of 0 is still FAIL.
- Both pins: this is the host. Streaming, HLOD, water and foliage still need their own feature lines.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`.

<!-- skill-contract:end -->

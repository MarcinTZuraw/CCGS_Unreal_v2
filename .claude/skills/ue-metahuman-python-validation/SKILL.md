---
name: ue-metahuman-python-validation
description: "MUST use when headless or Python validation of MetaHuman characters is run (PythonScriptPlugin, -ExecutePythonScript, UMetaHumanCharacterEditorSubsystem, official Content/Python examples). Emits CCGS_MH. 5.8-only examples forbidden on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (headless Python MetaHuman validation). Complements `ue-metahuman-creator` and `ue-automation-tests`.

# Headless and Python validation for MetaHuman

Creator's Python/Blueprint editing API is described in `ue-metahuman-creator`. This skill is the host and proof: run official scripts, emit `CCGS_MH`, and gate on thresholds.

On both pins the official Python plugin is `PythonScriptPlugin` (Beta, `EnabledByDefault` false). Enable it only after sign-off, a lock, and "May I write this to [path]?". Official editor automation types include `UMetaHumanCharacterEditorSubsystem` methods present on both pins: `SpawnMetaHumanActor`, `CanBuildMetaHuman`, `BuildMetaHuman`, `CommitBodyState`, `ImportFromFaceDna`. Confirm every extra method on this pin — many conforming and export helpers are 5.8-only.

Official example and test scripts live in `Engine/Plugins/MetaHuman/MetaHumanCharacter/Content/Python/` (and `examples/`). Files present on both pins include `example_assembly.py`, `example_add_grooms.py`, `example_sculpt_body.py`, `example_conform_body.py`, `example_create_asset.py`, `example_spawn_metahuman_actor.py`, `test_character_assembly.py`, and `test_sculpt_character.py`. Cite filenames; do not paste their source into this skill or into a new project file as if it were original text.

5.8.4 only (forbidden as a required script on 5.7.4): `example_export_tools.py`, `example_conform_from_custom_mesh.py`, `example_conform_from_identity.py`, `example_conform_body_from_template.py`, `example_conform_body_whole_rig_from_dna.py`, and the matching `test_export_tools.py` / `test_conform_from_*` files (except the 5.7-only `test_conform.py`).

Command line (same official executer as other CCGS Python skills): editor host uses `-ExecutePythonScript=`; a commandlet cannot use that token and should use `-run=PythonScript` after confirming it on this pin. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The script or host must print:

`CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`

FAIL if the line is missing, if Python was unavailable, if a 5.8-only script was required on 5.7.4, or if `count` / `time_ms` miss the budget.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `PythonScriptPlugin`; `-ExecutePythonScript`; `UMetaHumanCharacterEditorSubsystem` shared methods | available | available |
| Official shared examples (`example_assembly.py`, `example_sculpt_body.py`, `example_spawn_metahuman_actor.py`, …) | available | available |
| `example_export_tools.py`, `example_conform_from_custom_mesh.py`, `example_conform_from_identity.py` | not available | available (5.8-only) |

## Proof

Launch the official headless editor host with `-ExecutePythonScript` (or the confirmed commandlet token), print `CCGS_MH`, and compare thresholds. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official headless or Python validation of a MetaHuman character must emit `CCGS_MH`. Do NOT use it for: describing Creator sculpt tools (`ue-metahuman-creator`); general non-MetaHuman automation (`ue-automation-tests`); requiring 5.8-only example scripts on 5.7.4; passing `-ExecutePythonScript` to a commandlet.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the character or script, the host kind (editor vs commandlet), the official example or subsystem methods in scope, and the `count` / `time_ms` thresholds.
3. Confirm `PythonScriptPlugin` and the script file on this pin. Enable the plugin only after sign-off, a lock, and "May I write this to [path]?". On 5.7.4 do not require 5.8-only example files.
4. Launch with `-ExecutePythonScript` on an editor host, or the confirmed commandlet token. On 5.7.4 use `-RenderOffScreen`. Record the MetaHuman licence for any character the script touches.
5. Capture the `CCGS_MH` line and compare it to the written budget.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER require `example_export_tools.py` or other 5.8-only examples on 5.7.4.
- NEVER pass `-ExecutePythonScript` to a commandlet; the official executer rejects it.
- NEVER paste official example source into a new file as if it were original CCGS text; cite the plugin path.
- NEVER ignore the MetaHuman licence for characters touched by the script.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_MH` line is missing, when Python was unavailable, or when counts or time miss the budget.

### 4. Definition of Done (evidence required)

- Required evidence: the launch command, the official script or subsystem method used, proof the host ran, a licence note, and a `CCGS_MH pin=... count=... time_ms=...` line compared to pre-written thresholds.
- FAIL if the line is missing, if Python was unavailable, if a 5.8-only script was required on 5.7.4, if `count` is outside min/max, or if `time_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Script file exists on this pin's official `Content/Python` tree
- [ ] Editor host used `-ExecutePythonScript`
- [ ] Shared subsystem methods were confirmed; 5.8-only methods were not used on 5.7.4
- [ ] Official examples were cited by filename, not pasted
- [ ] Licence was recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official shared Python examples and shared EditorSubsystem methods are present. 5.8 export/custom-mesh example files are absent. A live headless Python MetaHuman run was not executed in this staging pass. |
| 5.8.4 | The same shared files plus 5.8-only export and custom-mesh examples. A live headless run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python initializes, so the line is missing and looks like a script bug. Requiring `example_export_tools.py` fails the pin. 5.7 has `test_conform.py`, which is not on 5.8.4 under that name.
- 5.8.4: `test_conform.py` is not the 5.8 filename (`test_conform_from_*` instead). A script that still calls 5.7 `ConformBody` without checking the 5.8 subsystem header is a pin bug.
- Both pins: `BuildMetaHuman` and `SpawnMetaHumanActor` are editor subsystem methods. They are not a packaged commandlet by themselves. Cloud texture downloads in official examples may need a signed-in Epic account — if that path was not run, report `NOT ASSESSED`, never PASS.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHumanCharacter `Content/Python` trees and `MetaHumanCharacterEditorSubsystem.h` on 2026-11-17.
- Official example filenames under `MetaHumanCharacter/Content/Python/examples/`
<!-- skill-contract:end -->

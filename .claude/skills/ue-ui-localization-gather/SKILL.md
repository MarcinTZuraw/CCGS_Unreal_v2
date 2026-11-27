---
name: ue-ui-localization-gather
description: "MUST use when the Localization Dashboard or a GatherText commandlet pass must emit a CCGS_UI LOCGATHER line for UI text. Complements the engine-neutral localize pipeline; never invents translations or replaces string tables."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [localization-lead, writer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Localization lead (official gather commandlets and dashboard targets). Complements `localize` (engine-neutral pipeline: freeze, RTL, VO, cultural review) and `ue-ui-string-tables` (authoring the FText / string tables themselves).

# Localization Dashboard and GatherText commandlets for UI

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

`localize` covers the studio pipeline (scan, freeze, cultural review, VO, RTL). This skill is the Unreal gather pass for UI text.

Official editor types on both pins:

- Dashboard: `ULocalizationSettings`, `ULocalizationTarget` (`Engine/Source/Editor/LocalizationDashboard/`)
- Commandlets: `UGatherTextCommandlet`, `UGatherTextFromSourceCommandlet`, `UGatherTextFromAssetsCommandlet`, `UGatherTextFromMetaDataCommandlet` (note the MetaData spelling in the UClass), `UGenerateGatherManifestCommandlet`, `UInternationalizationExportCommandlet`, `UGenerateTextLocalizationResourceCommandlet`
- Default-on editor helper: plugin `PortableObjectFileDataSource` (`EnabledByDefault` true)

`OneSkyLocalizationService` is a third-party Beta plugin, off by default; it is optional and not required.

Run gather as a commandlet (`UnrealEditor-Cmd.exe ... -run=GatherText ...` or the project's documented localization config). Never pass `-nullrhi`. If an editor host is used on 5.7.4, pass `-RenderOffScreen`. Do not pass `-ExecutePythonScript` to a commandlet.

Proof line:

`CCGS_UI LOCGATHER pin=<5.7.4|5.8.4> target=<name> gathered=<int> missing=<int>`

FAIL if the line is missing, if the commandlet exit code is not 0, if `gathered` is 0, or if `missing` is greater than the written maximum (default 0).

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULocalizationSettings`, `ULocalizationTarget` | available | available |
| Gather / export / manifest commandlets including `UGatherTextFromMetaDataCommandlet` | available | available |
| Plugin `PortableObjectFileDataSource` (`EnabledByDefault` true) | available | available |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the Unreal Localization Dashboard or a GatherText commandlet pass for UI text must emit `CCGS_UI LOCGATHER`. Do NOT use it for: the studio localization pipeline (`localize`), or authoring string tables and widget FText (`ue-ui-string-tables`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the localization target, the gather config, the written maximum for missing translations, and the UI packages or namespaces in scope.
3. Confirm `ULocalizationSettings` / `ULocalizationTarget` and the official gather commandlets on this pin, including `UGatherTextFromMetaDataCommandlet`. Do not require `OneSkyLocalizationService`.
4. Run the gather (and, if in scope, manifest / export / loc-res) commandlet against that target. Never pass `-nullrhi`. If an editor host is used on 5.7.4, pass `-RenderOffScreen`. Do not pass `-ExecutePythonScript` to the commandlet.
5. Capture `CCGS_UI LOCGATHER`. FAIL if the exit code is not 0, if `gathered` is 0, or if `missing` is above the written maximum.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER require the third-party `OneSkyLocalizationService` plugin.
- NEVER pass `-ExecutePythonScript` to a gather commandlet.
- NEVER treat a `localize` cultural-review note as a substitute for a gather count.

### 4. Definition of Done (evidence required)

- Required evidence: the target name, the commandlet and exit code, gathered and missing counts versus the written maximum, and a `CCGS_UI LOCGATHER pin=... target=... gathered=... missing=...` line.
- FAIL if the line is missing, the commandlet exit code is not 0, `gathered` is 0, or `missing` is above the written maximum.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Target comes from `ULocalizationSettings` / `ULocalizationTarget`
- [ ] Official gather commandlet ran with exit code 0
- [ ] `gathered` is at least 1
- [ ] `missing` is at or under the written maximum
- [ ] No `-nullrhi`; 5.7.4 editor hosts used `-RenderOffScreen`
- [ ] `CCGS_UI LOCGATHER` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Localization Dashboard types and the gather / MetaData / manifest / export commandlets were found. `PortableObjectFileDataSource` is default-on. A live gather was not executed in this staging pass. |
| 5.8.4 | The same dashboard types and commandlets are present. A live gather was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a missing MetaData step is still a missed namespace; the class name is `UGatherTextFromMetaDataCommandlet`.
- 5.8.4: do not invent a 5.8-only gather commandlet name.
- Both pins: `localize` freeze/RTL/VO work is a different skill and does not emit this line.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Editor/LocalizationDashboard/`, `Engine/Source/Editor/UnrealEd/Classes/Commandlets/GatherTextFromMetadataCommandlet.h`, `GenerateGatherManifestCommandlet.h`, plugin `PortableObjectFileDataSource`.

<!-- skill-contract:end -->

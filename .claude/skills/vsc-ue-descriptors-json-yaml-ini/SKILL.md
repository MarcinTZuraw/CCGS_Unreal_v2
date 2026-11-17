---
name: vsc-ue-descriptors-json-yaml-ini
description: "MUST use when .uproject/.uplugin JSON, Config/*.ini (Default*.ini, CVars, section syntax) or CCGS YAML files are edited in VS Code; keeps descriptors valid and ini edits sourced."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, devops-engineer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [tools]
  content_kinds: [config]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", ".uproject", ".uplugin", "Config ini", "YAML", "DefaultEngine.ini", "CVar"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: editing .uproject/.uplugin, Config/*.ini and YAML tooling files safely

Descriptors are JSON the editor rewrites, ini files have their own merge rules, and CCGS keeps YAML tooling files. Small syntax mistakes break loading; this skill keeps edits valid and sourced.

## Inputs and tools

- Extension IDs: `redhat.vscode-yaml`, `tajemniktv.tajs-ue-ini-lab` (ini helper); `skyboxlabs.unrealengine-tools` is UNLICENSED and only mentioned.
- Engine plugin descriptors accept trailing commas that strict JSON tools reject (seen in engine `.uplugin` files on both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- A plugin is enabled by editing `.uproject`, or a CVar is set in an ini file.

## When not to use

descriptor semantics (`ue-plugin-dev`), logging config (`ue-logging-and-assertions`).

## Workflow

1. Edit descriptors with a JSON-aware editor but do not reformat the whole file; keep the editor's own layout so diffs stay small.
2. For ini edits, put project settings in `Config/Default*.ini`, never in `Saved/Config`; use `+`/`-`/`!` array operators correctly.
3. Cite the source of every CVar (engine source path or versioned doc) before adding it.
4. Validate CCGS YAML files with the YAML extension and run the repo tests that read them.
5. After changes, start the editor or a commandlet once and check the log for parse warnings.

## Verify

- Editor or commandlet log with no descriptor or ini parse warnings; repo tests pass.

## Gotchas

- Strict JSON formatters remove trailing commas or reorder keys, causing noisy diffs.
- Settings in `Saved/Config` are per machine and lost.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue-plugin-dev`
- `ue-logging-and-assertions`
- `vsc-ccgs-recommended-extensions`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Unreal descriptors, ini or CCGS YAML files are edited in VS Code. Do NOT use it for: descriptor semantics (`ue-plugin-dev`), logging config (`ue-logging-and-assertions`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Edit descriptors without full reformat.
3. Ini edits only in Config/Default*.ini with correct operators.
4. Source every CVar.
5. Validate YAML and run tests.
6. Check the log for parse warnings.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER add a CVar without a source.
- NEVER commit `Saved/Config`.
- NEVER mass-reformat engine-written descriptors.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the diff, the CVar sources, and the log check.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Small descriptor diffs
- [ ] Ini in Default*.ini
- [ ] CVars sourced
- [ ] YAML validated
- [ ] Log clean

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: plugin entries added by hand still need the plugin present for the active pin; check the engine plugin folder.
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

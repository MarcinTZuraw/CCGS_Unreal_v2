---
name: vsc-ue-ms-cpptools
description: "MUST use when VS Code uses Microsoft C/C++ (ms-vscode.cpptools) instead of clangd for Unreal: UBT -VSCode project files, c_cpp_properties.json and compileCommands, one IntelliSense engine only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [cpp, config]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", "cpptools", "c_cpp_properties.json", "Microsoft C/C++", "IntelliSense"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: Microsoft C/C++ (cpptools) IntelliSense for Unreal projects

The Microsoft extension reads the `c_cpp_properties.json` and per-project compile commands that UBT writes for VS Code. It is the simpler path when clangd is not wanted; the rule stays the same: only one IntelliSense engine.

## Inputs and tools

- Extension IDs: `ms-vscode.cpptools`, `ms-vscode.cpptools-extension-pack`, `ms-vscode.cpptools-themes`.
- UBT `-projectfiles -VSCode` writes `.vscode/c_cpp_properties.json` with a `compileCommands` field pointing at `compileCommands_<Project>.json` (VSCodeProjectFileGenerator).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- A team member prefers the Microsoft extension.
- The cpptools configuration is broken after a pin switch.

## When not to use

clangd setup (`vsc-ue-clangd-intellisense`), C++ APIs (`ue5-cpp-programmer`).

## Workflow

1. Generate VS Code project files with the active pin's UBT (`-projectfiles -VSCode -Project=... -Game -Engine`) and record the exit code.
2. Select the generated configuration in the C/C++ status bar entry; do not hand-edit generated `c_cpp_properties.json` (it is overwritten).
3. Disable the clangd extension in the workspace if it is installed.
4. Regenerate after module or pin changes; check that the include path list contains the active engine root.
5. Verify by opening a project file and hovering an engine type.

## Verify

- UBT command with exit code 0; generated `c_cpp_properties.json` references the active engine root.
- Hover on an engine type resolves without red squiggles in a compiling file.

## Gotchas

- Generated files are overwritten on every regeneration.
- Large projects make the IntelliSense database big; keep it outside the repo.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `vsc-ue-clangd-intellisense`
- `ue5-cpp-programmer`
- `vsc-ue-project-files`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when VS Code uses Microsoft C/C++ IntelliSense for Unreal. Do NOT use it for: clangd setup (`vsc-ue-clangd-intellisense`), C++ APIs (`ue5-cpp-programmer`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Generate -VSCode project files with the active UBT.
3. Select the generated configuration.
4. Disable clangd in the workspace.
5. Regenerate after changes and check include paths.
6. Verify hover and navigation.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER run cpptools IntelliSense and clangd together.
- NEVER commit generated `.vscode` C++ configuration with absolute engine paths.
- NEVER trust IntelliSense errors over a UBT build log.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT command with exit code and the generated configuration path showing the active engine root.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Generated with active UBT
- [ ] Generated config selected
- [ ] clangd disabled
- [ ] Regeneration rule written
- [ ] Hover verified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-NoCompileCommands` stops UBT from writing the compile commands file the configuration points to.
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

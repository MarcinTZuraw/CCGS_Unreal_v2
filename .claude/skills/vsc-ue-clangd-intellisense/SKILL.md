---
name: vsc-ue-clangd-intellisense
description: "MUST use when VS Code uses clangd for UE 5.7.4/5.8.4 C++: generate compile_commands.json with UBT (GenerateClangDatabase or -VSCode), write .clangd, exclude Intermediate/Saved, disable cpptools IntelliSense."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, tools-programmer, gameplay-programmer]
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
  trigger_keywords: ["VS Code", "clangd", "compile_commands.json", "GenerateClangDatabase", "IntelliSense", ".clangd"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: clangd IntelliSense for Unreal C++ (compile_commands from UBT)

clangd gives fast, accurate navigation for Unreal C++ when it reads a compile database produced by UnrealBuildTool. Running two language servers at once causes duplicate errors and high CPU, so this skill also turns off the Microsoft engine.

## Inputs and tools

- Extension IDs: `llvm-vs-code-extensions.vscode-clangd`; optional helpers `sidunrealde.vscodeunrealutils`, `rhighs.ue4-intellisense-fixes`, `stickoking.ue-vscode-helper` (only if already installed).
- UBT: `UnrealBuildTool.exe -Mode=GenerateClangDatabase -Project=<Project>.uproject <Target>Editor Win64 Development -OutputDir=<ProjectDir>` writes `compile_commands.json`; `-Include=`/`-Exclude=` narrow the file set.
- UBT: `-projectfiles -VSCode -Project=<Project>.uproject -Game -Engine` writes `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` (skip with `-NoCompileCommands`).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- A programmer edits Unreal C++ in VS Code and wants working go-to-definition and diagnostics.
- IntelliSense shows thousands of false errors after a pin switch.

## When not to use

C++ API choices (`ue5-cpp-programmer`, `ue-cpp-conventions`), module and Build.cs work (`ue-cpp-module-build-system`), the cpptools alternative (`vsc-ue-ms-cpptools`).

## Workflow

1. Resolve the pin and the engine root with `python tools/ue_engine_path.py`; use that engine's `UnrealBuildTool.exe`.
2. Generate the database with `-Mode=GenerateClangDatabase` for the editor target and Development configuration, output to the project root (or `.vscode`), and record the command and exit code.
3. Add a project `.clangd` that points at the database, removes MSVC-only flags clangd rejects, and adds `Intermediate`, `Saved`, `Binaries` and `DerivedDataCache` to the index exclusions.
4. Disable cpptools IntelliSense in the workspace (`C_Cpp.intelliSenseEngine` set to disabled) when clangd is active.
5. Regenerate after adding modules, changing Build.cs, or switching between 5.7.4 and 5.8.4; never reuse a database built for the other pin.
6. Check: open a gameplay `.cpp`, jump to an engine header, and confirm the clangd output panel shows no "compile command not found" for project files.

## Verify

- UBT command with exit code 0 and the database path; clangd log without missing-command errors for project files.
- Go-to-definition reaches an engine header of the active pin.

## Gotchas

- A database generated for 5.7.4 points at 5.7 headers after switching to 5.8.4.
- Indexing the whole engine takes long; exclude what you do not edit.
- Two language servers double every diagnostic.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue5-cpp-programmer`
- `ue-cpp-module-build-system`
- `vsc-ue-ms-cpptools`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when VS Code is set up with clangd for Unreal C++. Do NOT use it for: C++ API choices (`ue5-cpp-programmer`, `ue-cpp-conventions`), module and Build.cs work (`ue-cpp-module-build-system`), the cpptools alternative (`vsc-ue-ms-cpptools`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Resolve pin and UBT path.
3. Generate compile_commands.json with UBT and record exit code.
4. Write .clangd with exclusions.
5. Disable cpptools IntelliSense.
6. Regenerate after module or pin changes and check navigation.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER run clangd and cpptools IntelliSense together in one workspace.
- NEVER commit machine-specific absolute paths from compile_commands.json into the repository.
- NEVER treat clangd diagnostics as build results; UBT is the source of truth.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT command line with exit code, the database location, and a clangd log excerpt for one project file.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Database from the active pin
- [ ] .clangd exclusions set
- [ ] cpptools IntelliSense off
- [ ] Regeneration rule written
- [ ] Navigation verified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `GenerateClangDatabase` runs code-generation actions (UHT) by default; with `-NoExecCodeGenActions` the generated headers must already exist from an earlier build.
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

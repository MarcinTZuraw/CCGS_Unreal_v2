---
name: vsc-ue-attach-debugger
description: "MUST use when VS Code debugs UE 5.7.4/5.8.4 C++: launch or attach configurations for UnrealEditor/packaged builds, symbol paths per pin, -WaitForDebugger, DebugGame builds; never -nullrhi for render debugging."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, qa]
  content_kinds: [cpp, config]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", "attach debugger", "CodeLLDB", "cppvsdbg", "UnrealEditor.exe", "pdb symbols", "WaitForDebugger"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: attaching a debugger to UnrealEditor or a packaged game

Debugging Unreal from VS Code needs the right executable, matching symbols and a build configuration with usable optimisation. This skill covers the VS Code side; in-engine techniques stay in `ue-debugging-techniques`.

## Inputs and tools

- Extension IDs: `vadimcn.vscode-lldb` (CodeLLDB), `ms-vscode.cpptools` (Windows `cppvsdbg` type).
- Engine command-line handling for waiting on a debugger exists on both pins (`WaitForDebugger`).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- A crash or logic bug needs breakpoints in project or engine code.

## When not to use

Insights, logging and in-editor tools (`ue-debugging-techniques`, `ue-insights-profile`), Python debugging (`vsc-ue-python-editor`).

## Workflow

1. Build the editor target in DebugGame (or Development for engine-level work) with the active pin's UBT.
2. Create a launch configuration that starts that pin's `UnrealEditor.exe` with the project path, or attach to the running process.
3. Point symbol search at the project `Binaries` and the engine `Binaries/Win64` of the same pin; install engine debug symbols from the launcher if engine frames are needed.
4. Use `-WaitForDebugger` to break before startup code runs.
5. For render bugs use a real RHI; `-nullrhi` crashes the 5.7.4 editor and skips rendering on both pins.

## Verify

- Debug session log or screenshot with a hit breakpoint in project code and resolved engine frames.

## Gotchas

- Symbols from the other pin silently fail to load.
- Development builds optimise away locals.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue-debugging-techniques`
- `ue-headless-tests`
- `vsc-ue-clangd-intellisense`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a debugger is attached to Unreal from VS Code. Do NOT use it for: Insights, logging and in-editor tools (`ue-debugging-techniques`, `ue-insights-profile`), Python debugging (`vsc-ue-python-editor`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Build DebugGame with the active UBT.
3. Launch or attach to the same pin's editor.
4. Set symbol paths for the same pin.
5. Use -WaitForDebugger for startup.
6. Real RHI for render bugs.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER debug rendering under `-nullrhi`.
- NEVER mix binaries and symbols from different pins.
- NEVER commit launch configurations with personal absolute paths.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the launch/attach configuration (paths templated), and a session log with a hit breakpoint.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] DebugGame build
- [ ] Same-pin executable
- [ ] Same-pin symbols
- [ ] Startup wait used when needed
- [ ] Real RHI for render

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` crashes the 5.7.4 editor (see `ue-headless-tests`).
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

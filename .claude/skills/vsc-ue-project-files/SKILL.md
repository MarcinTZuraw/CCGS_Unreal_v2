---
name: vsc-ue-project-files
description: "MUST use when VS Code workspaces for UE 5.7.4/5.8.4 are generated or refreshed (UBT -projectfiles -VSCode on launcher installs without GenerateProjectFiles.bat) or build/open-editor tasks are run from VS Code."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [tools, programming]
  content_kinds: [config, cpp]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", "GenerateProjectFiles", "UnrealBuildTool -projectfiles", "uproject helper", "build task", "open editor"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: generating Unreal project files and running build/editor tasks

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Launcher installs have no `GenerateProjectFiles.bat`; UBT itself generates the VS Code workspace. Build and editor tasks should call the active pin's binaries through the CCGS engine binding.

## Inputs and tools

- UBT `-projectfiles -VSCode` (`GenerateProjectFilesMode.cs`), output under the project `.vscode` folder; `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` present on both installed pins, `GenerateProjectFiles.bat` absent.
- Optional helper extensions (only if installed): `ape1121.unreal-uproject-helper`, `hugocabel.uvch`, `tiagodsp.uetools`, `far-beyond-llc.ue5-dev-tools`, `breda-university-games.ueprojectgenerator`; `skyboxlabs.unrealengine-tools` is UNLICENSED and is only mentioned, never recommended.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- A fresh clone needs a VS Code workspace.
- Build or editor launch from VS Code uses the wrong engine.

## When not to use

Blueprint graph work (`ue5-blueprint-specialist`), .uplugin content (`ue-plugin-dev`), packaging (`ue-build-package`).

## Workflow

1. Resolve the engine root with `python tools/ue_engine_path.py`; stop if it is not CONSISTENT.
2. Run `UnrealBuildTool.exe -projectfiles -VSCode -Project=<abs>.uproject -Game -Engine` from that root and record the exit code.
3. Use the generated build tasks or `Build.bat <Target>Editor Win64 Development -Project=...` from the same root; never mix engines.
4. Open the editor with that root's `UnrealEditor.exe` and the project path.
5. Regenerate after adding modules or switching pins.

## Verify

- Logs of project-file generation and a build with exit code 0 from the same engine root.

## Gotchas

- Helper extensions may cache an engine path from a previous pin.
- Generated tasks embed absolute paths.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue-build-package`
- `vsc-ue-ms-cpptools`
- `ue-plugin-dev`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when VS Code project files or build/editor tasks for Unreal are generated or used. Do NOT use it for: Blueprint graph work (`ue5-blueprint-specialist`), .uplugin content (`ue-plugin-dev`), packaging (`ue-build-package`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Resolve engine root via tools/ue_engine_path.py.
3. Generate -VSCode project files with that UBT.
4. Build with the same root.
5. Launch the editor from the same root.
6. Regenerate after module or pin changes.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER generate project files with one engine and build with another.
- NEVER recommend UNLICENSED extensions in `.vscode/extensions.json`.
- NEVER commit generated workspace files containing absolute paths.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the generation and build command lines with exit codes and the engine root used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Engine root consistent
- [ ] Project files generated
- [ ] Build from same root
- [ ] Editor from same root
- [ ] Regeneration rule

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the 5.7.4 launcher install has no GenerateProjectFiles.bat; call UBT directly.
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

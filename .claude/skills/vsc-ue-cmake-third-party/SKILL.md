---
name: vsc-ue-cmake-third-party
description: "MUST use when a third-party C/C++ library is built with CMake in VS Code to be wrapped by an Unreal ThirdParty module. Game and plugin modules stay on UBT (.Build.cs); CMake never replaces it."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, tools]
  content_kinds: [cpp, config]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", "CMake Tools", "third-party library", "ThirdParty module", "static library"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: CMake for third-party libraries consumed by Unreal modules

Libraries from outside Unreal often build with CMake. VS Code CMake Tools is fine for producing their binaries, but the Unreal side must consume them through an external module in `.Build.cs`.

## Inputs and tools

- Extension IDs: `ms-vscode.cmake-tools`, `twxs.cmake`, `josetr.cmake-language-support-vscode`, `cheshirekow.cmake-format`, `ms-vscode.makefile-tools`.
- Unreal side: a ThirdParty module of type External in `.Build.cs` adding include paths and libraries (see `ue-cpp-module-build-system`).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- A library (codec, physics, networking SDK) must be compiled for Win64 to be used in a plugin.

## When not to use

Unreal module structure and Build.cs (`ue-cpp-module-build-system`, `ue-plugin-dev`), DCC tool setup (`toolchain-setup`).

## Workflow

1. Record the library licence before building and tag it; unknown licence means do not ship.
2. Build with the same MSVC toolset and runtime (`/MD` release CRT) as the engine of the active pin; record the CMake preset and compiler version.
3. Install headers and libraries into the plugin `Source/ThirdParty/<Lib>` folder layout expected by the external module.
4. Wire the library in an External module `.Build.cs` and build the Unreal target with UBT; CMake output alone proves nothing.
5. Keep CMake build folders out of the repository.

## Verify

- UBT build log with exit code 0 that links the library; the licence tag recorded.
- CMake preset and compiler version written next to the library.

## Gotchas

- CRT mismatch (`/MT` vs `/MD`) causes link errors or heap corruption.
- Debug libraries linked into Development builds break at runtime.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue-cpp-module-build-system`
- `ue-plugin-dev`
- `vsc-ue-clangd-intellisense`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a third-party library is built with CMake for use in an Unreal module. Do NOT use it for: Unreal module structure and Build.cs (`ue-cpp-module-build-system`, `ue-plugin-dev`), DCC tool setup (`toolchain-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record the library licence.
3. Build with the engine-matching toolset and CRT.
4. Install into the ThirdParty layout.
5. Wire an External module and build with UBT.
6. Keep build folders out of git.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER build Unreal game or plugin modules with CMake.
- NEVER ship a library with an unknown licence.
- NEVER commit CMake build folders.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the CMake preset/compiler record, the licence tag, and the UBT link log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Licence tagged
- [ ] Toolset and CRT match
- [ ] ThirdParty layout
- [ ] External module wired
- [ ] UBT link log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: match the MSVC version the 5.7.4 engine was built with; check the engine build log or `Engine/Config/Windows/Windows_SDK.json`.
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

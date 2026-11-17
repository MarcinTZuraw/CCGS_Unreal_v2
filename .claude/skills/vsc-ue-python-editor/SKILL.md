---
name: vsc-ue-python-editor
description: "MUST use when VS Code edits or debugs Unreal Editor Python: engine-bundled interpreter, Developer Mode stub (Intermediate/PythonStub/unreal.py) for Pylance, remote execution and debugpy attach."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, technical-director, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [tools]
  content_kinds: [python, config]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", "Pylance", "debugpy", "unreal.py stub", "PythonStub", "Developer Mode", "remote execution"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: Python for the Unreal Editor (interpreter, unreal stub, debugging)

Unreal runs Python inside the editor process. VS Code needs the matching interpreter for linting, the generated `unreal` stub for completion, and either remote execution or a debugpy attach to run and debug scripts.

## Inputs and tools

- Extension IDs: `ms-python.python`, `ms-python.vscode-pylance`, `ms-python.debugpy`, `ms-python.vscode-python-envs`, `nilssoderman.ue-python`.
- Python Script Plugin settings (`UPythonScriptPluginSettings`, both pins): `bDeveloperMode` (writes the stub under `Intermediate/PythonStub`), `bRemoteExecution` and `RemoteExecutionMulticastGroupEndpoint`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- Editor automation scripts are written or debugged in VS Code.

## When not to use

the Unreal Python API itself (`ue-pie-python`), headless test running (`ue-headless-tests`).

## Workflow

1. Point VS Code at the engine-bundled interpreter of the active pin (under `Engine/Binaries/ThirdParty/Python3/Win64`) for linting.
2. Enable Developer Mode in the Python plugin settings once, start the editor so it writes `Intermediate/PythonStub/unreal.py`, and add that folder to Pylance extra paths; keep it out of git.
3. To run scripts from VS Code, enable remote execution only on localhost and stop it after use; never expose the multicast endpoint beyond the machine.
4. To debug, start debugpy listening on localhost from an editor script and attach from VS Code.
5. Regenerate the stub after switching pins or enabling plugins.

## Verify

- Pylance resolves `import unreal` from the stub of the active pin.
- A breakpoint hit in a script run inside the editor (log or screenshot).

## Gotchas

- A stub from the other pin shows wrong APIs.
- Remote execution left on exposes command execution on the network segment.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue-pie-python`
- `ue-headless-tests`
- `vsc-ue-attach-debugger`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Unreal Editor Python is edited or debugged in VS Code. Do NOT use it for: the Unreal Python API itself (`ue-pie-python`), headless test running (`ue-headless-tests`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Select the engine-bundled interpreter.
3. Generate the unreal stub via Developer Mode and add it to Pylance paths.
4. Use remote execution on localhost only.
5. Attach debugpy on localhost.
6. Regenerate stub after pin/plugin changes.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit the generated `unreal.py` stub.
- NEVER leave remote execution enabled or bound beyond localhost.
- NEVER treat Pylance completion as proof an API exists on the pin; check the stub of that pin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: interpreter path, stub path for the active pin, and a debug session log or screenshot.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Interpreter matches pin
- [ ] Stub generated and ignored by git
- [ ] Remote execution localhost-only
- [ ] Debugger attach verified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Developer Mode is off by default; without it there is no stub.
- 5.8.4: same behaviour as 5.7.4 for the UBT flags used here; re-generate project files after switching pins.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

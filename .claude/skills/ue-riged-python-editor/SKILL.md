---
name: ue-riged-python-editor
description: "MUST use when editor or commandlet Python is executed and proven with a CCGS_RIGED PYTHON line (-ExecutePythonScript=, -run=PythonScript). Complements ue-pie-python and vsc-ue-python-editor. Plugin Beta, off by default."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / editor (official PythonScriptPlugin execute flags and IPythonScriptPlugin). Complements `ue-pie-python` (Play In Editor from Python only) and work-branch `vsc-ue-python-editor` (VS Code / Pylance — do not duplicate).

# Official Python editor scripting

The official plugin is `PythonScriptPlugin` (`Engine/Plugins/Experimental/PythonScriptPlugin`, both pins): `FriendlyName` "Python Editor Script Plugin", `EnabledByDefault: false`, `IsBetaVersion: true`. It is **Beta and not enabled by default**, not absent. The Experimental folder name does not override `IsBetaVersion`.

Public interface: `IPythonScriptPlugin` in `Public/IPythonScriptPlugin.h`. Do not require `UPythonScriptLibrary` as a public include; that type lives under a Private header.

Exact command-line spellings (both pins):

- Editor: `-ExecutePythonScript=` (`TEXT("-ExecutePythonScript=")` in `EditorPythonExecuter.cpp`). The error text states it cannot be used outside the editor, and cannot be used by a commandlet (`Use -run=PythonScript instead?`).
- Commandlet: `-run=PythonScript` invoking `UPythonScriptCommandlet`. The script argument is `-Script=` (`TEXT("-Script=")` in `PythonScriptCommandlet.cpp`). An empty `-Script` returns an error. The commandlet sets `EPythonCommandFlags::Unattended`.
- Enable/disable: `-DisablePython`, `-EnablePython`, `-ForceEnablePython` (`FParse::Param` in `PythonScriptPlugin.cpp`). Optional `-ScriptErrorsAreFatal`.

Do not invent `-run=pythonscript` as a second official name; quote `-run=PythonScript`. Do not invent `-script` as a different flag from `-Script=`. This skill does not start PIE (`ue-pie-python`) and does not configure VS Code or Pylance.

On 5.7.4, if the editor is used with `-ExecutePythonScript=`, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_RIGED PYTHON pin=<5.7.4|5.8.4> plugin=PythonScriptPlugin beta=1 mode=<editor|commandlet> executed=<0|1>`

FAIL if the line is missing, if `-ExecutePythonScript=` was used as a commandlet, if `-run=PythonScript` was missing `-Script=`, if flags were misspelt, if a VS Code or PIE workflow was used as this proof, or if `executed` is 0 when a run was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run official Python for <SCRIPT>: in the editor use -ExecutePythonScript=<SCRIPT>; as a commandlet use -run=PythonScript -Script=<SCRIPT>. Enable the Beta PythonScriptPlugin if needed. Do not use VS Code or PIE as this proof. On 5.7.4 pass -RenderOffScreen. Emit CCGS_RIGED PYTHON and FAIL if flags are used in the wrong mode.`
2. `Leave PIE begin/end play to ue-pie-python. Leave VS Code interpreter and Pylance stubs to vsc-ue-python-editor. Leave Control Rig Python factories to ue-control-rig-authoring.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official editor or commandlet Python must be executed and emit `CCGS_RIGED PYTHON`. Do NOT use it for: Play In Editor scripting (`ue-pie-python`), VS Code / Pylance (`vsc-ue-python-editor`), or Control Rig Python authoring (`ue-control-rig-authoring`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: editor vs commandlet mode, the script path, and whether the Beta plugin must be enabled.
3. Confirm flags on this pin: `-ExecutePythonScript=` for the editor, `-run=PythonScript` plus `-Script=` for the commandlet, and `-DisablePython` / `-EnablePython` / `-ForceEnablePython`. The plugin is Beta, not absent. Do not require Private `UPythonScriptLibrary`.
4. After a lock and "May I write this to [paths]?", run only the approved script. On 5.7.4 pass `-RenderOffScreen` to the editor and never `-nullrhi`.
5. Capture `CCGS_RIGED PYTHON`. FAIL if the editor flag was used on a commandlet or `-Script=` was omitted.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `-run=pythonscript` as a distinct official name; the registered commandlet is `-run=PythonScript`.
- NEVER omit `-Script=` on `UPythonScriptCommandlet`, and never use `-ExecutePythonScript=` as a commandlet.
- NEVER use this skill as a VS Code or PIE proof.
- NEVER require the Private `UPythonScriptLibrary` header as a public API.

### 4. Definition of Done (evidence required)

- Required evidence: the exact command line (registered flag spellings), plugin beta/enable state, exit or log, and a `CCGS_RIGED PYTHON pin=... plugin=PythonScriptPlugin beta=1 mode=<editor|commandlet> executed=<0|1>` line.
- FAIL if the line is missing, flags were misspelt or used in the wrong mode, a VS Code or PIE workflow was used as this proof, or `executed` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Editor uses `-ExecutePythonScript=`; commandlet uses `-run=PythonScript -Script=`
- [ ] Plugin labelled Beta / not enabled by default
- [ ] No VS Code or PIE substitute
- [ ] Private `UPythonScriptLibrary` was not required

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PythonScriptPlugin is present as Beta and disabled by default. The flags and `UPythonScriptCommandlet` / `IPythonScriptPlugin` are present. A live Python run was not executed in this staging pass. |
| 5.8.4 | The same plugin status, flags and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `-ExecutePythonScript=` is editor-only; commandlets must use `-run=PythonScript` and `-Script=`.
- The plugin folder is Experimental but the descriptor marks it Beta (`IsBetaVersion: true`).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`
- `Engine/Plugins/Experimental/PythonScriptPlugin/Source/PythonScriptPlugin/Public/IPythonScriptPlugin.h`
- `.../Private/EditorUtilities/EditorPythonExecuter.cpp` (`-ExecutePythonScript=`)
- `.../Private/PythonScriptCommandlet.cpp` (`-Script=`)
- `.../Private/PythonScriptPlugin.cpp` (`-DisablePython`, `-EnablePython`, `-ForceEnablePython`)
<!-- skill-contract:end -->

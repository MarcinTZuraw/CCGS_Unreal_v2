---
name: ue-content-ingest
description: "Content ingest: Interchange import plus Python/EditorScripting through tools/ue_run.py. Use when bringing SourceArt/KEEP into Content on UE 5.7.4/5.8.4."
owners: [technical-artist, tools-programmer, art-director]
argument-hint: "[plan|execute|audit]"
user-invocable: false
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Bash(python tools/ue_engine_path.py *), Bash(py tools/ue_engine_path.py *), Bash(python tools/ask.py *), Bash(py tools/ask.py *)
model: sonnet
---

# ue-content-ingest

**Responsible agents:** `technical-artist`, `tools-programmer`, `art-director`.
Unreal-only AAA workflow pack. Pins: **5.7.4** and **5.8.4**. Runner: `python tools/ue_run.py` (new, build, python, test, package, launch, shot). Editor bridge: on 5.8.4 the built-in MCP server ([docs/UNREAL-MCP-58.md](../../../docs/UNREAL-MCP-58.md)); on 5.7.4 headless editor Python through `tools/ue_run.py python`; UnrealClaude is optional (auto-approve stays false).

## Availability per engine pin

| Pin | Status |
|---|---|
| 5.7.4 | Interchange + Python/EditorScripting present. Batch: `python tools/ue_run.py python --script <file>` (UnrealEditor-Cmd, -RenderOffScreen -muteaudio); UnrealClaude only for interactive consent. |
| 5.8.4 | Use `/ue-interchange-58` for 5.8-specific paths. |

## Required plugins (allowlist gate)

The allowlist is the `engine_plugins` list for the active pin in `project.yaml` (`ue_5_7_4` / `ue_5_8_4`).

- `Interchange`
- `InterchangeEditor`
- `InterchangeAssets`
- `PythonScriptPlugin`
- `EditorScriptingUtilities`

If `project.yaml` `engine_plugins` has no list for the active pin, propose this pack's plugins to the owner: `python tools/ask.py ask --section engine_plugins --question "Enable <plugins> for <pin>?" --by <agent> --why "<pack> needs them"`. After the owner approves, write the list to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then continue. Until then produce the plan and gaps only; never enable a plugin or invent Content without that approval.

## Deep skills (consult, do not duplicate)

- `ue-import-interchange`
- `ue-interchange-58`
- `ue-asset-pipeline`
- `ue-editor-bridge-574`
- `ue-pie-python`

## Before you start

1. Read `docs/engine-reference/unreal/VERSION.md` and the `engine_plugins` list for the pin in `project.yaml`.
2. `python tools/ue_engine_path.py` → must be CONSISTENT.
3. Lock edit paths: `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
4. Missing design facts → `python tools/ask.py` / `/gap-fill`. Never invent.

## Steps

1. Pin + allowlist. SourceArt/KEEP first — never invent meshes/textures.
2. Import plan via `/ue-import-interchange` (or `/ue-interchange-58` on 5.8).
3. Batch: headless `-ExecutePythonScript` with `-unattended`; not MCP for mass import.
4. Interactive editor ops: on 5.8.4 the built-in MCP server (`python tools/ue_run.py mcp`), on 5.7.4 `python tools/ue_run.py python --script <file>`; UnrealClaude only with consent, auto-approve stays false.
5. Validate skeleton/material conflicts; FAIL on silent reimport conflicts.

## Output

Ingest plan (paths, formats, commandlets) + verdict.

## Next step

Hand the verdict to the reviewer in `hierarchy.json`. For packaging claims use `/ue-build-package`.

## AAA quality gate (Unreal-only)

- Pins: Unreal Engine **5.7.4** and **5.8.4** only (`project.yaml` `engine.version`).
- No multi-engine fallbacks. Owners and reviewers come from `production/team/hierarchy.json`.
- UnrealClaude script auto-approve stays **false**; editor actions require consent.
- Evidence required for done: files, logs, or `python tools/step.py ok` proof.
- Performance: respect budgets in `docs/standards/performance-budgets.md` when claiming PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when importing or staging content via Interchange, Editor Scripting, or Python into Content.

### 2. Mandatory steps (in order)

1. Resolve the pin; stop unless CONSISTENT.
2. Require toolchain for the DCC category when Blender/FBX prep is needed.
3. Run imports only as terminal UnrealEditor-Cmd processes per `/ue-import-interchange` rules — never via MCP inventively.
4. Tag each asset with licence/source; refuse cooked-pak mounts as core Content.
5. Produce import command, exit code, and per-asset tag evidence.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER import through MCP as the primary path.
- NEVER mount cooked packs as project core.
- NEVER skip licence/source tags.

### 4. Definition of Done (evidence required)

- Required evidence: exact command line, exit code, log path, and per-asset licence/source tags; FAIL if any tag missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Cmd import used
- [ ] Exit code recorded
- [ ] Licence tags present
- [ ] No cooked core mount

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Interchange + PythonScriptPlugin per allowlist; Cmd executor required. |
| 5.8.4 | Prefer `/ue-interchange-58` notes for USD/uFBX deltas. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: silent reimport without log capture.
- 5.8.4: assuming uFBX defaults match 5.7 without reading 5.8 notes.

### 8. Sources

- CCGS-authored skill (this repository)
- `project.yaml` (`engine_plugins`)
- `tools/ue_run.py`
- `docs/engine-reference/unreal/VERSION.md`
- `tools/ue_engine_path.py`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/?application_version=5.8
<!-- skill-contract:end -->


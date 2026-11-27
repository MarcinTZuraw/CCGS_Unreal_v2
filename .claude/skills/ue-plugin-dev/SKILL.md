---
name: ue-plugin-dev
description: "Create and maintain Unreal plugins and modules - .uplugin descriptor, Build.cs dependencies, runtime/editor module split, loading phases, packaging with BuildPlugin, allowlist rules. MUST use when UE plugins are developed."
owners: [tools-programmer, engine-programmer]
argument-hint: "[plugin-name] [new|audit|package]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *)
model: sonnet
---

# ue-plugin-dev

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `tools-programmer`, `engine-programmer`, `unreal-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Plugins" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)). 3 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Plugins" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)). 3 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Allowlist gate.** Enabling or adding a plugin requires it to be on the project's plugin allowlist (`docs/engine-reference/unreal/PLUGINS.md`). Not listed -> stop and ask `technical-director`.
2. **Layout.** `Plugins/<Name>/<Name>.uplugin`, `Source/<Name>Runtime/` (+ `<Name>Editor/` for editor-only code), `Content/` only if `CanContainContent` is true (new content needs the project's asset-policy approval), `Resources/` icon.
3. **Descriptor.** `FileVersion`, `Version`, `VersionName`, `FriendlyName`, `Modules[]` with `Type` (`Runtime`, `Editor`, `Developer`) and `LoadingPhase` (`Default` unless early registration is required), `Plugins[]` dependencies, `EnabledByDefault` false for optional tooling, `SupportedTargetPlatforms`.
4. **Modules.** Public headers under `Public/`, implementation under `Private/`; `Build.cs`: `PublicDependencyModuleNames` only for types exposed in public headers, else Private; editor code never referenced from runtime modules (`Type: Editor`, not `#if WITH_EDITOR` sprinkled through runtime code); `IMPLEMENT_MODULE` + `StartupModule`/`ShutdownModule` pair symmetrical (unregister what you register).
5. **Build and test.** Compile via `/ue-build-package`; package with `RunUAT.bat BuildPlugin -Plugin="<path>.uplugin" -Package="<out>" -TargetPlatforms=Win64` (verify flags with `-help`); add tests per `/ue-automation-tests`.
6. **Docs.** `README.md` in the plugin: purpose, dependencies, owner agent, how to enable. Journal and handoff any ownership change.

## Output
File list to create/change (ask before writing), dependency table, verdict.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-build-package`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UE plugins are developed.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Allowlist gate. Enabling or adding a plugin requires it to be on the project's plugin allowlist (`docs/engine-reference/unreal/PLUGINS.md`). Not ...
3. Layout. `Plugins/<Name>/<Name>.uplugin`, `Source/<Name>Runtime/` (+ `<Name>Editor/` for editor-only code), `Content/` only if `CanContainContent` is ...
4. Descriptor. `FileVersion`, `Version`, `VersionName`, `FriendlyName`, `Modules[]` with `Type` (`Runtime`, `Editor`, `Developer`) and `LoadingPhase` ...
5. Modules. Public headers under `Public/`, implementation under `Private/`; `Build.cs`: `PublicDependencyModuleNames` only for types exposed in public ...
6. Build and test. Compile via `/ue-build-package`; package with `RunUAT.bat BuildPlugin -Plugin="<path>.uplugin" -Package="<out>" ...
7. Docs. `README.md` in the plugin: purpose, dependencies, owner agent, how to enable. Journal and handoff any ownership change.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER create a plugin without clear module types and loading phases.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 with the plugin enabled and the `.uplugin` diff.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Module types and loading phases are correct
- [ ] Dependencies are declared
- [ ] The plugin builds on the active pin

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Plugins" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)). 3 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Plugins" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)). 3 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/PLUGINS.md`
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->

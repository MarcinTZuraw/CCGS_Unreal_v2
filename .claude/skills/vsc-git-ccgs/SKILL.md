---
name: vsc-git-ccgs
description: "MUST use when the CCGS repository is browsed, reviewed or committed from VS Code Git tools (history, gitignore, PR extension). Commit rules stay unchanged; nothing is pushed without the project owner's explicit approval."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, release-manager, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS tool skill for VS Code with UE 5.7.4 and 5.8.4; written from scratch, extension IDs only"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [devops]
  content_kinds: [config, docs]
  engine_574: "tool skill; UBT facts checked on 5.7.4"
  engine_584: "tool skill; UBT facts checked on 5.8.4"
  trigger_keywords: ["VS Code", "git", "git history", "gitignore", "pull request", "CCGS repository"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS tool skill (`wlasny_PP`), written from scratch on 2026-11-17 for VS Code with UE 5.7.4 and 5.8.4. Extensions are named by Marketplace ID only; no extension code, snippet, setting text or documentation was copied. Engine-side facts were checked in the UnrealBuildTool and engine sources of both installed engines.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VS Code: Git tools on the CCGS repository (history, ignore, review) without changing policy

VS Code Git extensions make history and review easier, but they must follow the repository rules: CCGS hooks run, authors stay impersonal, and pushing needs explicit approval.

## Inputs and tools

- Extension IDs: `donjayamanne.githistory`, `donjayamanne.git-extension-pack`, `codezombiech.gitignore`, `github.vscode-pull-request-github`; `eamodio.gitlens` is optional (GitKraken licence terms).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| UE 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

## When to use

- History is inspected, a commit is prepared, or a PR is reviewed from VS Code.

## When not to use

source control inside Unreal (`ue-source-control`), release process (`release-checklist`).

## Workflow

1. Commit only through the normal hooks; never enable "skip hooks" or `--no-verify` options in the UI.
2. Keep commit authors impersonal per the repository lint.
3. Add ignore patterns through `.gitignore` reviews; never ignore files the tests expect.
4. Do not push, force-push or open PRs from VS Code without the project owner's explicit approval.
5. Review diffs for absolute paths and personal names before committing.

## Verify

- Commit log shows hook output and impersonal author; no push events.

## Gotchas

- Some extensions enable auto-fetch or auto-push settings.
- Gitignore templates may ignore CCGS test fixtures.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)

## Related skills

- `ue-source-control`
- `vsc-markdown-docs`
- `vsc-ccgs-recommended-extensions`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the CCGS repository is used through VS Code Git tools. Do NOT use it for: source control inside Unreal (`ue-source-control`), release process (`release-checklist`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Commit through hooks only.
3. Impersonal authors.
4. Reviewed ignore changes.
5. No push without approval.
6. Diff review for paths and names.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable, UBT flag or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the UnrealBuildTool or engine source path, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER push or force-push without explicit approval.
- NEVER bypass hooks.
- NEVER commit personal names or absolute paths.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the commit with hook output and a note that nothing was pushed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Hooks ran
- [ ] Impersonal author
- [ ] Ignore reviewed
- [ ] No push
- [ ] Diff checked

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Checked in 5.7.4 UnrealBuildTool sources (2026-11-17): `-VSCode` project-file format, `GenerateClangDatabase` mode (`-OutputDir=`, `-OutputFilename=`, `-Include=`, `-Exclude=`), VS Code generator writing `.vscode/c_cpp_properties.json` and `compileCommands_<Project>.json` unless `-NoCompileCommands`. Launcher installs ship `Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe` but no `GenerateProjectFiles.bat`. |
| 5.8.4 | Checked in 5.8.4 UnrealBuildTool sources (2026-11-17): the same `-VSCode` format, the same `GenerateClangDatabase` options and the same VS Code generator outputs as 5.7.4; launcher install also without `GenerateProjectFiles.bat`. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: not engine-dependent.
- 5.8.4: not engine-dependent.

### 8. Sources

- Own CCGS tool skill, provenance `wlasny_PP`; not derived from any extension or plugin text. UBT facts: `Engine/Source/Programs/UnrealBuildTool/Modes/GenerateProjectFilesMode.cs` (`-VSCode`), `Modes/GenerateClangDatabase.cs`, `ProjectFiles/VisualStudioCode/VSCodeProjectFileGenerator.cs` on both pins.
- [Setting Up VS Code for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.7)
- [Setting Up VS Code for Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

---
name: ue-plugin-dev
description: "Create and maintain Unreal plugins and modules - .uplugin descriptor, Build.cs dependencies, runtime/editor module split, loading phases, packaging with BuildPlugin, allowlist rules."
owners: [tools-programmer, engine-programmer]
argument-hint: "[plugin-name] [new|audit|package]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-plugin-dev

**Responsible agents:** `tools-programmer`, `engine-programmer`, `unreal-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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

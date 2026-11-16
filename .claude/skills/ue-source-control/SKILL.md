---
name: ue-source-control
description: "Unreal source control setup and audit for Git + LFS and Perforce - ignore files, LFS patterns, exclusive checkout of binary assets, OFPA workflow, safe daily routines. MUST use when UE source control (Perforce/Git, file locking) is set up or used."
owners: [devops-engineer, lead-programmer]
argument-hint: "[git|perforce] [audit|setup]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Write, Edit
model: sonnet
---

# ue-source-control

**Responsible agents:** `devops-engineer`, `release-manager`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Source Control" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/source-control-in-unreal-engine?application_version=5.7)). `GitSourceControl` (Beta) and `PerforceSourceControl` plugins present, enabled by default. 2 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Source Control" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/source-control-in-unreal-engine?application_version=5.8)). Same plugins and defaults as 5.7.4. 2 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Detect.** `.git` present -> Git; `.p4config`/`.p4ignore` -> Perforce; both absent -> `NOT ASSESSED - no VCS`.
2. **Git audit.**
   - `.gitignore` excludes `Binaries/`, `DerivedDataCache/`, `Intermediate/`, `Saved/`, IDE folders and generated solution files, but not `Config/`, `Content/`, `Source/`, `Plugins/*/Source`.
   - `.gitattributes` routes binary assets to LFS (`*.uasset`, `*.umap`, `*.upk`, large media: `*.fbx`, `*.wav`, `*.png`, `*.tga`, `*.exr`, `*.mp4`) with `filter=lfs diff=lfs merge=lfs -text`, and marks binaries `lockable` where file locking is wanted; text assets (`*.ini`, `*.uplugin`, `*.uproject`, `*.cpp`, `*.h`) stay normal with `eol` rules. Check `git lfs ls-files` and `git lfs locks` read-only.
   - Binary assets cannot be merged: exclusive ownership per asset is mandatory. Use LFS locks (`git lfs lock`) for `.uasset/.umap`, in addition to the agent lock registry (`tools/locks.py`), which protects text files and records who intends to edit what. OFPA map actors (`__ExternalActors__`) need the same treatment (`/ue-world-partition`).
   - Set `git config lfs.<remote-url>.locksverify true`: without it a push only WARNS when the lock server is unreachable (git-lfs docs; https://unrealdirective.com/resources/production-tools/git-lfs/). Lockable files become read-only until you own the lock. Unreal's built-in Git provider cannot lock files; editor-level locking needs the community UEGitPlugin (whose LFS username must match the server username) - mention it, do not install it (no plugins outside the allowlist).
3. **Perforce audit.** Typemap marks `.uasset/.umap` as `binary+l` (exclusive checkout; Epic's example typemap also lists `.upk`, `.udk`, `.ubulk`), `.p4ignore` mirrors the ignore list, the editor's source-control provider is configured, streams/workspaces documented. Read-only `p4` queries only.
4. **Daily routine** (put into the answer for `/day-start`/`/day-end`): sync/pull -> lock -> edit -> save -> submit/commit small -> release lock. Never rewrite shared history, never force-push (denied by `.claude/settings.json`).
5. **Proposals.** Missing or wrong patterns are proposed as a diff to `.gitattributes`/`.gitignore`/typemap; apply only after "May I write this to [path]?". Do not run `git lfs migrate` or history-changing commands without explicit approval.

## Output
Findings table, proposed diffs, verdict. Handoff to `devops-engineer`.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-build-package`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UE source control (Perforce/Git, file locking) is set up or used.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Detect. `.git` present -> Git; `.p4config`/`.p4ignore` -> Perforce; both absent -> `NOT ASSESSED - no VCS`.
3. Git audit.
4. Perforce audit. Typemap marks `.uasset/.umap` as `binary+l` (exclusive checkout; Epic's example typemap also lists `.upk`, `.udk`, `.ubulk`), ...
5. Daily routine (put into the answer for `/day-start`/`/day-end`): sync/pull -> lock -> edit -> save -> submit/commit small -> release lock. Never ...
6. Proposals. Missing or wrong patterns are proposed as a diff to `.gitattributes`/`.gitignore`/typemap; apply only after "May I write this to [path]?". ...
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit binary UE assets without locking them.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `git status` clean after the change, `git lfs ls-files` (or the provider equivalent) listing binary assets, and the lock list from `python tools/locks.py`.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Binary assets are lockable
- [ ] Ignore rules exclude derived data
- [ ] Checkout workflow is documented

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Source Control" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/source-control-in-unreal-engine?application_version=5.7)). `GitSourceControl` (Beta) and `PerforceSourceControl` plugins present, enabled by default. 2 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Source Control" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/source-control-in-unreal-engine?application_version=5.8)). Same plugins and defaults as 5.7.4. 2 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/source-control-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/source-control-in-unreal-engine?application_version=5.8
- https://unrealdirective.com/resources/production-tools/git-lfs/
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/locks.py`
- Repository: `tools/team.py`
<!-- skill-contract:end -->

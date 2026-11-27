---
name: ue-cpp-conventions
description: "Unreal C++ conventions audit and authoring guide - prefixes, UPROPERTY/GC rules, TObjectPtr, constructors vs BeginPlay, includes (IWYU), logging, asserts. MUST use when UE C++ code style, naming and module conventions are applied or reviewed."
owners: [lead-programmer, gameplay-programmer, engine-programmer]
argument-hint: "[file-or-directory] [review|write]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *)
model: sonnet
---

# ue-cpp-conventions

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

> **Knowledge reference (merged 2026-11-16):** the nested CCGS line shipped a non-invocable knowledge skill with this same name. Its full text, including its source and licence header, is kept unchanged in `references/knowledge.md` in this folder. Read it as background; this SKILL.md stays the procedure.

**Responsible agents:** `unreal-specialist`, `lead-programmer`, `gameplay-programmer`, `engine-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Epic C++ Coding Standard" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/epic-cplusplus-coding-standard-for-unreal-engine?application_version=5.7)). 14 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_LOGF` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Epic C++ Coding Standard" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/epic-cplusplus-coding-standard-for-unreal-engine?application_version=5.8)). 14 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Scope.** Resolve the code root (`Source/<Module>/`, see `.claude/docs/code-root-resolution.md`). List the headers and sources in scope with Glob.
2. **Reflection and GC (FAIL-level if violated).**
   - Every `UObject*` member that must stay alive is a `UPROPERTY()`; in headers prefer `TObjectPtr<T>` for `UPROPERTY` members; non-owning references use `TWeakObjectPtr<T>`; asset references that must not load eagerly use `TSoftObjectPtr<T>` / `TSoftClassPtr<T>`.
   - UObjects are created with `NewObject<T>` / `CreateDefaultSubobject<T>` (constructor only), never `new`/`delete`. Non-UObject classes that hold UObjects use `FGCObject::AddReferencedObjects`.
   - `GENERATED_BODY()` present; `<File>.generated.h` is the last include of the header; the module API macro (`MYMODULE_API`) is on classes used from other modules.
3. **Lifecycle.** The constructor only sets defaults and creates subobjects (no world access, no `GetWorld()`, no spawning). Gameplay start-up belongs in `BeginPlay`/`PostInitializeComponents`; teardown in `EndPlay` (unbind delegates, clear timers). `PrimaryActorTick.bCanEverTick = false` unless a tick is justified in a comment; prefer timers, delegates or subsystems.
4. **Naming (Epic coding standard).** `U` UObject, `A` AActor, `F` struct/plain class, `E` enum, `I` interface, `T` template, `S` Slate widget; booleans start with `b`; PascalCase for types, functions, members; one class per file named after the class; `Public/` vs `Private/` split respected.
5. **Includes and build.** Forward-declare in headers, include in `.cpp` (include-what-you-use; `IWYUSupport` in `Build.cs` when the project enables it). Modules used are listed in `PublicDependencyModuleNames` (headers expose them) or `PrivateDependencyModuleNames`.
6. **Robustness.** `check()` only for unrecoverable invariants; `ensure()`/`ensureMsgf()` for recoverable ones; `verify()` when the expression has side effects; null-check `UObject*` with `IsValid()`. Logging via a project category (`DECLARE_LOG_CATEGORY_EXTERN` / `DEFINE_LOG_CATEGORY`), never bare `UE_LOG(LogTemp, ...)` in committed code. Text shown to players is `FText`, identifiers `FName`, scratch strings `FString`.
7. **Replication/Blueprint hand-off.** Anything the designers touch follows `/ue-bp-cpp-boundary`; anything networked follows `/ue-replication-audit`.
8. **Build check (optional, needs the installed editor).** If `UE_ROOT` or the engine path in `project.yaml` resolves, run the UBT build from `/ue-build-package` in the background; otherwise report `NOT ASSESSED - no engine install found`.

## Output
Findings table: severity, `file:line`, rule, fix. Verdict as above. In `write` mode, show the proposed class layout and ask "May I write this to [path]?" before creating files (collaboration protocol).

## Renames
Renaming a reflected class, property or function breaks saved assets: add a Core Redirect (`[CoreRedirects]` in `Config/DefaultEngine.ini`: `+ClassRedirects=`, `+PropertyRedirects=`, `+FunctionRedirects=`) in the same change. Source: Epic docs summarised at https://indexagentica.com/skills/unreal-engine-dev/ (secondary, not verified in the install).

## Next step
Recommended next: `/code-review`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- 5.8 adds `UE_LOGF` (UTF-8 format strings); `UE_LOG` is still valid on both lines and is the form that compiles on 5.7 - do not convert code that must build on 5.7.
- 5.8 offers `#if UE_PLATFORM_*` next to `#if PLATFORM_*`; only `PLATFORM_*` exists on 5.7.
- 5.8 removed several non-reflected `UE_DEPRECATED` APIs from 5.3-5.6: treat deprecation warnings on 5.7 as errors-to-be on 5.8.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UE C++ code style, naming and module conventions are applied or reviewed.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Scope. Resolve the code root (`Source/<Module>/`, see `.claude/docs/code-root-resolution.md`). List the headers and sources in scope with Glob.
3. Reflection and GC (FAIL-level if violated).
4. Lifecycle. The constructor only sets defaults and creates subobjects (no world access, no `GetWorld()`, no spawning). Gameplay start-up belongs in ...
5. Naming (Epic coding standard). `U` UObject, `A` AActor, `F` struct/plain class, `E` enum, `I` interface, `T` template, `S` Slate widget; booleans ...
6. Includes and build. Forward-declare in headers, include in `.cpp` (include-what-you-use; `IWYUSupport` in `Build.cs` when the project enables it). ...
7. Robustness. `check()` only for unrecoverable invariants; `ensure()`/`ensureMsgf()` for recoverable ones; `verify()` when the expression has side ...
8. Replication/Blueprint hand-off. Anything the designers touch follows `/ue-bp-cpp-boundary`; anything networked follows `/ue-replication-audit`.
9. Build check (optional, needs the installed editor). If `UE_ROOT` or the engine path in `project.yaml` resolves, run the UBT build from ...
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mix naming conventions inside a module.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 with zero new warnings and a review grep listing every new UCLASS/UPROPERTY against the convention list.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Prefixes (U, A, F, I, E, T) are correct
- [ ] Headers include what they use
- [ ] Logging categories exist per module

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Epic C++ Coding Standard" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/epic-cplusplus-coding-standard-for-unreal-engine?application_version=5.7)). 14 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_LOGF` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Epic C++ Coding Standard" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/epic-cplusplus-coding-standard-for-unreal-engine?application_version=5.8)). 14 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `UE_LOGF` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-cpp-conventions` before relying on them.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/epic-cplusplus-coding-standard-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/epic-cplusplus-coding-standard-for-unreal-engine?application_version=5.8
- https://indexagentica.com/skills/unreal-engine-dev/
- Repository: `docs/engine-reference/unreal/VERSION.md`
<!-- skill-contract:end -->

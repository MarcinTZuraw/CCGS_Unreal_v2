---
name: ue-logging-and-assertions
description: "Unreal logging (UE_LOG, UE_LOGFMT, custom categories, verbosity, -LogCmds) and asserts (check, verify, ensure families). Use when adding diagnostics, invariants or error reporting to Unreal C++."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, lead-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Logging and assertions

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Logging and Asserts pages have the same text as 5.8. `UE_LOGFMT` (introduced in 5.2 per Epic) present in the 5.7.4 tree. |
| UE 5.8.4 | Same documentation; `UE_LOGFMT` present in the 5.8.4 tree. |

## When to use

- New C++ module or system: define its log category.
- Invariants that must never break (check), must still evaluate in shipping (verify), or should report without crashing (ensure).

## When not to use

Gameplay messages for players (UI), or performance measurement (use `ue-insights-profile`).

## Workflow

1. Define a category per module: `DECLARE_LOG_CATEGORY_EXTERN(<Category>, <Verbosity>, All);` in a header and `DEFINE_LOG_CATEGORY(<Category>);` in one .cpp (Epic pattern). Do not ship new code on `LogTemp`.
2. Log with `UE_LOG(Category, Verbosity, TEXT("..."), ...)` (printf-style; `FString` needs `*`), or structured `UE_LOGFMT` with positional or named parameters, never both styles in one call; include `Logging/StructuredLog.h`.
3. Choose verbosity by audience: Error fails commandlets, Warning is collected by editor and commandlets, Display prints to console, Log only to file, Verbose/VeryVerbose need enabling; Fatal crashes even if logging is disabled.
4. Change verbosity at run time with `-LogCmds="<Category> Verbose"` on the command line or `log <Category> verbose` in the console.
5. Asserts: `check`/`checkf` halt in Debug and Development only (Slow variants Debug only; `USE_CHECKS_IN_SHIPPING=1` enables them in Test and Shipping); `verify` evaluates its expression even where checks are disabled; `ensure`/`ensureMsgf` report to the crash reporter on first failure and continue, `ensureAlways` on every failure. `checkNoEntry`, `checkNoReentry`, `checkNoRecursion` and `unimplemented` guard code paths.
6. Never put side effects inside `check` (it is compiled out); use `verify` when the expression must run.

## Verify

- The category appears in `Saved/Logs` output for the PIE or test run; a forced ensure appears once in the log during an automation test.

## Gotchas

- Logs are written to `Saved/Logs`; review Warnings and Errors there before claiming a clean run.
- Error-level logs fail commandlets: a cook or automation commandlet with Error lines is a FAIL.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Logging (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/logging-in-unreal-engine?application_version=5.8)
- [Logging (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/logging-in-unreal-engine?application_version=5.7)
- [Asserts (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/asserts-in-unreal-engine?application_version=5.8)
- [Asserts (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/asserts-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-automation-tests`
- `ue-cpp-conventions`
- `ue-subsystems`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Unreal C++ needs diagnostics, invariants or error reporting. Do NOT use it for: Gameplay messages for players (UI), or performance measurement (use `ue-insights-profile`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define a category per module: `DECLARE_LOG_CATEGORY_EXTERN(<Category>, <Verbosity>, All);` in a header and `DEFINE_LOG_CATEGORY(<Category>);` in one ...
3. Log with `UE_LOG(Category, Verbosity, TEXT("..."), ...)` (printf-style; `FString` needs `*`), or structured `UE_LOGFMT` with positional or named ...
4. Choose verbosity by audience: Error fails commandlets, Warning is collected by editor and commandlets, Display prints to console, Log only to file, ...
5. Change verbosity at run time with `-LogCmds="<Category> Verbose"` on the command line or `log <Category> verbose` in the console.
6. Asserts: `check`/`checkf` halt in Debug and Development only (Slow variants Debug only; `USE_CHECKS_IN_SHIPPING=1` enables them in Test and ...
7. Never put side effects inside `check` (it is compiled out); use `verify` when the expression must run.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put side effects inside check(); NEVER ship new code logging to LogTemp.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the log category in Saved/Logs output and an automation test run showing the expected ensure/error lines.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each module has its own log category
- [ ] Verbosity matches the audience (Error fails commandlets)
- [ ] check, verify and ensure are chosen by whether the code must run in shipping
- [ ] The category appears in `Saved/Logs` output for the PIE or test run; a forced ensure appears once in the log during an automation test.
- [ ] Logs are written to `Saved/Logs`; review Warnings and Errors there before claiming a clean run.
- [ ] Error-level logs fail commandlets: a cook or automation commandlet with Error lines is a FAIL.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Logging and Asserts pages have the same text as 5.8. `UE_LOGFMT` (introduced in 5.2 per Epic) present in the 5.7.4 tree. |
| 5.8.4 | Same documentation; `UE_LOGFMT` present in the 5.8.4 tree. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/logging-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/logging-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/asserts-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/asserts-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

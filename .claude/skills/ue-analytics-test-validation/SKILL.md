---
name: ue-analytics-test-validation
description: "MUST use when telemetry must be proven in tests: FileLogging provider in test builds, an automation or Gauntlet run that triggers known events, and a script comparing emitted events and counts with the schema."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [analytics-engineer, qa-lead, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [QA]
  content_kinds: [python, config]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["telemetry test", "FileLogging", "analytics validation", "automation", "event count"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Analytics: validating telemetry in automated tests with the FileLogging provider

Telemetry breaks silently. A test that triggers known actions and checks the file provider output catches missing or malformed events before they reach dashboards.

## Engine facts used (checked on both pins)

- `FileLogging` analytics plugin (both pins, disabled by default) writes events to a local file.
- Automation entry points: see `ue-headless-tests`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- Before a playtest or release that depends on telemetry.

## When not to use

schema design (`ue-analytics-event-schema`), headless runner setup (`ue-headless-tests`).

## Workflow

1. Configure the FileLogging provider for the test target only.
2. Write a test map or automation test that performs scripted actions with known expected events.
3. Run it headless with `-RenderOffScreen` on 5.7.4 (never `-nullrhi` there).
4. Parse the output file and compare names, attributes and counts with the schema; fail on differences.
5. Store the comparison report with the run log.

## Verify

- Comparison report with zero differences and the run log path.

## Gotchas

- Asynchronous flush may write events after the test ends; flush before quitting.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-headless-tests`
- `ue-analytics-event-schema`
- `ue-analytics-provider-setup`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when telemetry must be validated in automated tests. Do NOT use it for: schema design (`ue-analytics-event-schema`), headless runner setup (`ue-headless-tests`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. FileLogging for test target.
3. Scripted actions with expected events.
4. Headless run with the right RHI flags.
5. Compare output with schema.
6. Store report.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use a live service provider in automated tests.
- NEVER use `-nullrhi` on 5.7.4.
- NEVER pass a test with missing expected events.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the run log and comparison report on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] File provider in tests
- [ ] Expected events defined
- [ ] Headless run
- [ ] Comparison passes
- [ ] Report stored

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` crashes the 5.7.4 editor; use `-RenderOffScreen`.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

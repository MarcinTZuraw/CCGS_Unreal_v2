---
name: ue-analytics-event-schema
description: "MUST use when telemetry events are defined or changed: written schema (name, trigger, attributes with types and units, version), FAnalyticsEventAttribute usage, no PII, and a check that the game emits exactly the schema."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [analytics-engineer, live-ops-designer, game-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [production, game-design]
  content_kinds: [docs, cpp]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["event schema", "telemetry events", "FAnalyticsEventAttribute", "event naming", "schema version"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Analytics: event names, attributes and schema versions

Telemetry is only useful when every event means one thing over time. A written schema with versions keeps dashboards stable across patches.

## Engine facts used (checked on both pins)

- `FAnalyticsEventAttribute` key/value pairs passed to `IAnalyticsProvider::RecordEvent` (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A new event is requested for a KPI or a playtest question.
- An event changes meaning in a patch.

## When not to use

provider wiring (`ue-analytics-provider-setup`), KPI formulas (`ue-designops-retention-kpis`).

## Workflow

1. Write each event: name (stable, lower_snake), trigger condition, attributes with type, unit and allowed values, schema version, owner.
2. Exclude personal data; use pseudonymous ids only.
3. Emit through one helper that adds common attributes (build, platform, schema version).
4. Bump the version on any meaning change; never reuse a name for a new meaning.
5. Check a test run against the schema: every emitted event and attribute is in the schema and vice versa.

## Verify

- Schema file in the repo and a comparison report of a FileLogging run against it.

## Gotchas

- Free-text attributes leak personal data.
- Renaming events breaks historical dashboards.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-analytics-provider-setup`
- `ue-designops-retention-kpis`
- `playtest-report`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when telemetry events are defined or changed. Do NOT use it for: provider wiring (`ue-analytics-provider-setup`), KPI formulas (`ue-designops-retention-kpis`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the schema entries.
3. Exclude PII.
4. Emit through one helper with common attributes.
5. Version on meaning change.
6. Check test output against schema.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER log personal data in events.
- NEVER change an event meaning without a version bump.
- NEVER add events without a written question they answer.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the schema file and the run-vs-schema comparison.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Schema written
- [ ] No PII
- [ ] Single emit helper
- [ ] Versioning
- [ ] Run compared

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no pin difference in `FAnalyticsEventAttribute`.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

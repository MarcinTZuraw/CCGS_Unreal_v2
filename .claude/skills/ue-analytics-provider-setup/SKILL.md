---
name: ue-analytics-provider-setup
description: "MUST use when game telemetry is wired in UE 5.7.4/5.8.4: FAnalytics::GetDefaultConfiguredProvider, ProviderModuleName config, AnalyticsMulticast, FileLogging for local tests, session start/end and flush on exit."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [analytics-engineer, engine-programmer, live-ops-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, production]
  content_kinds: [cpp, config]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["analytics", "IAnalyticsProvider", "FAnalytics", "ProviderModuleName", "AnalyticsMulticast", "FileLogging", "telemetry"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Analytics: choosing and wiring an Unreal analytics provider (IAnalyticsProvider)

Unreal routes telemetry through `IAnalyticsProvider`. Providers are modules chosen by config, so the game code stays the same whether events go to a file, to several backends or to a service.

## Engine facts used (checked on both pins)

- Engine modules (both pins): `Analytics` (`FAnalytics`, `IAnalyticsProvider`, `FAnalyticsEventAttribute`), `AnalyticsET`, `AnalyticsLog`, `TelemetryUtils`; `AnalyticsCSV` exists only on 5.8.4.
- Plugins under `Plugins/Runtime/Analytics` (both pins, all disabled by default): `AnalyticsBlueprintLibrary`, `AnalyticsMulticast`, `FileLogging`, `Adjust`.
- `IAnalyticsProvider::StartSession`, `EndSession`, `RecordEvent`, `SetUserID`, `FlushEvents`, `SetDefaultEventAttributes`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- The project needs telemetry for playtests or live operation.

## When not to use

event naming and schema (`ue-analytics-event-schema`), consent (`ue-analytics-privacy-consent`), KPI definitions (`ue-designops-retention-kpis`).

## Workflow

1. Pick the provider per build type: `FileLogging` for development and tests, a service provider only after its licence and data agreement are approved.
2. Enable the plugin(s) and set the provider module name in config; credentials follow `ue-sec-secrets-config-hygiene`.
3. Create the provider once (game instance subsystem) and start the session only after consent (see `ue-analytics-privacy-consent`).
4. Flush and end the session on shutdown and on app background.
5. Check the file provider output in a test run before connecting any service.

## Verify

- FileLogging output from a test run with session start, events and end.
- Config diff with no credentials.

## Gotchas

- Without a configured provider the default provider is null; calls must be guarded.
- Events sent before consent violate privacy rules.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-designops-retention-kpis`
- `playtest-report`
- `ue-sec-secrets-config-hygiene`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when telemetry is wired into the game. Do NOT use it for: event naming and schema (`ue-analytics-event-schema`), consent (`ue-analytics-privacy-consent`), KPI definitions (`ue-designops-retention-kpis`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pick provider per build type.
3. Enable plugin and set provider config; secrets outside git.
4. Create provider once; start session after consent.
5. Flush/end on shutdown.
6. Verify file-provider output.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER send telemetry to a third-party service without an approved data agreement.
- NEVER commit service keys.
- NEVER start a session before consent where consent is required.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the provider choice record, the config diff, and the FileLogging output.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Provider per build type
- [ ] Config without secrets
- [ ] Session after consent
- [ ] Flush on exit
- [ ] File output verified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `AnalyticsCSV` is not available on 5.7.4; use FileLogging there.
- 5.8.4: `AnalyticsCSV` module exists on 5.8.4; still verify its output before relying on it.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

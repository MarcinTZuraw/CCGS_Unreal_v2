---
name: plugin-sentry-events-breadcrumbs
description: "Use when code reports non-fatal problems to Sentry: CaptureMessage/CaptureEvent/CaptureEventWithScope, AddBreadcrumb, SetTag/SetContext/SetUser (no PII), attachments, and USentryBeforeSendHandler/BeforeBreadcrumb filters to scrub data."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, qa-lead, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin Sentry (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [Sentry]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (1.15.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.17.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["Sentry", "CaptureMessage", "CaptureEvent", "breadcrumb", "scope", "tags", "before send"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `Sentry`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Sentry: events, breadcrumbs, tags and before-send filtering

Good reports carry breadcrumbs of what happened before and tags to group them. A before-send handler is the last chance to remove personal or secret data.

## What the plugin contains (read-only analysis)

- `USentrySubsystem`: `CaptureMessage`, `CaptureEvent`, `CaptureEventWithScope`, `AddBreadcrumb`, `ClearBreadcrumbs`, `AddAttachment`, `SetTag`, `RemoveTag`, `SetContext`, `SetUser`, `RemoveUser`, `SetLevel`.
- Handlers: `USentryBeforeSendHandler`, `USentryBeforeBreadcrumbHandler`, `USentryBeforeLogHandler`; types `USentryEvent`, `USentryBreadcrumb`, `USentryScope`, `USentryAttachment`.
- `USentrySettings` holds `Dsn`, `Environment`, `SampleRate`, `SendDefaultPii`, `AttachScreenshot`, `AttachGpuDump`, `EnableStructuredLogging`, `EnableMetrics` and per-build-configuration enable flags. Upstream sentry-unreal is MIT, but this Fab copy has no licence file, so it stays `licencja_nieznana` until checked. Crash data leaves the machine to the Sentry service.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Sentry 1.15.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Sentry 1.17.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/SentryCr40293873f0f1V10/`. Public header list identical by name to the 5.7 copy (compared 2026-11-17); version 1.17.0 vs 1.15.0, so check release notes for option changes. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Non-fatal errors, ensures or gameplay anomalies should be reported.

## When not to use

setup and consent (`plugin-sentry-crash-reporting-setup`), analytics events (`ue-analytics-event-schema`).

## Workflow

1. Define a small tag set (map, mode, build) and add breadcrumbs at level loads and key actions.
2. Report recoverable errors with `CaptureMessage`/`CaptureEvent` and a level.
3. Use an anonymous user ID only; never names or emails.
4. Implement a before-send handler that strips paths, tokens and chat text.
5. Rate-limit repeated events.

## Verify

- Sample event showing tags and breadcrumbs, and a test proving the scrubber removes a fake token.

## Gotchas found in the plugin

- Logging every frame floods the quota.
- Attachments can include save files with personal data.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9/` (read-only; never copied into the project)

## Related skills

- `plugin-sentry-crash-reporting-setup`
- `ue-analytics-event-schema`
- `ue-sec-secrets-config-hygiene`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when code sends events or breadcrumbs to Sentry. Do NOT use it for: setup and consent (`plugin-sentry-crash-reporting-setup`), analytics events (`ue-analytics-event-schema`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define a small tag set (map, mode, build) and add breadcrumbs at level loads and key actions.
3. Report recoverable errors with `CaptureMessage`/`CaptureEvent` and a level.
4. Use an anonymous user ID only.
5. Implement a before-send handler that strips paths, tokens and chat text.
6. Rate-limit repeated events.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Sentry is installed for both pins (1.15.0 on 5.7.4, 1.17.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER send names, emails or chat text.
- NEVER report without rate limiting.
- NEVER skip the scrubber test.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: sample event and scrubber test on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Tag set
- [ ] Breadcrumbs
- [ ] Anonymous user
- [ ] Scrubber
- [ ] Rate limit

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Sentry 1.15.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Sentry 1.17.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/SentryCr40293873f0f1V10/`. Public header list identical by name to the 5.7 copy (compared 2026-11-17); version 1.17.0 vs 1.15.0, so check release notes for option changes. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same subsystem API by name.
- 5.8.4: same subsystem API by name; check handler signatures after upgrade.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) Sentry tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

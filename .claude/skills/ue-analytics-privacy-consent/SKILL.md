---
name: ue-analytics-privacy-consent
description: "MUST use when telemetry collects player data: consent gate before StartSession, opt-out path, data minimisation, pseudonymous ids, retention period, and a written record for legal review. No legal advice; it prepares the review."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [analytics-engineer, security-engineer, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [production]
  content_kinds: [docs, cpp]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["privacy", "consent", "GDPR", "telemetry opt-in", "data retention", "PII"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Analytics: consent, data minimisation and retention for telemetry

Telemetry is personal data processing in many markets. This skill makes the game ask, record and respect consent, and documents what is collected so the project owner can get proper legal review.

## Engine facts used (checked on both pins)

- `IAnalyticsProvider::StartSession`/`EndSession`/`SetUserID` (both pins) are the points where consent must be enforced.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- Before telemetry ships in any external build.
- A data request or complaint arrives.

## When not to use

provider wiring (`ue-analytics-provider-setup`), event schema (`ue-analytics-event-schema`).

## Workflow

1. List all data collected and why; remove anything without a purpose.
2. Gate `StartSession` behind a recorded consent choice where required; provide opt-out in settings that stops events at once.
3. Use pseudonymous ids; never email, name or raw platform ids in events.
4. Write the retention period and deletion path, and the third parties involved.
5. Hand the record to the project owner for legal review before external release.

## Verify

- Test log: no events before consent, events stop after opt-out.
- The data record file.

## Gotchas

- Crash reporters and SDKs may collect data independently of the analytics provider.
- Consent must be re-asked when purposes change.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-analytics-provider-setup`
- `security-audit`
- `ue-analytics-event-schema`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when telemetry collects player data. Do NOT use it for: provider wiring (`ue-analytics-provider-setup`), event schema (`ue-analytics-event-schema`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List data and purpose.
3. Consent gate and opt-out.
4. Pseudonymous ids.
5. Retention and third parties written.
6. Owner legal review before release.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER give legal conclusions; prepare the record for review.
- NEVER send events before consent where consent is required.
- NEVER collect directly identifying data in telemetry.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the consent test log and the data record.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Data list with purposes
- [ ] Consent gate
- [ ] Opt-out works
- [ ] Pseudonymous ids
- [ ] Review requested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no pin difference.
- 5.8.4: no pin difference.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

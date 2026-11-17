---
name: plugin-bugsnag-breadcrumbs-notify
description: "Use when code reports handled errors to BugSnag (5.7 only): Notify for recoverable problems, LeaveBreadcrumb at key actions, SetContext per screen or map, anonymous SetUser, rate limits and scrubbing."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, qa-lead, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin Bugsnag (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [Bugsnag]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, qa]
  content_kinds: [blueprint, cpp]
  engine_574: "plugin installed (2.1.0); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["BugSnag", "Notify", "LeaveBreadcrumb", "SetContext", "handled errors"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `Bugsnag`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/BugSnag3504c6f63a5bV6`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# BugSnag: handled errors, breadcrumbs and context without personal data

Handled-error reports with good breadcrumbs explain bugs testers cannot reproduce. Keep them anonymous and limited.

## What the plugin contains (read-only analysis)

- Modules `Bugsnag` (Android, iOS, Mac, Win64) and `BugsnagEditor`; `UBugsnagFunctionLibrary`: `Start`, `Notify`, `LeaveBreadcrumb`, `SetUser`, `SetContext`, `StartSession`/`PauseSession`/`ResumeSession`, `MarkLaunchCompleted`. Settings include `ApiKey`, `ReleaseStage`, `AppVersion`. Installed for 5.7 only; reports go to the BugSnag service.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | BugSnag 2.1.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/BugSnag3504c6f63a5bV6/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: BugSnag is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Recoverable errors or odd states should be reported.

## When not to use

setup (`plugin-bugsnag-setup`), Sentry events (`plugin-sentry-events-breadcrumbs`).

## Workflow

1. Leave breadcrumbs at map loads, menu changes and key actions.
2. Set context to the current map or screen.
3. Use an anonymous ID with `SetUser`.
4. Report with `Notify` and a severity; rate-limit repeats.
5. Test that no personal text appears in a report.

## Verify

- Sample report and PII check.

## Gotchas found in the plugin

- Breadcrumbs with chat text leak personal data.
- Unlimited notifies burn quota.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/BugSnag3504c6f63a5bV6/` (read-only; never copied into the project)

## Related skills

- `plugin-bugsnag-setup`
- `plugin-sentry-events-breadcrumbs`
- `ue-analytics-event-schema`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when code reports to BugSnag. Do NOT use it for: setup (`plugin-bugsnag-setup`), Sentry events (`plugin-sentry-events-breadcrumbs`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Leave breadcrumbs at map loads, menu changes and key actions.
3. Set context to the current map or screen.
4. Use an anonymous ID with `SetUser`.
5. Report with `Notify` and a severity.
6. Test that no personal text appears in a report.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); BugSnag is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER include names, emails or chat in reports.
- NEVER notify every frame.
- NEVER skip the PII check.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: sample report on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Breadcrumbs
- [ ] Context
- [ ] Anonymous user
- [ ] Rate limit
- [ ] PII check

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | BugSnag 2.1.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/BugSnag3504c6f63a5bV6/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: BugSnag is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: installed for 5.7 only.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) Bugsnag tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

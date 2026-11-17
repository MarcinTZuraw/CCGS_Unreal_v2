---
name: plugin-sentry-crash-reporting-setup
description: "Use when Sentry reports crashes and errors: USentrySettings (DSN from env or untracked config, environment, release, sample rate, PII off), per-configuration enable flags, user consent API, debug symbol upload and a forced test crash."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, security-engineer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin Sentry (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [Sentry]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [devops, programming]
  content_kinds: [config]
  engine_574: "plugin installed (1.15.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.17.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["Sentry", "crash reporting", "DSN", "USentrySubsystem", "symbols", "release"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `Sentry`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Sentry: crash and error reporting setup (DSN, environments, consent, symbols)

Sentry is useful only when every crash is tagged with release and environment, symbolicated, and collected with consent. The DSN and auth tokens stay out of the repository.

## What the plugin contains (read-only analysis)

- `USentrySubsystem` (engine subsystem): `Initialize`/`InitializeWithSettings`, `SetRelease`, `SetEnvironment`, `IsCrashedLastRun`, `IsUserConsentRequired`, `GiveUserConsent`, `RevokeUserConsent`, `GetUserConsent`, `Close`.
- `USentrySettings` holds `Dsn`, `Environment`, `SampleRate`, `SendDefaultPii`, `AttachScreenshot`, `AttachGpuDump`, `EnableStructuredLogging`, `EnableMetrics` and per-build-configuration enable flags. Upstream sentry-unreal is MIT, but this Fab copy has no licence file, so it stays `licencja_nieznana` until checked. Crash data leaves the machine to the Sentry service.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Sentry 1.15.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Sentry 1.17.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/SentryCr40293873f0f1V10/`. Public header list identical by name to the 5.7 copy (compared 2026-11-17); version 1.17.0 vs 1.15.0, so check release notes for option changes. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A build goes to testers or players and crashes must be collected.

## When not to use

events and breadcrumbs (`plugin-sentry-events-breadcrumbs`), local crash reporter only (`ue-build-package`).

## Workflow

1. Put the DSN placeholder `<SENTRY_DSN>` in shared config and the real value in an environment variable or `project.local.yaml`-style untracked file.
2. Enable per build configuration (e.g. Development, Shipping) and set environment and release from the build version.
3. Keep `SendDefaultPii` off and ask for consent where required before sending.
4. Upload debug symbols in CI with a token from the CI secret store.
5. Force a test crash in a packaged build and confirm a symbolicated report.

## Verify

- Config diff with placeholder only, consent flow capture, and a symbolicated test crash.

## Gotchas found in the plugin

- Without symbols, reports are useless addresses.
- Screenshots and GPU dumps may contain personal data.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9/` (read-only; never copied into the project)

## Related skills

- `ue-analytics-privacy-consent`
- `ue-sec-secrets-config-hygiene`
- `ue-build-package`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Sentry reports crashes for a build. Do NOT use it for: events and breadcrumbs (`plugin-sentry-events-breadcrumbs`), local crash reporter only (`ue-build-package`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Put the DSN placeholder `<SENTRY_DSN>` in shared config and the real value in an environment variable or `project.local.yaml`-style untracked file.
3. Enable per build configuration (e.g.
4. Keep `SendDefaultPii` off and ask for consent where required before sending.
5. Upload debug symbols in CI with a token from the CI secret store.
6. Force a test crash in a packaged build and confirm a symbolicated report.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Sentry is installed for both pins (1.15.0 on 5.7.4, 1.17.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER commit a real DSN or Sentry auth token.
- NEVER enable PII or screenshots without a privacy decision.
- NEVER ship without a forced test crash on the release build.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: config diff, consent capture and test-crash report on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Placeholder DSN
- [ ] Per-config enable
- [ ] PII off/consent
- [ ] Symbols in CI
- [ ] Test crash

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Sentry 1.15.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SentryCr3938ab5caaa4V9/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Sentry 1.17.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/SentryCr40293873f0f1V10/`. Public header list identical by name to the 5.7 copy (compared 2026-11-17); version 1.17.0 vs 1.15.0, so check release notes for option changes. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Sentry 1.15.0.
- 5.8.4: Sentry 1.17.0; re-check settings names after upgrade.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) Sentry tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

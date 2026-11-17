---
name: plugin-accelbyte-services
description: "Use when AccelByte services back gameplay (5.7 only): ABMatchmaking start/cancel and ready consent, ABCloudSave records, ABEntitlement/ABInventory, server-side statistics (ABServerStatistic) and ABLeaderboard rankings, with server authority."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, economy-designer, live-ops-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AccelByteUe4Sdk (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AccelByteUe4Sdk]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, live-ops]
  content_kinds: [blueprint, cpp]
  engine_574: "plugin installed (28.5.2); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["AccelByte", "matchmaking", "cloud save", "entitlements", "leaderboards", "statistics"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AccelByteUe4Sdk`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AccelByte SDK: matchmaking, cloud save, entitlements, statistics and leaderboards

AccelByte offers many services; the safe pattern is that clients read and request, while servers write anything competitive or monetised.

## What the plugin contains (read-only analysis)

- `ABMatchmaking` (`StartMatchmaking`, `CancelMatchmaking`, `SetReadyConsent`), `ABCloudSave` (user/game records), `ABEntitlement` (`ConsumeUserEntitlement`), `ABInventory`, `ABLeaderboard` (`GetRankings`, `GetUserRanking`), `ABServerStatistic` (`IncrementUserStatItems`), `ABServerCloudsave`.
- Module `AccelByteUe4Sdk` (Win64, Linux). Settings classes `AccelByteBaseSettings`, `AccelByteSettings`, `AccelByteServerSettings` with `ClientId`, `ClientSecret`, `Namespace`, `PublisherNamespace`, `BaseUrl`. Blueprint wrappers `Blueprints/AB*.h` (client) and `ABServer*.h` (server). Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | AccelByte Unreal Engine SDK 28.5.2 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: AccelByte Unreal Engine SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Matchmaking, saves, items or rankings use AccelByte.

## When not to use

setup and credentials (`plugin-accelbyte-setup-auth`), save design (`disc-save-systems`).

## Workflow

1. List each service used and who writes (client or server).
2. Increment statistics and grant entitlements only from servers.
3. Version cloud-save records and handle conflicts.
4. Handle matchmaking timeouts and ready-consent rejections in UI.
5. Test with a modified client sending fake values.

## Verify

- Service/writer table and cheat test log.

## Gotchas found in the plugin

- Client-written stats ruin leaderboards.
- Unversioned saves break on updates.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1/` (read-only; never copied into the project)

## Related skills

- `plugin-accelbyte-setup-auth`
- `ue-sec-server-rpc-validation`
- `disc-save-systems`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AccelByte services are used. Do NOT use it for: setup and credentials (`plugin-accelbyte-setup-auth`), save design (`disc-save-systems`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List each service used and who writes (client or server).
3. Increment statistics and grant entitlements only from servers.
4. Version cloud-save records and handle conflicts.
5. Handle matchmaking timeouts and ready-consent rejections in UI.
6. Test with a modified client sending fake values.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); AccelByte Unreal Engine SDK is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER let clients write stats or entitlements.
- NEVER skip save versioning.
- NEVER ignore matchmaking timeouts.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: table and cheat test on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Writer table
- [ ] Server writes
- [ ] Save versions
- [ ] Matchmaking UX
- [ ] Cheat test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | AccelByte Unreal Engine SDK 28.5.2 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: AccelByte Unreal Engine SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: installed for 5.7 only.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AccelByteUe4Sdk tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

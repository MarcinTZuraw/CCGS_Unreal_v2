---
name: plugin-playfab-data-economy
description: "Use when game data lives in PlayFab (5.7 only): GetUserData/UpdateUserData, UpdatePlayerStatistics for leaderboards, ExecuteCloudScript/CloudScript functions for authoritative changes, Economy API inventory, and anti-cheat rules."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, economy-designer, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PlayFab (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PlayFab]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [blueprint, cpp]
  engine_574: "plugin installed (1.179.260109); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["PlayFab", "UpdateUserData", "CloudScript", "Economy", "statistics", "leaderboards"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PlayFab`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PlayFabS577192bfc48eV13`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PlayFab: player data, statistics, CloudScript and economy authority

PlayFab can store player data and run server logic. Anything worth cheating for (currency, items, ranks) must change only in server-side functions, never from client calls.

## What the plugin contains (read-only analysis)

- `UPlayFabClientAPI`: `GetUserData`, `UpdateUserData`, `UpdatePlayerStatistics`, `ExecuteCloudScript`, `WritePlayerEvent`; `UPlayFabCloudScriptAPI`, `UPlayFabEconomyAPI` (inventory, catalog), `UPlayFabProgressionAPI`, `UPlayFabDataAPI` (files), `UPlayFabJsonObject` helpers.
- Modules `PlayFab` (Blueprint API), `PlayFabCpp`, `PlayFabCommon` (Win64, Mac, iOS, Android). `UPlayFabRuntimeSettings` is `config=Engine, defaultconfig`, so `TitleId` and `DeveloperSecretKey` land in `DefaultEngine.ini` if typed into project settings. The upstream SDK is published by Microsoft under Apache-2.0, but this copy has no licence file, so it stays `licencja_nieznana`. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PlayFab Marketplace plugin 1.179.260109 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PlayFabS577192bfc48eV13/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: PlayFab Marketplace plugin is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Player progress, leaderboards or a store use PlayFab.

## When not to use

login and secrets (`plugin-playfab-setup-login`), economy design (`economy-designer` docs).

## Workflow

1. Classify each data field: client-writable cosmetic vs server-authoritative.
2. Change authoritative values only in CloudScript/Functions; disable client statistic writes in the title settings.
3. Validate CloudScript inputs; never trust client-sent amounts.
4. Version player data JSON and migrate on read.
5. Test with a modified client sending fake values.

## Verify

- Field classification table and a fake-value test log showing rejection.

## Gotchas found in the plugin

- Client-writable statistics make leaderboards worthless.
- Unversioned JSON breaks after schema changes.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PlayFabS577192bfc48eV13/` (read-only; never copied into the project)

## Related skills

- `plugin-playfab-setup-login`
- `ue-sec-server-rpc-validation`
- `ue-sec-save-integrity`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PlayFab stores game data or economy. Do NOT use it for: login and secrets (`plugin-playfab-setup-login`), economy design (`economy-designer` docs).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Classify each data field.
3. Change authoritative values only in CloudScript/Functions.
4. Validate CloudScript inputs.
5. Version player data JSON and migrate on read.
6. Test with a modified client sending fake values.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PlayFab Marketplace plugin is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER let clients grant currency or items directly.
- NEVER trust client-sent amounts in CloudScript.
- NEVER change data schemas without migration.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: classification table and fake-value test on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Field classes
- [ ] Server-only changes
- [ ] Input validation
- [ ] Versioned data
- [ ] Cheat test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PlayFab Marketplace plugin 1.179.260109 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PlayFabS577192bfc48eV13/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: PlayFab Marketplace plugin is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: installed for 5.7 only.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PlayFab tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

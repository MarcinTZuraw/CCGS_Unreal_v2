---
name: plugin-pico-rooms-iap
description: "Use when PICO platform features are used: rooms and matchmaking (UOnlinePicoRoomFunction, MatchmakingFunction, PicoNetDriver), IAP products and purchases with server-side checks, achievements and leaderboards definitions, device tests."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, economy-designer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin OnlineSubsystemPico (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [OnlineSubsystemPico]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [blueprint, cpp]
  engine_574: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["PICO", "rooms", "matchmaking", "IAP", "achievements", "leaderboards"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `OnlineSubsystemPico`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# OnlineSubsystemPICO: rooms, matchmaking, IAP, achievements and leaderboards

PICO offers rooms, matchmaking, store purchases and achievements. Purchases need consumption and verification; rooms need the PICO net driver configured.

## What the plugin contains (read-only analysis)

- Module `OnlineSubsystemPico` (Win64, Android); depends on OnlineSubsystem and OnlineSubsystemUtils. Blueprint libraries `UOnlinePicoUserFunction`, `UOnlinePicoIAPFunction`, `UOnlinePicoAchievementsFunction`, `UOnlinePicoLeaderboardsFunction`, `UOnlinePicoRoomFunction`, `UOnlinePicoMatchmakingFunction`, `UOnlinePicoComplianceFunction`; `UPICOPlatformSubsystem`, `UPicoNetDriver`; settings `UOnlinePicoSettings`. App IDs and keys come from the PICO developer console and stay out of the repo.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | OnlineSubsystemPICO 2.4.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | OnlineSubsystemPICO 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/OnlineSu68c326d912aeV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Multiplayer or monetisation on PICO.

## When not to use

platform setup (`plugin-pico-online-setup`), generic sessions (`ue-onlgeo-sessions-lobbies`).

## Workflow

1. Configure the PICO net driver only for PICO builds.
2. Create rooms/matchmaking pools in the console; mirror names in config.
3. Grant IAP content only after a confirmed purchase; consume consumables.
4. Define achievements and leaderboards in the console and in a project table.
5. Test purchases with test accounts and refunds.

## Verify

- Device test log for room join, purchase and achievement unlock.

## Gotchas found in the plugin

- Granting before purchase confirmation allows free items.
- Console names must match exactly.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7/` (read-only; never copied into the project)

## Related skills

- `plugin-pico-online-setup`
- `ue-onlgeo-sessions-lobbies`
- `plugin-playfab-data-economy`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PICO rooms, IAP or achievements are used. Do NOT use it for: platform setup (`plugin-pico-online-setup`), generic sessions (`ue-onlgeo-sessions-lobbies`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Configure the PICO net driver only for PICO builds.
3. Create rooms/matchmaking pools in the console.
4. Grant IAP content only after a confirmed purchase.
5. Define achievements and leaderboards in the console and in a project table.
6. Test purchases with test accounts and refunds.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); OnlineSubsystemPICO is installed for both pins (2.4.0 on 5.7.4, 2.4.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER grant items before purchase confirmation.
- NEVER test purchases with real money accounts.
- NEVER enable the PICO net driver on other platforms.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: device test log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Net driver
- [ ] Pools
- [ ] Purchase flow
- [ ] Definitions table
- [ ] Test accounts

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | OnlineSubsystemPICO 2.4.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | OnlineSubsystemPICO 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/OnlineSu68c326d912aeV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) OnlineSubsystemPico tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

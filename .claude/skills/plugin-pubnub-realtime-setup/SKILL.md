---
name: plugin-pubnub-realtime-setup
description: "Use when PubNub carries realtime messages (5.7 only): UPubnubSubsystem InitPubnubWithConfig, keys outside committed ini (settings are defaultconfig), disabling auto-init, access tokens for clients, subscriptions and crypto module."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, security-engineer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PubnubLibrary (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PubnubLibrary]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [config, blueprint]
  engine_574: "plugin installed (1.0.4); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["PubNub", "realtime messaging", "PublishKey", "SubscribeKey", "access manager", "subscription set"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PubnubLibrary`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PubNub: realtime messaging setup, keys and access control

PubNub needs keys and per-user access control. Because the settings save to DefaultEngine.ini, real keys typed there end up in git; demo keys must never ship.

## What the plugin contains (read-only analysis)

- `UPubnubSubsystem`: `InitPubnub`, `InitPubnubWithConfig`, `CreatePubnubClient`, `CreateSubscriptionSet`, `GetActiveSubscriptions`, `DeinitPubnub`; `UPubnubClient` (channels, groups, message actions, loggers).
- Crypto: `PubnubCryptoModule::InitCryptoModule`, `PubnubAesCryptor` (`SetCipherKey`).
- Modules `PubnubLibrary` and `PubnubChatSDK` (Win64, Mac, Android, iOS, Linux). `UPubnubSettings` is `Config = Engine, defaultconfig` with `PublishKey`/`SubscribeKey` defaulting to "demo" and `InitializeAutomatically = true`. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PubNub Gaming SDK 1.0.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: PubNub Gaming SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Realtime events or chat use PubNub.

## When not to use

chat features (`plugin-pubnub-chat-moderation`), game replication (`ue-cpp-networking-replication`).

## Workflow

1. Turn off `InitializeAutomatically`; init with config built from environment or untracked files.
2. Never ship demo keys; use per-environment keyset placeholders in docs.
3. Issue client access tokens from a server; no secret key in clients.
4. Use subscription sets and deinit on shutdown.
5. Grep config and the packaged build for keys before release.

## Verify

- Grep log and an init test log.

## Gotchas found in the plugin

- Demo keys are public and rate-limited.
- Cipher keys in config are secrets too.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6/` (read-only; never copied into the project)

## Related skills

- `ue-sec-secrets-config-hygiene`
- `plugin-pubnub-chat-moderation`
- `ue-cpp-networking-replication`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PubNub messaging is set up. Do NOT use it for: chat features (`plugin-pubnub-chat-moderation`), game replication (`ue-cpp-networking-replication`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Turn off `InitializeAutomatically`.
3. Never ship demo keys.
4. Issue client access tokens from a server.
5. Use subscription sets and deinit on shutdown.
6. Grep config and the packaged build for keys before release.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PubNub Gaming SDK is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER commit real PubNub keys or cipher keys.
- NEVER ship with demo keys.
- NEVER put a secret key in a client build.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: grep log and init test on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Auto-init off
- [ ] No demo keys
- [ ] Server tokens
- [ ] Subscriptions cleaned
- [ ] Release grep

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PubNub Gaming SDK 1.0.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: PubNub Gaming SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: PubNub 1.0.4 installed.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PubnubLibrary tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

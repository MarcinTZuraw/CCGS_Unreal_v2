---
name: plugin-pubnub-chat-moderation
description: "Use when in-game chat runs on PubNub Chat (5.7 only): UPubnubChatSubsystem InitChat, public/group/direct conversations, message drafts and mentions, threads, user channel restrictions, reporting, and age/region rules."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, community-manager, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PubnubLibrary (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PubnubLibrary]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, community]
  content_kinds: [blueprint]
  engine_574: "plugin installed (1.0.4); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["PubNub Chat", "in-game chat", "moderation", "channel restrictions", "mentions", "threads"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PubnubLibrary`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PubNub Chat SDK: in-game chat channels, threads, mentions and moderation

Chat brings moderation, reporting and privacy duties. The SDK gives channels, threads and restrictions; the project must add filtering, reports and opt-out.

## What the plugin contains (read-only analysis)

- `UPubnubChatSubsystem` (`InitChat`, `GetChat`, `DestroyChat`), `PubnubChat` (`CreatePublicConversation`, `CreateGroupConversation`, `CreateDirectConversation`, `CreateUser`), `PubnubChatMessage` (`EditText`, `Delete`, `Forward`, `CreateThread`), `PubnubChatMessageDraft` (`AddMention`, `Send`), `PubnubChatUser` (`GetChannelRestrictions`).
- Modules `PubnubLibrary` and `PubnubChatSDK` (Win64, Mac, Android, iOS, Linux). `UPubnubSettings` is `Config = Engine, defaultconfig` with `PublishKey`/`SubscribeKey` defaulting to "demo" and `InitializeAutomatically = true`. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PubNub Gaming SDK 1.0.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: PubNub Gaming SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Players talk to each other in text.

## When not to use

transport setup (`plugin-pubnub-realtime-setup`), voice chat (other skills).

## Workflow

1. Define channel types (global, party, direct) and who may join.
2. Filter text and support mute, block and report in UI.
3. Apply channel restrictions for banned users server-side.
4. Allow players to disable chat; respect age rules.
5. Retain messages only as long as policy allows.

## Verify

- Moderation test log (filter, mute, report, ban) and policy note.

## Gotchas found in the plugin

- Direct messages need the same moderation.
- Edited messages bypass filters if not rechecked.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6/` (read-only; never copied into the project)

## Related skills

- `plugin-pubnub-realtime-setup`
- `ue-analytics-privacy-consent`
- `ue-ui-accessibility-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PubNub chat is built. Do NOT use it for: transport setup (`plugin-pubnub-realtime-setup`), voice chat (other skills).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define channel types (global, party, direct) and who may join.
3. Filter text and support mute, block and report in UI.
4. Apply channel restrictions for banned users server-side.
5. Allow players to disable chat.
6. Retain messages only as long as policy allows.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PubNub Gaming SDK is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship chat without mute, block and report.
- NEVER skip filtering on edits.
- NEVER enable chat for players who opted out or are under age limits.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: moderation test log on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Channel types
- [ ] Filter/mute/report
- [ ] Restrictions
- [ ] Opt-out
- [ ] Retention

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PubNub Gaming SDK 1.0.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PubNubGad1ab47be7b58V6/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: PubNub Gaming SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: installed for 5.7 only.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PubnubLibrary tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

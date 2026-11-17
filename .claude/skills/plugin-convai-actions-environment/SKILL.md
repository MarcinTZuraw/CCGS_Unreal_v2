---
name: plugin-convai-actions-environment
description: "Use when Convai NPCs must act in the world: action lists (AddAction/AddActions, FetchFirstAction, action queue), environment objects via UConvaiObjectComponent and tracked properties, gaze notifications; server-side validation of every action."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, game-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ConvAI (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ConvAI]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [blueprint]
  engine_574: "plugin installed (4.0.0-beta.23-hotfix); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (4.0.0-beta.27); workflow NOT ASSESSED until run"
  trigger_keywords: ["Convai actions", "AddAction", "FetchFirstAction", "environment", "ConvaiObjectComponent", "tracked properties"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ConvAI`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Convai: NPC actions, environment objects and tracked properties

Convai can return actions as well as speech. The game decides what an action may do: a fixed list, validated parameters, and no direct authority for the model.

## What the plugin contains (read-only analysis)

- `UConvaiChatbotComponent`: `AddAction`, `AddActions`, `RemoveAction`, `ClearActions`, `FetchFirstAction`, `IsActionsQueueEmpty`, `ClearActionQueue`, `UpdateDynamicEnvironmentInfo`; legacy environment `GetActions`/`GetObjects`/`GetCharacters`.
- `UConvaiObjectComponent`: `AddTrackedProperty`, `UpdateTrackedProperty`, `RemoveTrackedProperty`, `NotifyGazeBegin`/`End`, `NotifyGazeAttentionBegin`/`End`.
- Cloud service: player voice and text leave the machine for Convai servers; the API key (`UConvaiUtils::GetAPI_Key`/`SetAPI_Key`, stored in Convai settings) is a secret. Modules: `Convai`, `ConvaiEditor`, `ConvaiAnimGraph`, `ConvaiVisionBase` (Win64, Android).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Convai 4.0.0-beta.23-hotfix installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Convai 4.0.0-beta.27 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AIforNPCde8bd93434f1V9/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `ConvaiMicrophoneSubsystem.h`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- An NPC should follow, fetch or use objects based on conversation.

## When not to use

behaviour trees (`ue-behavior-trees`), conversation setup (`plugin-convai-character-setup`).

## Workflow

1. Register a small fixed action list per NPC.
2. Expose only needed objects and properties through object components.
3. Execute actions through game code that checks feasibility and authority (server in multiplayer).
4. Clear the queue on interruption or state change.
5. Test unknown or impossible actions: they are ignored and logged.

## Verify

- Log of executed and rejected actions in a test conversation.

## Gotchas found in the plugin

- Model output may name actions that are not registered.
- Tracked properties can leak hidden state into prompts.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/` (read-only; never copied into the project)

## Related skills

- `plugin-convai-character-setup`
- `ue-behavior-trees`
- `ue-sec-server-rpc-validation`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Convai NPCs perform actions in the world. Do NOT use it for: behaviour trees (`ue-behavior-trees`), conversation setup (`plugin-convai-character-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Register a small fixed action list per NPC.
3. Expose only needed objects and properties through object components.
4. Execute actions through game code that checks feasibility and authority (server in multiplayer).
5. Clear the queue on interruption or state change.
6. Test unknown or impossible actions.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Convai is installed for both pins (4.0.0-beta.23-hotfix on 5.7.4, 4.0.0-beta.27 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER let model output change game state without validation.
- NEVER expose hidden puzzle answers as tracked properties.
- NEVER run actions client-side in multiplayer.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: action execution/rejection log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Fixed actions
- [ ] Minimal objects
- [ ] Validated execution
- [ ] Queue clearing
- [ ] Rejection test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Convai 4.0.0-beta.23-hotfix installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Convai 4.0.0-beta.27 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AIforNPCde8bd93434f1V9/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `ConvaiMicrophoneSubsystem.h`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: legacy environment API present.
- 5.8.4: same action API; check release notes for environment changes.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ConvAI tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

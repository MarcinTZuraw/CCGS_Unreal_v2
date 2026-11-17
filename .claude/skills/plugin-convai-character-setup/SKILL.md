---
name: plugin-convai-character-setup
description: "Use when an NPC talks through Convai: UConvaiChatbotComponent (LoadCharacter, StartSession/StopSession, UpdateContext, narrative template keys), player component, API key outside the repo, and owner approval before any project audio is sent."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, narrative-director, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ConvAI (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ConvAI]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, narrative]
  content_kinds: [blueprint, config]
  engine_574: "plugin installed (4.0.0-beta.23-hotfix); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (4.0.0-beta.27); workflow NOT ASSESSED until run"
  trigger_keywords: ["Convai", "AI NPC", "ConvaiChatbotComponent", "character ID", "API key", "narrative template"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ConvAI`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Convai: conversational NPC setup (chatbot component, sessions, API key handling)

Convai NPCs answer through a cloud model. The engine side is small; the work is session control, keeping the key secret, and getting approval for sending player voice and project text to a third party.

## What the plugin contains (read-only analysis)

- `UConvaiChatbotComponent`: `LoadCharacter`, `StartSession`, `StopSession`, `ResetConversation`, `UpdateContext`, `UpdateNarrativeTemplateKeys`, `InterruptSpeech`, `IsInConversation`, `GetChatbotConnectionState`.
- `UConvaiPlayerComponent`: `StartRecording`/`FinishRecording`, `SendText`, `SetPlayerName`, `SetEndUserID`, capture-device selection, `MuteStreamingAudio`; `UConvaiSubsystem::GetServerConnectionState`.
- Cloud service: player voice and text leave the machine for Convai servers; the API key (`UConvaiUtils::GetAPI_Key`/`SetAPI_Key`, stored in Convai settings) is a secret. Modules: `Convai`, `ConvaiEditor`, `ConvaiAnimGraph`, `ConvaiVisionBase` (Win64, Android).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Convai 4.0.0-beta.23-hotfix installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Convai 4.0.0-beta.27 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AIforNPCde8bd93434f1V9/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `ConvaiMicrophoneSubsystem.h`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A prototype or game uses Convai-driven NPC dialogue.

## When not to use

authored dialogue (`disc-dialogue-systems`, `plugin-mountea-dialogue-graphs`), local lip sync (`ue-metahuman-audio-to-face`).

## Workflow

1. Get the project owner's written approval for sending voice/text to Convai for this project.
2. Set the API key from an environment variable or untracked local config at startup; commit only a placeholder.
3. Add the chatbot component to the NPC and load the character ID; start sessions only when the player engages and stop them on exit.
4. Pass world context with `UpdateContext` / narrative template keys; never send personal data.
5. Test connection loss: NPC falls back to a scripted line.

## Verify

- Approval note, config diff without key, and a session log including a disconnect test.

## Gotchas found in the plugin

- Open sessions cost money and bandwidth.
- Responses are not canon until reviewed.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/` (read-only; never copied into the project)

## Related skills

- `disc-dialogue-systems`
- `ue-analytics-privacy-consent`
- `ue-sec-secrets-config-hygiene`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an NPC uses Convai conversation. Do NOT use it for: authored dialogue (`disc-dialogue-systems`, `plugin-mountea-dialogue-graphs`), local lip sync (`ue-metahuman-audio-to-face`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Get the project owner's written approval for sending voice/text to Convai for this project.
3. Set the API key from an environment variable or untracked local config at startup.
4. Add the chatbot component to the NPC and load the character ID; start sessions only when the player engages and stop them on exit.
5. Pass world context with `UpdateContext` / narrative template keys.
6. Test connection loss.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Convai is installed for both pins (4.0.0-beta.23-hotfix on 5.7.4, 4.0.0-beta.27 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER commit the Convai API key.
- NEVER send player or project audio without the owner's approval.
- NEVER treat generated lines as approved canon.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: approval note, config diff and session log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Owner approval
- [ ] Key outside git
- [ ] Session lifecycle
- [ ] No PII
- [ ] Fallback tested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Convai 4.0.0-beta.23-hotfix installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Convai 4.0.0-beta.27 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AIforNPCde8bd93434f1V9/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `ConvaiMicrophoneSubsystem.h`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: beta.23-hotfix; microphone handled through the player component.
- 5.8.4: beta.27 adds `ConvaiMicrophoneSubsystem`; re-check capture setup.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ConvAI tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

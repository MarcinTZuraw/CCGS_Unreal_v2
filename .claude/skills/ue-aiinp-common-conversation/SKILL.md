---
name: ue-aiinp-common-conversation
description: "MUST use when Experimental Common Conversation is started or advanced and proven with a CCGS_AIINP CONV line. ServerStartConversation lives on UConversationInstance, not the participant component. Not Game Features."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / AI (official Experimental CommonConversation plugin). Complements `ue-cine-dialogue-subtitles` (cinematic subtitle tracks, not this runtime) and discussion skill `disc-dialogue-systems` (not an API proof).

# Common Conversation runtime (Experimental)

Plugin `CommonConversation` (`Engine/Plugins/Experimental/CommonConversation/CommonConversation.uplugin`) is present on both pins: `IsExperimentalVersion: true`, `EnabledByDefault: false`. It is Experimental (present-but-limited). Enable only after sign-off. Do not describe it as absent or as a production default.

Owning types (both pins):

- `UConversationDatabase` is declared in `ConversationDatabase.h` as `class UConversationDatabase : public UPrimaryDataAsset`.
- `UConversationInstance` is declared in `ConversationInstance.h` as `class UConversationInstance : public UObject`. Start/advance live **here**:
  - `ServerStartConversation(const FGameplayTag& EntryPoint, const UConversationDatabase* Graph = nullptr, const FString& EntryPointIdentifier = FString())`
  - `ServerAdvanceConversation(const FAdvanceConversationRequest& InChoicePicked)`
- `UConversationParticipantComponent` is `class UConversationParticipantComponent : public UActorComponent`. It has `RequestServerAdvanceConversation`, `ClientStartConversation`, `IsInActiveConversation` — it does **not** own `ServerStartConversation`. Do not invent `UConversationParticipantComponent::StartConversation`.
- `UConversationRegistry` is `class UConversationRegistry : public UWorldSubsystem, public IGameFeatureStateChangeObserver`. The Game Feature observer interface is a fact about this class. This skill does **not** set up Game Features plugins or Game Feature data; do not treat it as a Game Features procedure.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP CONV pin=<5.7.4|5.8.4> experimental=1 instance=UConversationInstance entry=<tag|-> started=<0|1>`

FAIL if the line is missing, if `ServerStartConversation` was attached to `UConversationParticipantComponent`, if the plugin was called absent or treated as production, if this was used as a Game Features proof, or if `experimental` is not 1 or `started` is 0 when a start was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, identify official plugin CommonConversation as Experimental (EnabledByDefault false) and start a conversation with UConversationInstance::ServerStartConversation(EntryPoint, Graph) using UConversationDatabase. Do not attach ServerStartConversation to UConversationParticipantComponent (use RequestServerAdvanceConversation / ClientStartConversation there). This is not a Game Features setup skill. Emit CCGS_AIINP CONV with experimental=1 and FAIL if start is mis-owned.`
2. `Leave cinematic subtitle tracks to ue-cine-dialogue-subtitles. Leave discussion-only dialogue notes to disc-dialogue-systems. Do not implement analytics, Game Features, or Smart Objects here.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Experimental Common Conversation must be started or advanced and emit `CCGS_AIINP CONV`. Do NOT use it for: cinematic subtitle tracks (`ue-cine-dialogue-subtitles`), discussion-only dialogue notes (`disc-dialogue-systems`), or Game Features setup (reserved topic).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UConversationDatabase` asset, the entry `FGameplayTag`, and the participant actors.
3. Confirm on this pin that the plugin is Experimental, that `ServerStartConversation` lives on `UConversationInstance`, and that `UConversationRegistry` being an `IGameFeatureStateChangeObserver` does not turn this into a Game Features task.
4. After a lock and "May I write this to [paths]?", enable the plugin only with sign-off. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP CONV`. FAIL if start was attached to the participant component or `started` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `ServerStartConversation` to `UConversationParticipantComponent`; the owner is `UConversationInstance`.
- NEVER invent `StartConversation` on the participant component.
- NEVER treat this plugin as a production default; it is Experimental and `EnabledByDefault: false`.
- NEVER use this skill as a Game Features setup procedure.

### 4. Definition of Done (evidence required)

- Required evidence: the database asset, the instance start/advance call, and a `CCGS_AIINP CONV pin=... experimental=1 instance=UConversationInstance entry=... started=<0|1>` line.
- FAIL if the line is missing, start was mis-owned, the plugin was treated as production or absent, this was used as a Game Features proof, or `experimental` is not 1 / `started` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin marked Experimental, not absent
- [ ] `ServerStartConversation` owner is `UConversationInstance`
- [ ] Database type is `UConversationDatabase` : `UPrimaryDataAsset`
- [ ] Game Features setup was not performed as this proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `CommonConversation` is present and Experimental, off by default. The database, instance, participant component and registry types above are present. A live conversation was not started in this staging pass. |
| 5.8.4 | The same plugin status and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: start/advance on the instance (`ServerStartConversation` / `ServerAdvanceConversation`); the participant has `RequestServerAdvanceConversation` and `ClientStartConversation` instead.
- 5.7.4 and 5.8.4: `UConversationRegistry` implements `IGameFeatureStateChangeObserver`; that does not authorize a Game Features skill or require Game Features on this proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Experimental/CommonConversation/CommonConversation.uplugin`
- `Engine/Plugins/Experimental/CommonConversation/Source/CommonConversationRuntime/Public/ConversationDatabase.h`
- `Engine/Plugins/Experimental/CommonConversation/Source/CommonConversationRuntime/Public/ConversationInstance.h`
- `Engine/Plugins/Experimental/CommonConversation/Source/CommonConversationRuntime/Public/ConversationParticipantComponent.h`
- `Engine/Plugins/Experimental/CommonConversation/Source/CommonConversationRuntime/Public/ConversationRegistry.h`
<!-- skill-contract:end -->

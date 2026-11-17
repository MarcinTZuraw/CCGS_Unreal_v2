---
name: ue-gas-gameplay-cues
description: "MUST use when GAS-driven VFX/SFX feedback is built: GameplayCue tags, UGameplayCueNotify_Static/_Burst vs AGameplayCueNotify_Actor/_Looping, GameplayCueNotifyPaths, and keeping gameplay logic out of cues."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-gas-specialist, gameplay-programmer, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, audio]
  content_kinds: [blueprint, vfx, sound]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["GAS", "GameplayCue", "UGameplayCueNotify_Static", "AGameplayCueNotify_Actor", "GameplayCueNotifyPaths", "UGameplayCueManager"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GAS: gameplay cues for cosmetic feedback (static vs actor notifies, paths, replication cost)

Gameplay cues carry cosmetic feedback for abilities and effects. They are not guaranteed to run, so they must never hold gameplay logic, and their loading paths affect memory.

## Engine facts used (checked on both pins)

- `UGameplayCueNotify_Static`, `UGameplayCueNotify_Burst`, `AGameplayCueNotify_Actor`, `AGameplayCueNotify_Looping`, `AGameplayCueNotify_BurstLatent`, `UGameplayCueManager` (both pins).
- `GameplayCueNotifyPaths` in `UAbilitySystemGlobals` config; `ExecuteGameplayCue` / `AddGameplayCue` on the ability system component (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- Hit sparks, buff auras or ability sounds are attached to GAS events.

## When not to use

Niagara authoring (`ue-niagara-vfx`), MetaSounds (`ue-metasounds`), effect maths (`ue-gas-effect-calculations`).

## Workflow

1. Name cues under the `GameplayCue.` tag root; one tag per feedback.
2. Use static/burst notifies for one-shot feedback and actor/looping notifies for persistent feedback that needs state.
3. Limit `GameplayCueNotifyPaths` to the folders that hold cues to keep scanning and memory small.
4. Keep cues cosmetic: no damage, no state changes.
5. Test in multiplayer PIE that cues play on server-owned and client-owned actors.

## Verify

- PIE log or capture showing cues on both clients; config diff of notify paths.

## Gotchas

- Cues may be skipped under relevancy or bandwidth limits.
- Looping actor cues must be removed when the effect ends.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-gas-setup`
- `ue-niagara-vfx`
- `ue-metasounds`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when GAS cosmetic feedback is built. Do NOT use it for: Niagara authoring (`ue-niagara-vfx`), MetaSounds (`ue-metasounds`), effect maths (`ue-gas-effect-calculations`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Tag cues under GameplayCue.
3. Choose static vs actor notify.
4. Restrict notify paths.
5. Keep cues cosmetic.
6. Test in multiplayer PIE.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put gameplay logic in a cue.
- NEVER leave notify paths scanning the whole content folder in shipping.
- NEVER spawn heavy actor cues for one-shot feedback.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the cue list with notify types and the multiplayer PIE capture.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Tags
- [ ] Notify types chosen
- [ ] Paths restricted
- [ ] Cosmetic only
- [ ] Multiplayer test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no difference for these classes.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

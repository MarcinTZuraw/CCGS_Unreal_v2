---
name: ue-rep-seamless-travel
description: "MUST use when a multiplayer game changes maps without dropping players: ServerTravel with bUseSeamlessTravel, transition map, APlayerState::CopyProperties/OverrideWith, GetSeamlessTravelActorList, and testing on a packaged build."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-replication-specialist, network-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [cpp, config]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["seamless travel", "ServerTravel", "bUseSeamlessTravel", "CopyProperties", "TransitionMap", "PlayerState persistence"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Replication: seamless travel and keeping player state between maps

Seamless travel keeps connections and selected actors alive across a map change. Data survives only through specific hooks, and PIE support is limited, so it must be proven in packaged builds.

## Engine facts used (checked on both pins)

- `AGameModeBase::bUseSeamlessTravel`, `UWorld::ServerTravel`, `GetSeamlessTravelActorList`, `APlayerState::CopyProperties` / `OverrideWith`, `TransitionMap` setting (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- Lobby to match, or match to match travel keeps the party together.

## When not to use

level streaming inside one map (`ue-cpp-level-streaming`), online sessions (`ue-onlgeo-sessions-lobbies`).

## Workflow

1. Enable seamless travel on the game modes involved and set a small transition map.
2. List the data that must survive and move it through `CopyProperties`/`OverrideWith` or actors returned by `GetSeamlessTravelActorList`.
3. Travel with `ServerTravel` from the server only.
4. Test with a packaged client and dedicated server: party stays connected, data survives, no duplicate pawns.

## Verify

- Packaged-build log of a travel with data checked before and after.

## Gotchas

- Seamless travel behaves differently in PIE; packaged tests are required.
- Actors not listed are destroyed with the old world.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-cpp-gameplay-framework`
- `ue-cpp-networking-replication`
- `ue-onlgeo-sessions-lobbies`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a multiplayer game travels between maps with connected players. Do NOT use it for: level streaming inside one map (`ue-cpp-level-streaming`), online sessions (`ue-onlgeo-sessions-lobbies`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable seamless travel and transition map.
3. Move surviving data through the hooks.
4. ServerTravel from server.
5. Packaged-build test.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call travel from clients.
- NEVER rely on PIE alone for seamless travel.
- NEVER keep heavy actors alive through travel without need.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the packaged travel log with before/after data.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Seamless enabled
- [ ] Transition map
- [ ] Data hooks
- [ ] Server-only travel
- [ ] Packaged test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no pin difference found for these members.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

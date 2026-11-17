---
name: ue-rep-replays
description: "MUST use when match replays, killcams or bug-repro recordings are built: UReplaySubsystem or UGameInstance StartRecordingReplay/PlayReplay, DEMOREC/DEMOPLAY/DEMOSTOP console commands, replay-safe actors, and playback tests."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-replication-specialist, gameplay-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, QA]
  content_kinds: [cpp, config]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["replay", "DemoNetDriver", "UReplaySubsystem", "DEMOREC", "DEMOPLAY", "killcam"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Replication: recording and playing replays (DemoNetDriver, UReplaySubsystem)

Replays reuse the replication system: whatever replicates is recorded. That makes them cheap to add for replicated games, and a good QA tool, but only replicated state appears in playback.

## Engine facts used (checked on both pins)

- `UDemoNetDriver`, `UReplaySubsystem`, `StartRecordingReplay`, `StopRecordingReplay`, `PlayReplay`, `bReplayRewindable`; console commands `DEMOREC`, `DEMOPLAY`, `DEMOSTOP` (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- Replays or killcams are a feature.
- QA needs to record hard-to-reproduce multiplayer bugs.

## When not to use

Take Recorder for cinematics (`ue-cine-take-recorder`), network profiling (`ue-nianet-network-profiler`).

## Workflow

1. Start recording on the server (or listen host) with a named replay; stop at match end.
2. Mark actors that must appear as replicated; cosmetic local-only actors will be missing.
3. Play back and check camera, HUD and audio behave in playback (no gameplay input).
4. Store replays per build; replays from one build may not play in another.

## Verify

- Recorded replay file path and a playback capture.

## Gotchas

- Replays break across builds with changed replicated layouts.
- Rewinding needs checkpoints and costs memory.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-cpp-networking-replication`
- `ue-replication-audit`
- `ue-rep-network-emulation-tests`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when replays or killcams are recorded or played. Do NOT use it for: Take Recorder for cinematics (`ue-cine-take-recorder`), network profiling (`ue-nianet-network-profiler`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record on server with name.
3. Ensure needed actors replicate.
4. Play back and check presentation.
5. Store per build.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER promise cross-build replay compatibility.
- NEVER let gameplay code run authority logic during playback.
- NEVER record personal chat into shared replays without consent.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the replay file and the playback capture on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Recording path
- [ ] Replicated actors
- [ ] Playback checked
- [ ] Per-build storage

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

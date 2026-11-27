---
name: ue-metasounds
description: "MetaSounds and Unreal audio integration - source/patch/preset structure, parameter control from C++/Blueprint, attenuation, concurrency, submixes, Quartz sync, Audio Insights checks. MUST use when procedural audio is built with MetaSounds."
owners: [sound-designer, audio-director]
argument-hint: "[audit|spec] [sound-event]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-metasounds

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `sound-designer`, `audio-director`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "MetaSounds" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7)). `Metasound` plugin present, enabled by default. 3 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "MetaSounds" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8)). `Metasound` present, enabled by default; 5.8 node configuration in `ue-metasound-node-config`. 3 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Existing assets only.** The skill writes audio *specifications* and wiring plans; it never creates sound assets. List `MS_*`/MetaSound, SoundCue and attenuation/concurrency/submix assets in `Content/` (Glob) and map each audio event of `design/audio/` to an existing asset, else log a gap (`/gap-fill`).
2. **Choose the asset type.** MetaSound Source for procedural/parameter-driven audio; MetaSound Patch for reusable graph parts; Presets for variants; Sound Cue only for legacy/simple randomisation already in the project.
3. **Parameter contract.** For each MetaSound list its inputs (name, type float/int/bool/trigger/wave, default, range) and who drives it; from C++ use the audio parameter interface on `UAudioComponent` (`SetFloatParameter`, `SetTriggerParameter`, ...) with exactly the input names; mismatched names fail silently - verify against the asset.
4. **Mix and limits.** Attenuation asset per category (distance curves, spatialisation), Concurrency asset (max voices, resolution rule) to prevent voice starvation, submix routing (Master -> Music/SFX/Voice/UI) with effects on submixes not on every source, modulation (Audio Modulation) for volume busses rather than ad-hoc code.
5. **Music/timing.** Beat-synchronised content uses the Quartz subsystem (clock, quantised play) instead of timers.
6. **Verify.** Audio Insights / audio debug tools and `stat sounds` for active voices (confirm tool names for the pinned version in the engine reference, else `NOT SOURCEABLE`); loudness targets from `design/audio/`; accessibility (subtitles, separate volume sliders) cross-checked with `accessibility-specialist`.

## Output
Event table (event, asset, parameters, attenuation, concurrency, submix, status), gaps, verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- Audio Insights is Beta in 5.7. Tool names beyond `stat sounds` are NOT verified - report `NOT SOURCEABLE` rather than guessing.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-insights-profile`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when procedural audio is built with MetaSounds.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Existing assets only. The skill writes audio *specifications* and wiring plans; it never creates sound assets. List `MS_*`/MetaSound, SoundCue and ...
3. Choose the asset type. MetaSound Source for procedural/parameter-driven audio; MetaSound Patch for reusable graph parts; Presets for variants; Sound ...
4. Parameter contract. For each MetaSound list its inputs (name, type float/int/bool/trigger/wave, default, range) and who drives it; from C++ use the ...
5. Mix and limits. Attenuation asset per category (distance curves, spatialisation), Concurrency asset (max voices, resolution rule) to prevent voice ...
6. Music/timing. Beat-synchronised content uses the Quartz subsystem (clock, quantised play) instead of timers.
7. Verify. Audio Insights / audio debug tools and `stat sounds` for active voices (confirm tool names for the pinned version in the engine reference, ...
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER ship MetaSounds without checking their CPU cost.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the MetaSound preview with each input exercised and an Audio Insights voice count, plus `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Parameters are exposed for gameplay
- [ ] CPU cost is measured
- [ ] Graphs are documented

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "MetaSounds" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7)). `Metasound` plugin present, enabled by default. 3 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "MetaSounds" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8)). `Metasound` present, enabled by default; 5.8 node configuration in `ue-metasound-node-config`. 3 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->

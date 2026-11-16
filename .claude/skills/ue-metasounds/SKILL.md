---
name: ue-metasounds
description: "MetaSounds and Unreal audio integration - source/patch/preset structure, parameter control from C++/Blueprint, attenuation, concurrency, submixes, Quartz sync, Audio Insights checks."
owners: [sound-designer, audio-director]
argument-hint: "[audit|spec] [sound-event]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-metasounds

**Responsible agents:** `sound-designer`, `audio-director`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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

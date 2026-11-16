---
name: ue-audio-subtitles
description: "Subtitles And Closed Captions plugin (5.7 improvements; Beta 5.8): SoundBase-driven timing, multiple subtitles per asset, UEngine::bSubtitlesEnabled, QueueSingleSubtitle / QueueSubtitlesFromAsset, per-platform overrides."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, audio-director, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** ui-programmer, audio-director, sound-designer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Audio subtitles and closed captions

Epic's subtitle plugin serves accessibility needs - dialogue, closed captions and voice chat.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin (Experimental per 5.8 notes) with SoundCue/MetaSound timing, duration enum, multiple subtitles per asset, global toggle. |
| UE 5.8.4 | Beta: nested MetaSound support, per-platform display overrides, Level Sequence preview without PIE, per-locale duration, new queue functions, Comment field. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `SubtitlesAndClosedCaptions` | Subtitles and Closed Captions | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Implementing subtitles/captions (accessibility requirement in `/accessibility-review`).

## When not to use

General UI text -> `/ue-umg-commonui`.

## Workflow

1. Enable the plugin; attach subtitle user data to sounds (one asset can hold multiple subtitles since 5.7).
2. Toggle globally with `UEngine::bSubtitlesEnabled`.
3. 5.8 code/BP: use `QueueSingleSubtitle` (replaces deprecated `QueueSubtitle`) and `QueueSubtitlesFromAsset`.
4. 5.8: per-platform display overrides; per-locale duration from localized sound waves.

## Verify

- Play every dialogue line with subtitles on in each shipped locale; captions for non-dialogue SFX per accessibility spec.

## Gotchas

- Do not call the deprecated `QueueSubtitle` in new 5.8 code; on 5.7.4 the new functions do not exist - branch by pin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Audio Subtitle Plugin](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#audiosubtitleplugin)
- [UE 5.8 release notes - Audio Subtitles (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#audiosubtitles(beta))

## Related skills

- `ue-umg-commonui`
- `ue-audio-insights`

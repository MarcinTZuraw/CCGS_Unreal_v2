---
name: plugin-accessibility-audio-captions
description: "Captions, subtitles and volume with AccessibilityToolkit content: closed-caption component, subtitle handler, OpenDyslexic font option (OFL), SC_Master/FX/Music/Voice sliders; engine SetSubtitlesEnabled. Use for audio accessibility."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, sound-designer, ui-programmer, localization-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AccessibilityToolkit (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AccessibilityToolkit]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [accessibility, sound-designer, ui-programmer]
  content_kinds: [blueprint, sound, widget, font]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["closed captions", "subtitles", "sound classes", "volume sliders", "OpenDyslexic", "directional captions"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AccessibilityToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/AccessibilityToolkit`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AccessibilityToolkit (audio): closed captions, subtitles, readable fonts and per-channel volume

The audio part separates three things that games often mix up: subtitles (spoken lines), closed captions (non-speech sounds such as an explosion, positioned around the screen), and per-channel volume. The toolkit implements each with Blueprint components, libraries and widgets, and ships a dyslexia-friendly font option. Engine subtitles on Sound Waves exist as well and can feed the same widgets. The plugin is Blueprint content plus an empty C++ module (only `FAccessibilityToolkitModule`); this analysis is based on asset names, folders and sizes - Blueprint graphs (binary `.uasset`) and the bundled vendor PDF were not opened or copied.

## What the plugin contains (read-only analysis)

- `Content/ToolKit/Audio/ClosedCaptions/`: `BPC_ClosedCaptionsComponent`, `BP_ClosedCaptionGiver` (large), `BPFL_CCSettings`, `BPML_CCs`, `F_CCSettings`, widgets `WBP_CCContainer`, `WBP_ClosedCaption`; example spawner with attenuation `SA_ExampleAttenuation`.
- `Audio/Subtitles/`: `BPC_SubtitleReciever` (misspelt), `BP_SubtitlesHandler`, `BPFL_Subtitles`, `F_SubtitleFontStruct`, `WBP_Subtitle`, `WBP_SubtitleContainer`, font selector example; fonts `OpenDyslexic` (Regular, Bold, Italic, BoldItalic).
- `Audio/AudioAdjustment/`: sound classes `SC_Master`, `SC_FX`, `SC_Music`, `SC_Voice`, mixes `SCM_MasterMix`, `SCM_FXMix`, `SCM_MusicMix`, `VoiceMix`; `WBP_AudioChannelSlider`, `BPFL_AudioAdjustments`, `F_AudioAdjustments`.
- Engine (verified in 5.7.4 and 5.8.4 headers): `UGameplayStatics::SetSubtitlesEnabled` / `AreSubtitlesEnabled`; Sound Wave assets carry subtitle cues (category "Subtitles" on 5.7.4, "Info|Subtitles" on 5.8.4).
- Licence doubt: the example map ships Epic mannequin assets (`Manny_*`, `Quinn_*`, `SKM_`, `ABP_`) and OpenDyslexic fonts; mannequins fall under Epic's content terms and OpenDyslexic under the SIL Open Font License - neither is covered by the plugin's own (unknown) licence. Use own or separately licensed assets in P.P.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `AccessibilityToolkit` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Subtitles, closed captions or volume sliders are added to a game.
- An accessibility review checks caption coverage and readability.

## When not to use

Visual options (`plugin-accessibility-visual-options`), input assists (`plugin-accessibility-input-assists`), mixing and mastering decisions (sound-designer skills).

## Workflow

1. Write the caption list: every gameplay-relevant non-speech sound (threat, pickup, ambient cue) with caption text, priority and whether direction matters.
2. Subtitles: decide the source (engine Sound Wave cues or a dialogue DataTable) and route both into one subtitle widget with speaker name, background box and size options.
3. Closed captions: emit captions from the sound source actor (component pattern) including direction relative to the listener, and limit simultaneous captions by priority.
4. Readability: offer text size steps, background opacity and an optional dyslexia-friendly font; check the font licence (OpenDyslexic is SIL OFL) and localisation glyph coverage before shipping.
5. Volume: one sound class per channel (Master, Music, FX, Voice, plus UI if needed) with a sound mix, sliders saved in the settings object.
6. Test with sound muted: a player must be able to play the test level using captions alone.

## Verify

- Muted play test of the test level succeeds using captions alone (tester note).
- Caption list coverage: every listed sound produced a caption in a recorded session.

## Gotchas found in the plugin

- Captions and subtitles are different features; one toggle for both fails accessibility guidelines.
- OpenDyslexic lacks glyphs for many languages; localised builds need a fallback font.
- Sound class sliders do nothing for sounds not assigned to those classes.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [MetaSounds (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7)
- [MetaSounds (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/AccessibilityToolkit/` (read-only; never copied into the project)

## Related skills

- `plugin-accessibility-visual-options`
- `plugin-accessibility-input-assists`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when subtitles, closed captions, readable fonts or per-channel volume are planned or built with AccessibilityToolkit content. Do NOT use it for: Visual options (`plugin-accessibility-visual-options`), input assists (`plugin-accessibility-input-assists`), mixing and mastering decisions (sound-designer skills).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the caption list with priorities and direction flags.
3. Route subtitles from one source into one widget with size and background options.
4. Emit directional closed captions from sound sources with a priority limit.
5. Offer readable font options after licence and glyph checks.
6. Provide per-channel volume via sound classes and run a muted play test.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship captions only for dialogue; non-speech gameplay sounds need captions too.
- NEVER ship the bundled fonts without checking the font licence and glyph coverage.
- NEVER leave sounds without a sound class when volume sliders are offered.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the caption list, a recorded session log of emitted captions, the muted play-test note, and the sound-class assignment report.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Caption list with priorities
- [ ] Subtitles and captions separate
- [ ] Readable font options with licence check
- [ ] All sounds assigned to classes
- [ ] Muted play test passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AccessibilityToolkit` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the content was authored for 5.5; re-save sound classes and mixes on 5.7.4 and confirm the mix applies.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AccessibilityToolkit tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [MetaSounds (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7)
- [MetaSounds (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

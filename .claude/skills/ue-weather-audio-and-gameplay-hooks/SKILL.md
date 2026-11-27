---
name: ue-weather-audio-and-gameplay-hooks
description: "Weather-driven audio and gameplay: MetaSound inputs fed by the weather owner (rain, wind, thunder delay), ambience layers, and hooks such as wet traction, AI visibility, fire and shelter. MUST use when weather affects sound or rules."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [sound-designer, audio-director, gameplay-programmer, game-designer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic list follows the feature areas of a paid third-party Marketplace sky/weather pack (Ultra Dynamic Sky / Ultra Dynamic Weather), which is not installed here and whose documentation, code and naming were not read or copied; everything below uses native engine features only. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Weather audio and gameplay hooks (native)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Audio and gameplay should listen to the weather owner's events and values instead of polling materials. MetaSound sources expose inputs that gameplay sets on the Audio Component (float/bool/int parameter setters; see `ue-metasounds`), so one rain MetaSound can crossfade light to heavy rain from a single intensity input, and wind layers follow wind strength. Thunder is scheduled from the lightning event with a distance-based delay. Gameplay hooks (movement friction when wet, AI sight range in fog, fire extinguishing in rain, shelter detection) subscribe to the same delegates and read the same values; each hook is a design decision recorded in the GDD.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | MetaSounds documented on 5.7 (`ue-metasounds` rows apply). Weather values come from the project weather owner, so pin status follows `ue-weather-state-system`. |
| UE 5.8.4 | MetaSounds documented on 5.8 (`ue-metasounds` rows apply). Same project-side design. |

## When to use

- Ambience, rain or wind audio must follow the weather.
- Weather changes gameplay rules (traction, visibility, fire, stealth).

## When not to use

Weather state and replication (`ue-weather-state-system`); MetaSound graph building (`ue-metasounds`).

## Workflow

1. List every audio layer and gameplay rule affected by weather with the value it reads (intensity, wind, wetness, fog) in the GDD or audio spec.
2. Build MetaSounds with explicit inputs for those values; test them with the MetaSound preview before wiring.
3. Bind audio components to the weather owner delegates; set MetaSound inputs on change with smoothing, never per frame from many actors.
4. Schedule thunder from the lightning event: delay = distance divided by the chosen speed-of-sound constant documented in the audio spec.
5. Implement each gameplay hook as a small component that subscribes to weather events; read thresholds from data, not hard-coded values.
6. Make AI perception changes (sight radius in fog or storm) explicit and visible in the Gameplay Debugger (`ue-debugging-techniques`).
7. Add a QA checklist entry per hook and per audio layer.

## Verify

- PIE log from the weather debug command switching Clear -> Storm shows each hook reacting (values printed) and the MetaSound input values set, on the active pin.
- An automation test asserts wet traction value changes when wetness passes the threshold (`UnrealEditor-Cmd <project> -ExecCmds="Automation RunTests <Project>.Weather; Quit"`).

## Gotchas

- Setting MetaSound inputs every tick from many emitters costs CPU: push changes only.
- Thunder without delay sounds wrong at distance; with too long a delay players miss the link.
- Hidden gameplay effects frustrate players: surface them in UI or audio cues.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [MetaSounds (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8)
- [MetaSounds (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7)
- [Gameplay Debugger (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.8)
- [Gameplay Debugger (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-metasounds`
- `ue-weather-state-system`
- `ue-debugging-techniques`
- `ue-weather-precipitation-surfaces`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when weather drives ambience, rain/wind/thunder audio or gameplay rules such as traction, AI sight or fire. Do NOT use it for: Weather state and replication (`ue-weather-state-system`); MetaSound graph building (`ue-metasounds`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List every audio layer and gameplay rule affected by weather with the value it reads (intensity, wind, wetness, fog) in the GDD or audio spec.
3. Build MetaSounds with explicit inputs for those values; test them with the MetaSound preview before wiring.
4. Bind audio components to the weather owner delegates; set MetaSound inputs on change with smoothing, never per frame from many actors.
5. Schedule thunder from the lightning event: delay = distance divided by the chosen speed-of-sound constant documented in the audio spec.
6. Implement each gameplay hook as a small component that subscribes to weather events; read thresholds from data, not hard-coded values.
7. Make AI perception changes (sight radius in fog or storm) explicit and visible in the Gameplay Debugger (`ue-debugging-techniques`).
8. Add a QA checklist entry per hook and per audio layer.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER set MetaSound inputs every tick from many actors; NEVER hide weather gameplay effects from the player.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a PIE log from switching Clear to Storm showing each hook value and MetaSound input set, plus an automation test for the wet traction threshold.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every hook subscribes to weather owner events
- [ ] Thresholds live in data
- [ ] Thunder delay uses the documented constant from the audio spec
- [ ] PIE log from the weather debug command switching Clear -> Storm shows each hook reacting (values printed) and the MetaSound input values set, on the ...
- [ ] An automation test asserts wet traction value changes when wetness passes the threshold (`UnrealEditor-Cmd <project> -ExecCmds="Automation RunTests ...
- [ ] Setting MetaSound inputs every tick from many emitters costs CPU: push changes only.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | MetaSounds documented on 5.7 (`ue-metasounds` rows apply). Weather values come from the project weather owner, so pin status follows `ue-weather-state-system`. |
| 5.8.4 | MetaSounds documented on 5.8 (`ue-metasounds` rows apply). Same project-side design. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: native-engine design written from the Epic pages below and identifier/CVar checks in the installed 5.7.4 and 5.8.4 trees. Topic areas follow Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed; no text, code or naming copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/metasounds-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-gameplay-debugger-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

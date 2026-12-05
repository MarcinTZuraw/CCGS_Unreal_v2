# Prompts for agent `performance-analyst`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## performance-analyst-01

- **Skill:** `perf-profile`
- **Verb:** Confirm
- **Place:** `tools/PERF_CSV_CHECK.md`
- **Context:** Frame cost comes from a .utrace file. A prompt about a profile does not set a budget. The default 60 frames is not the project budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation of the measurement contract: a number requires an existing trace file or an approved CSV, and the lack of an approved budget ends as NOT ASSESSED, not as an invented limit. Out of scope is setting target_framerate, running a profile without consent, and treating an example as an approval.
- **Input:** tools/PERF_CSV_CHECK.md, project.yaml (the comment about the disabled example), and docs/PROMPTY.md.
- **Success criterion:** The report quotes that the lack of approved values means NOT ASSESSED, and profile.approved is not consent for a budget. The example in tools/ is not enabled. 60 frames is not recorded as the project budget.

### Points

1. Read the contract in PERF_CSV_CHECK.md and the comment in project.yaml. Criterion: both sources are quoted.
2. Confirm that this prompt does not set a budget and does not start a measurement. Criterion: no new policy numbers and no engine start.

## performance-analyst-02

- **Skill:** `ue-insights-profile`
- **Verb:** List
- **Place:** `.claude/skills/ue-insights-profile/SKILL.md`
- **Context:** The frame budget comes from a trace. The default 60 frames is not the project budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the Unreal Insights trace-collection steps and stat commands described in the skill, together with the flag `-RenderOffScreen` and the ban on `-nullrhi`. Out of scope is starting a trace without consent, a comparison with a budget that does not exist, and using `-nullrhi` on 5.8.4, because it interrupts MRQ and MRG.
- **Input:** .claude/skills/ue-insights-profile/SKILL.md, docs/NARZEDZIA-EDYTORA.md, and docs/PROMPTY.md.
- **Success criterion:** The collection procedure is written step by step and waits for consent. The start steps have `-RenderOffScreen`, not `-nullrhi`. A missing budget gives a comparison NOT ASSESSED, not the number 60.

### Points

1. List from the skill the trace collection and analysis steps. Criterion: every step has an input and a result.
2. Mark the engine-start steps with the windowless flags and the consent condition. Criterion: those steps stay unexecuted without consent.

## performance-analyst-03

- **Skill:** `world-optimization`
- **Verb:** Mark
- **Place:** `.claude/skills/world-optimization/SKILL.md`
- **Context:** There is no approved list of eight sectors. A number in the world-optimization procedure requires an existing measurement file.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking, in the skill world-optimization, the places that give or suggest a number without a measurement file, and confirmation of the verdict NOT ASSESSED when the file is missing. Out of scope is optimizing a level, inventing sectors, and setting a budget.
- **Input:** .claude/skills/world-optimization/SKILL.md, tools/PERF_CSV_CHECK.md, and PROJECT_TRUTH.md.
- **Success criterion:** Every number in the skill is tied to a required measurement file or marked as unverifiable. The prompt does not add sectors and does not start a profile.

### Points

1. Indicate in the skill the sentences about numbers and budgets. Criterion: each has a note: file present / file missing / unapproved example.
2. Record the rule: a missing measurement file gives NOT ASSESSED. Criterion: that rule is in the report explicitly.

## performance-analyst-04

- **Skill:** `disc-performance-optimization`
- **Verb:** Compare
- **Place:** `.claude/skills/disc-performance-optimization/SKILL.md`
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. An upstream knowledge skill may be written for a wider set of engines.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a comparison of the advice in the skill disc-performance-optimization with what may be applied at Unreal pins 5.7.4 and 5.8.4: measurements and the CPU/GPU split stay, and Godot, Unity, or Roblox advice stays outside the project scope. Out of scope is deploying fixes and running a profile without consent.
- **Input:** .claude/skills/disc-performance-optimization/SKILL.md, docs/UE_SKILLS_IMPORTED.md, and docs/engine-reference/unreal/VERSION.md.
- **Success criterion:** The table has columns: stays with the Unreal pin, stays outside the set, requires a measurement. No advice from outside Unreal is recommended for deployment. Nothing was changed in a level.

### Points

1. List the techniques from the skill and assign the engine the skill talks about. Criterion: every technique has an engine label or "neutral".
2. Reject techniques outside the Unreal pins. Criterion: the rejection has a justification in the pin, not in taste.

## performance-analyst-05

- **Skill:** `ue-sky-weather-performance`
- **Verb:** Collate
- **Place:** `.claude/skills/ue-sky-weather-performance/SKILL.md`
- **Context:** The editor catalog is not installed and does not create materials, effects, or sounds. Sound stays with audio-director.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the sky and weather cost points to measure recorded in the skill, without setting a budget and without enabling sky or weather plugins. Out of scope is creating assets, changing weather audio without consent from audio-director, and starting a render with `-nullrhi`.
- **Input:** .claude/skills/ue-sky-weather-performance/SKILL.md, project.yaml (the engine_plugins list), and production/team/boundaries.json when it concerns audio.
- **Success criterion:** The list of measurement points contains no budget numbers. Steps that require a plugin are blocked. Audio is marked as out of scope without an agreement. The measurement does not start without consent.

### Points

1. List from the skill the cost areas (clouds, fog, precipitation, lighting). Criterion: every area has a quote.
2. Mark dependencies on plugins and on audio. Criterion: an empty plugin list and a missing audio agreement give a stop, not a deployment.

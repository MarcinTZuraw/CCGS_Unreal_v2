---
name: ue-niagara-sequenced-effects
description: "Niagara effects timed to Sequencer and chained by events: System Life Cycle track (Desired Age), warmup/pre-roll, deterministic emitters, sim caches, CPU event handlers. MUST use when effects are sequenced for cinematics or multi-stage bursts."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, performance-analyst, narrative-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Sequenced Niagara effects

Two documented mechanisms produce sequenced effects. Inside a system, event handlers chain emitters: Generate Location/Death/Collision Event modules in Particle Update of a source emitter (which needs Requires Persistent IDs) drive an Event Handler stage in a receiving emitter with Execution Mode, Max Events Per Frame and Spawn Number. Events work only with CPU simulation. Against a timeline, Sequencer's Niagara System Life Cycle track sets Age Update Mode (Tick Delta Time, Desired Age, Desired Age No Seek; Epic prefers Desired Age for scrubbing), Warmup Time gives pre-roll, Movie Render Queue offers Use Camera Cut for Warm Up and Render Warm Up Frames, deterministic emitters repeat exactly, and Niagara Sim Caches (Niagara Sim Caching plugin) bake a simulation into the Level Sequence or a separate asset.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Niagara module references, event handlers, collisions, linear content; text identical to 5.8). `UNiagaraEffectType`, `UNiagaraSimCache`, `UMovieSceneNiagaraSystemTrack` present in the 5.7.4 tree. |
| UE 5.8.4 | Documented (same text); same identifiers present in 5.8.4. |

## When to use

- A cinematic needs effects that scrub and render identically every time.
- A multi-stage effect (burst -> debris -> smoke) chains emitters.
- An effect needs pre-roll so it is already running at shot start.

## When not to use

Basic spawning (`ue-niagara-vfx`); custom module code (`ue-niagara-custom-modules`); Sequencer camera and animation work (`ue-sequencer-anim-tools`).

## Workflow

1. Decide the driver: in-system events for gameplay-time chains, Sequencer tracks for authored timelines; write it in the shot or VFX brief.
2. For event chains set the source emitter to CPU sim with Requires Persistent IDs, add the Generate * Event module in Particle Update, and add an Event Handler in the receiver with explicit Max Events Per Frame.
3. For cinematics add the system to the Level Sequence, set the Life Cycle track Age Update Mode to Desired Age, and enable deterministic emitters where repeatability matters.
4. Set Warmup Time for effects that must be mid-flight at the first frame; in MRQ use Render Warm Up Frames (needed for depth-buffer collisions) or Use Camera Cut for Warm Up.
5. When the result must never change, record a Niagara Sim Cache (Niagara Sim Caching plugin, EnabledByDefault in both installed trees; confirm it is not disabled in the .uproject) and store it in the sequence or as a separate asset.
6. Use cache interpolation/extrapolation for temporal samples only on point simulations (Epic restriction).
7. Render two takes and compare frames to prove determinism before sign-off.

## Verify

- Two MRQ renders of the same shot are frame-identical for the effect (or the cache is used), on the active pin.
- The event chain shows the expected stage counts in the Niagara Debugger.

## Gotchas

- GPU emitters cannot send or receive events: the chain silently does nothing.
- Tick Delta Time mode breaks when scrubbing backwards; use Desired Age.
- Depth-buffer collisions need rendered warm-up frames to have a depth buffer.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Add Event Handler Group Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/add-event-handler-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Add Event Handler Group Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/add-event-handler-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Niagara for Linear Content (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-for-linear-content?application_version=5.8)
- [Niagara for Linear Content (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-for-linear-content?application_version=5.7)
- [Controlling Your Niagara Systems (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/controlling-your-niagara-systems?application_version=5.8)
- [Controlling Your Niagara Systems (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/controlling-your-niagara-systems?application_version=5.7)
- [Setting Up Pre-Roll (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-pre-roll?application_version=5.8)
- [Setting Up Pre-Roll (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-pre-roll?application_version=5.7)
- [Caching and Reusing Your System (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/caching-and-reusing-your-system?application_version=5.8)
- [Caching and Reusing Your System (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/caching-and-reusing-your-system?application_version=5.7)

## Related skills

- `ue-niagara-vfx`
- `ue-niagara-flamethrower`
- `ue-niagara-mesh-disintegration`
- `ue-sequencer-anim-tools`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Niagara effects are timed to Sequencer or chained in stages by events. Do NOT use it for: Basic spawning (`ue-niagara-vfx`); custom module code (`ue-niagara-custom-modules`); Sequencer camera and animation work (`ue-sequencer-anim-tools`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Decide the driver: in-system events for gameplay-time chains, Sequencer tracks for authored timelines; write it in the shot or VFX brief.
3. For event chains set the source emitter to CPU sim with Requires Persistent IDs, add the Generate * Event module in Particle Update, and add an Event ...
4. For cinematics add the system to the Level Sequence, set the Life Cycle track Age Update Mode to Desired Age, and enable deterministic emitters where ...
5. Set Warmup Time for effects that must be mid-flight at the first frame; in MRQ use Render Warm Up Frames (needed for depth-buffer collisions) or Use ...
6. When the result must never change, record a Niagara Sim Cache (Niagara Sim Caching plugin, EnabledByDefault in both installed trees; confirm it is ...
7. Use cache interpolation/extrapolation for temporal samples only on point simulations (Epic restriction).
8. Render two takes and compare frames to prove determinism before sign-off.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER rely on events from GPU emitters; NEVER use Tick Delta Time for scrubbed cinematics.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: two frame-identical Movie Render Queue renders (or a sim cache) and Niagara Debugger stage counts on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Life Cycle track uses Desired Age
- [ ] Event emitters are CPU with persistent IDs
- [ ] Warm-up is set for shot-start effects
- [ ] Two MRQ renders of the same shot are frame-identical for the effect (or the cache is used), on the active pin.
- [ ] The event chain shows the expected stage counts in the Niagara Debugger.
- [ ] GPU emitters cannot send or receive events: the chain silently does nothing.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Niagara module references, event handlers, collisions, linear content; text identical to 5.8). `UNiagaraEffectType`, `UNiagaraSimCache`, `UMovieSceneNiagaraSystemTrack` present in the 5.7.4 tree. |
| 5.8.4 | Documented (same text); same identifiers present in 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/add-event-handler-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/add-event-handler-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-for-linear-content?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-for-linear-content?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/controlling-your-niagara-systems?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/controlling-your-niagara-systems?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-pre-roll?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-pre-roll?application_version=5.7
<!-- skill-contract:end -->

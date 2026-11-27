---
name: ue-niagara-vfx
description: "Niagara VFX on UE 5.7.4/5.8.4: systems, emitters, User parameters, spawning and pooling from C++ or Blueprints, bounds, GPU vs CPU sim, and the VFX budget audit (effect types, scalability, stat Niagara). Use for any particle effect, NS_ assets, effects that do not show, vanish at the screen edge, never stop or cost too much. Replaces ue-niagara."
user-invocable: true
argument-hint: "[system-or-effect]"
aliases: [ue-niagara]
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, performance-analyst, ue-umg-specialist]
source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills
license: Apache-2.0
copyright: "Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors"
upstream-name: unreal-niagara
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** adapted from `unreal-niagara` in https://github.com/gamedev-skills/awesome-gamedev-agent-skills (v2.0.0) — **Apache-2.0**. Tekst licencji i NOTICE: `docs/third-party-licenses/`. Zmiany: nazwa `ue-niagara-vfx`, frontmatter CCGS (`owners`, `source`, `license`), odwołania. Wiedza pinned do **UE 5.8** — w razie sprzeczności z `docs/engine-reference/unreal/` wygrywa referencja projektu.
> **Właściciele / owners:** technical-artist, performance-analyst, ue-umg-specialist
> **Merged 2026-11-16:** the adapted knowledge skill `ue-niagara` (awesome-gamedev `unreal-niagara`, Apache-2.0) is merged into this CCGS skill `ue-niagara-vfx`; `ue-niagara` is an alias of `ue-niagara-vfx` (catalog `aliases`).

# Unreal Niagara VFX

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Build UE5 effects that gameplay can spawn, drive and clean up, and that keep rendering where
the camera actually looks. Upstream text targeted **UE 5.8**; the availability table below gives the per-pin status for 5.7.4 and 5.8.4. Niagara replaced Cascade, which is deprecated.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Niagara plugin in the 5.7.4 tree. Checked in `Engine/Plugins/FX/Niagara/Source/Niagara/Public/NiagaraFunctionLibrary.h`: `SpawnSystemAtLocation`, `SpawnSystemAttached`, `ENCPoolMethod`; console `fx.Niagara.Debug.Hud` (`NiagaraDebugHud.cpp`) and stat group `STATGROUP_Niagara` (`stat Niagara`) present. The 5.8 additions listed under Version notes (Spawn By Trigger module, Random Jitter and Ramp In/Out dynamic inputs, GPU bitonic sort, debug HUD `FiltersEnabled=`) are NOT available on 5.7.4. |
| UE 5.8.4 | Same identifiers present in the 5.8.4 tree (checked 2026-11-16). 5.8 additions per the 5.8 release notes are available. |

## When to use

- Creating or editing Niagara Systems (`NS_`) and Emitters (`NE_`), module order, User
  parameters, renderers, bounds and scalability.
- Spawning, attaching, parameterizing, pooling or stopping effects from C++ or Blueprints.
- Debugging effects that don't appear, cull wrongly, leak or cost too much.

**When *not* to use:** Unity VFX Graph or particles in other engines are not covered here.
Material and shader logic → `shader-programming`. Juice such as screen shake and hit-stop →
`game-feel`. Audio for the effect → `audio-design`.

## Workflow

1. **Read the project.** Check `EngineAssociation`, list existing `NS_*`/`NE_*` assets and
   emitter templates, and grep `Source` for `UNiagaraComponent` to find the spawn path already
   in use. C++ access needs `"Niagara"` in the module's `*.Build.cs`; without it the includes
   compile and the link fails.
2. **Expose what gameplay changes as User parameters.** Only the `User` namespace can be set
   from Blueprint or C++; `System`, `Emitter` and `Particle` values are internal to the sim.
3. **Order modules deliberately.** Modules run top to bottom in each stage, so a force placed
   before the module that initializes velocity acts on zero.
4. **Pick the sim target.** Default to CPU for small counts and anything gameplay reacts to
   (events, collision callbacks); use GPU for large counts of purely visual particles, and give
   GPU emitters fixed bounds.
5. **Spawn from gameplay, never from the Construction Script.**
   `UNiagaraFunctionLibrary::SpawnSystemAtLocation` for world-space one-shots,
   `SpawnSystemAttached` for effects that follow a component or socket. For frequent one-shots
   (impacts, footsteps) pass a pooling method instead of creating a component each time.
6. **Own the lifetime.** One-shots use a non-looping system with auto-destroy or auto-release;
   looping effects keep the returned component and call `Deactivate()` when done.
7. **Check it (see Verify).**

## Patterns

### One-shot impact (pooled) and a driven looping effect

```cpp
#include "NiagaraFunctionLibrary.h"
#include "NiagaraComponent.h"

void AProjectile::SpawnImpact(const FVector& Location, const FRotator& Rotation)
{
    // ImpactSystem: UPROPERTY(EditAnywhere) TObjectPtr<UNiagaraSystem>, non-looping.
    UNiagaraFunctionLibrary::SpawnSystemAtLocation(
        GetWorld(), ImpactSystem, Location, Rotation, FVector(1.f),
        /*bAutoDestroy*/ true, /*bAutoActivate*/ true, ENCPoolMethod::AutoRelease);
    // With AutoRelease the component goes back to the pool when it finishes:
    // don't keep the returned pointer.
}

void ATorch::BeginPlay()
{
    Super::BeginPlay();
    Fire = UNiagaraFunctionLibrary::SpawnSystemAttached(   // Fire: UPROPERTY TObjectPtr<UNiagaraComponent>
        FireSystem, RootComponent, NAME_None, FVector::ZeroVector, FRotator::ZeroRotator,
        EAttachLocation::KeepRelativeOffset, /*bAutoDestroy*/ false);
    if (Fire)                                              // null on servers or when pre-culled
    {
        Fire->SetVariableFloat(TEXT("SpawnRate"), 250.f);  // the User.SpawnRate parameter
        Fire->SetVariableLinearColor(TEXT("FireColor"), FLinearColor::Red);
    }
}
```

Blueprint uses the same nodes: Spawn System at Location or Spawn System Attached, then Set
Niagara Variable (Float, LinearColor and so on) on the returned component.

## Verify

Say which of these you ran.

1. **Compile** the module (`Build.bat`/`Build.sh` as in `ue5-cpp-programmer`).
2. **Validate assets:** `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended`
   and fix errors in the systems you touched.
3. **Functional test for gameplay-spawned effects:** spawn the system in a test map, assert the
   returned component is valid and active, then (for a one-shot) that it has finished after its
   lifetime. Niagara needs a renderer, so run it with `-RenderOffscreen` rather than `-nullrhi`:
   `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTest Project.Functional Tests;Quit" -unattended -RenderOffscreen -ReportExportPath="<dir>"`.
4. **Ask the user** to run PIE and use the Niagara Debugger (Tools > Debug > Niagara Debugger)
   or the console: `fx.Niagara.Debug.Hud Enabled=1` for the debug HUD, `fx.Niagara.DumpComponents`
   to list live components in the log, `stat Niagara` for cost. Ask them to report whether the
   effect appears, whether it disappears when its origin leaves the screen (bounds), and the
   active component count after a minute of play (leaks).
5. **Optional:** Epic's `unreal-mcp` skill can author and inspect Niagara systems in a running
   editor when it is installed; the checks above do not need it.

## Budget audit (CCGS-authored)

Use this when effects are integrated or a VFX budget is reviewed (`/ue-niagara-vfx audit <system>`).

1. **Existing assets first.** List `NS_*`/`NE_*` systems and emitters under `Content/` (Glob). Pick one that fits; if none fits, log a gap (`/gap-fill`) instead of authoring a new asset here.
2. **Budget.** Read `frame_budget_ms` / `memory_ceiling_mb` in `project.yaml` and any VFX budget in `design/art/`; with no VFX budget report `NOT ASSESSED - no VFX budget`.
3. **Scalability.** Every system has an Effect Type with cull distance, significance/max-instance limits and per-quality overrides; GPU emitters have fixed bounds; fire-and-forget effects have a lifetime.
4. **Spawning code.** `UNiagaraFunctionLibrary::SpawnSystemAtLocation` / `SpawnSystemAttached` (header checked on both pins) with a pooling method; `SetVariable*` uses the exact `User.` parameter names; never spawn per tick.
5. **CPU vs GPU.** GPU for large counts; CPU when gameplay reads particle data or needs collision events.
6. **Measure** in a Development or Test build: `stat Niagara`, `fx.Niagara.Debug.Hud Enabled=1` or the Niagara Debugger; deep captures via `/ue-insights-profile`.
7. **Report** a table: effect, asset path, effect type, spawn site (`file:line`), measured cost, verdict; coordinate audio cues with `sound-designer`.

## Gotchas

- **Setting a parameter does nothing:** it isn't in the `User` namespace, or the name passed to
  `SetVariable*` doesn't match it exactly.
- **Crash on the returned component:** spawn functions return `nullptr` when there is no system
  asset, on a dedicated server, or when scalability pre-culls the effect. Null-check before use.
- **Effect vanishes when its origin leaves the screen:** bounds are too small or dynamic bounds
  were never computed. GPU emitters need fixed bounds set on the emitter or system.
- **Looping effect never stops or components pile up:** spawned with auto-destroy off and never
  deactivated, or the system loops when it should be one-shot.
- **Pooled component changes under you:** with `AutoRelease` the pool reuses it after it
  finishes. Use `ManualRelease` (and release it yourself) if you must keep driving it.
- **Gameplay can't read the particles:** GPU sim data isn't read back to the CPU. Use a CPU
  emitter for anything gameplay reacts to.
- **Following a Cascade tutorial:** different system. Port old assets with the Cascade To
  Niagara Converter plugin as a starting point.
- **Spawning from the Construction Script:** the spawn functions are marked unsafe during actor
  construction. Spawn from BeginPlay or later.
- **Wrong argument lands in the wrong slot:** `SpawnSystemAttached` takes `PoolingMethod`
  before `bAutoActivate`, unlike `SpawnSystemAtLocation`. Check the order in
  `NiagaraFunctionLibrary.h` before passing optional arguments.

## References

- Versioned: [Niagara Debugger (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-debugger-for-unreal-engine?application_version=5.7), [Niagara Debugger (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-debugger-for-unreal-engine?application_version=5.8), [Debugging and Optimization (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-and-optimization-in-niagara-effects-for-unreal-engine?application_version=5.8), [UE 5.8 release notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8).
- Epic docs: [Overview of Niagara Effects](https://dev.epicgames.com/documentation/unreal-engine/overview-of-niagara-effects-for-unreal-engine),
  [Niagara Debugger](https://dev.epicgames.com/documentation/unreal-engine/niagara-debugger-for-unreal-engine),
  [Console commands reference](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-console-commands-reference).

## Related skills

- `shader-programming`: particle material and shader concepts.
- `game-feel`: shake, hit-stop and timing around the effect.
- `ue5-cpp-programmer`: module setup and the actors that spawn effects.
- `ue5-blueprint-specialist`: triggering effects from graphs.

## Version notes

Last verified: 2026-11-11.

- Current release: UE 5.8 (5.8.4 hotfix, October 2026); UE 5.9 is in Preview (NOT available on 5.7.4 or 5.8.4 - do not use 5.9 features on the pinned engines).
- 5.8: new Spawn By Trigger module, Random Jitter and Ramp In/Out dynamic inputs, GPU bitonic
  sort for small particle counts, and a `FiltersEnabled=` option for the debug HUD command.
- 5.9 Preview only (NOT available on 5.7.4 or 5.8.4 - do not use on the pinned engines): the Unreal Animation Framework Play Niagara Effect notify handler and AVBOIT order-independent transparency.
- Sources: [UE 5.8 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-release-notes),
  [UE 5.9 Preview release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes),
  [Niagara Debugger](https://dev.epicgames.com/documentation/unreal-engine/niagara-debugger-for-unreal-engine).

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Niagara VFX integration and budgets are audited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the project. Check `EngineAssociation`, list existing `NS_*`/`NE_*` assets and
3. Expose what gameplay changes as User parameters. Only the `User` namespace can be set
4. Order modules deliberately. Modules run top to bottom in each stage, so a force placed
5. Pick the sim target. Default to CPU for small counts and anything gameplay reacts to
6. Spawn from gameplay, never from the Construction Script.
7. Own the lifetime. One-shots use a non-looping system with auto-destroy or auto-release;
8. Check it (see Verify).
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER approve VFX that exceed the effect budget.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets, a `stat Niagara` and `fx.Niagara.Debug.Hud Enabled=1` capture in a Development build, and the audit table (effect, effect type, spawn site, cost).
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every system has an effect type
- [ ] Pooling is used for frequent effects
- [ ] Cost per effect is measured
- [ ] Setting a parameter does nothing: it isn't in the `User` namespace, or the name passed to
- [ ] Crash on the returned component: spawn functions return `nullptr` when there is no system
- [ ] Effect vanishes when its origin leaves the screen: bounds are too small or dynamic bounds

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Niagara plugin in the 5.7.4 tree. Checked in `Engine/Plugins/FX/Niagara/Source/Niagara/Public/NiagaraFunctionLibrary.h`: `SpawnSystemAtLocation`, `SpawnSystemAttached`, `ENCPoolMethod`; console `fx.Niagara.Debug.Hud` (`NiagaraDebugHud.cpp`) and stat group `STATGROUP_Niagara` (`stat Niagara`) present. The 5.8 additions listed under Version notes (Spawn By Trigger module, Random Jitter and Ramp In/Out dynamic inputs, GPU bitonic sort, debug HUD `FiltersEnabled=`) are NOT available on 5.7.4. |
| 5.8.4 | Same identifiers present in the 5.8.4 tree (checked 2026-11-16). 5.8 additions per the 5.8 release notes are available. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: The 5.8 additions listed under Version notes (Spawn By Trigger module, Random Jitter and Ramp In/Out dynamic inputs, GPU bitonic sort, debug HUD `FiltersEnabled=`) are NOT available on 5.7.4.
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-niagara-vfx` before relying on them.

### 8. Sources

- gamedev-skills/awesome-gamedev-agent-skills `unreal-niagara` (Apache-2.0, Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors), https://github.com/gamedev-skills/awesome-gamedev-agent-skills - licence and NOTICE: `docs/third-party-licenses/LICENSE-awesome-gamedev-agent-skills-Apache-2.0.txt`, `docs/third-party-licenses/NOTICE-awesome-gamedev-agent-skills.txt`.
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-debugger-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-debugger-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-and-optimization-in-niagara-effects-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/overview-of-niagara-effects-for-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/niagara-debugger-for-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-console-commands-reference
<!-- skill-contract:end -->

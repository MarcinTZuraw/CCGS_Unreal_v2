---
name: ue-mover
description: "Mover plugin (Experimental): modular movement modes with rollback via Network Prediction or Chaos networked physics; 5.8 NavWalking/Detour Crowd, based movement, scheduled layered moves. MUST use when character movement uses the Mover plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
license: "wlasny_PP"
source: "CCGS original written from Epic documentation (2026-11-16); references/quodsoler-ue-mover.md, mover-recipes.md and mover-reference.md are MIT (quodsoler/unreal-engine-skills)"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** gameplay-programmer, network-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Mover plugin (next-gen character movement)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Mover supports modular actor movement with rollback networking through the Network Prediction Plugin or Chaos networked physics. Epic intends it to eventually replace the Character Movement Component (CMC), but it is Experimental; a README lives in Engine/Plugins/Experimental/Mover/ and a Mover Examples plugin ships example content.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental. |
| UE 5.8.4 | Experimental (broad update; Epic is working toward moving it out of Experimental). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Mover` | Mover | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |
| `NetworkPrediction` | Network Prediction | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosMover` | Chaos Mover | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Prototyping new movement for a networked game where CMC limits you.
- Physics-driven movement with ChaosMover.

## When not to use

Shipping titles needing a stable movement stack now: stay on CMC (`/ue5-cpp-programmer`), document the decision.

## Workflow

1. ADR first (`/architecture-decision`): Mover vs CMC, with `technical-director` and `network-programmer`.
2. Enable Mover (and Network Prediction / ChaosMover as needed); start from Mover Examples.
3. 5.8: NavWalking with Detour Crowd (the `NavWalkingMode` / `AsyncNavWalkingMode` headers already exist on 5.7.4; the 5.8 change is the crowd integration), better based movement (moving platforms), root motion/montage handling, schedulable layered moves, expanded rollback, optional Iris replication in Network Prediction, adaptive time dilation; ChaosMover trajectory prediction for motion matching and Chaos Visual Debugger integration.

## Verify

- Network tests under latency/packet loss (`/ue-replication-audit`); rollback correctness; unmeasured = `NOT ASSESSED`.

## Gotchas

- Experimental: many features incomplete; APIs change between 5.7 and 5.8.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Mover (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.8)
- [Mover (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.7)
- [UE 5.8 release notes - Mover](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mover:improvedphysics,animation,andnetworking)

## Related skills

- `ue-iris-replication`
- `ue-motion-mover-proof` (headless proof that a UMoverComponent ticks; this skill keeps design, modes and networking)
- `ue-motion-matching`
- `ue-replication-audit`

## Merged references (quodsoler, MIT)

The former `ue-cpp-mover` skill (quodsoler/unreal-engine-skills `ue-mover`, MIT, Copyright (c) 2025 quodsoler) was merged here so this topic has one canonical skill. Its C++ guidance and per-pin availability table are in [references/quodsoler-ue-mover.md](references/quodsoler-ue-mover.md); the files it pointed to are next to it:

- [references/mover-recipes.md](references/mover-recipes.md)
- [references/mover-reference.md](references/mover-reference.md)

## Execution pack: modules, Blueprint, data, Python, tests, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `Mover`, `MoverEditor`, `MoverCVDData`, `MoverCVDEditor` | same | `Engine/Plugins/Experimental/Mover/Source/*/*.Build.cs` |
| Component data (`UMoverComponent`) | `MovementModes`, `StartingMovementMode`, `Transitions`, `InputProducer`, `MovementMixer`, `SmoothingMode` (EditAnywhere); `BackendClass`, `SharedSettings`, `PlanarConstraint`, gravity overrides (EditDefaultsOnly) | same | `Mover/Public/MoverComponent.h` |
| Blueprint on `UMoverComponent` | mode control (`QueueNextMode`, `AddMovementModeFromClass`, `AddMovementModeFromObject`, `RemoveMovementMode`, `FindMovementMode`, `GetMovementModeName`), moves (`QueueLayeredMoveActivation`, `K2_QueueLayeredMove`, `K2_QueueMovementModifier`, `K2_QueueInstantMovementEffect`, `K2_ScheduleInstantMovementEffect`), state (`GetVelocity`, `GetMovementIntent`, `GetSyncState`, `GetFutureTrajectory`, `GetPredictedTrajectory`, `TryGetFloorCheckHitResult`), tags (`HasGameplayTag`, `AddGameplayTag`, `RemoveGameplayTag`) | same plus `GetGameplayTags`, `GetNextMovementModeName`, `HasFeaturesWithTag`, `IsBackendAsync` | `MoverComponent.h` |
| Mode data (`UBaseMovementMode`) | `SharedSettingsClasses`, `Transitions`, `GameplayTags`, `bSupportsAsync` | same | `Mover/Public/MovementMode.h` |
| Engine automation tests | none in `Mover`; the separate plugin `MoverTests` (`Engine/Plugins/Experimental/MoverTests`) has no automation-test macros and is not on the allowlist | same | plugin sources |

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin. It lists Blueprint classes whose native parent is a Mover class (modes, transitions, layered moves), using the Blueprint asset tag `NativeParentClass` (`FBlueprintTags::NativeParentClassPath`, both pins).

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
n = 0
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")):
    parent = str(a.get_tag_value("NativeParentClass") or "")
    if "/Script/Mover." in parent:
        n += 1
        unreal.log("CCGS_MOVER_CLASS pin={} bp={} native_parent={}".format(pin, a.package_name, parent))
unreal.log("CCGS_MOVER_AUDIT pin={} blueprint_classes={}".format(pin, n))
```

Tests: the project test is a Functional Test or PIE run that drives input and logs mode changes (`GetMovementModeName`) and velocity for each movement rule in the design; `ue-motion-mover-proof` defines the proof line.

Genre profiles (from `.claude/docs/genres/genres.json`, systems that list this skill):

| Genre | System |
|---|---|
| `platformer` | Tuned movement: coyote time, jump buffer, variable jump |
| `metroidvania` | Side-scrolling movement (2.5D plane), with `PlanarConstraint` |

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when character movement uses the Mover plugin. Do NOT use it for: Shipping titles needing a stable movement stack now: stay on CMC (`/ue5-cpp-programmer`), document the decision.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. ADR first (`/architecture-decision`): Mover vs CMC, with `technical-director` and `network-programmer`.
3. Enable Mover (and Network Prediction / ChaosMover as needed); start from Mover Examples.
4. 5.8: NavWalking with Detour Crowd, better based movement (moving platforms), root motion/montage handling, schedulable layered moves, expanded ...
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER ship Mover (Experimental) without technical-director sign-off and a CMC fallback decision.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 and a PIE capture of the Mover debug display for each movement mode.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Rollback is tested under latency and packet loss
- [ ] Movement modes are documented
- [ ] Feature changes between 5.7 and 5.8 are recorded
- [ ] Network tests under latency/packet loss (`/ue-replication-audit`); rollback correctness; unmeasured = `NOT ASSESSED`.
- [ ] Experimental: many features incomplete; APIs change between 5.7 and 5.8.
- [ ] The Python audit or editor lists every project movement mode and transition Blueprint with its Mover native parent
- [ ] The project test logs mode names and velocity for each movement rule the design names

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental. |
| 5.8.4 | Experimental (broad update; Epic is working toward moving it out of Experimental). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Mover` (Mover): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: not set; 5.8.4: not set - enable it explicitly when it is not on by default.
- Plugin `NetworkPrediction` (Network Prediction): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `ChaosMover` (Chaos Mover): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: not set; 5.8.4: not set - enable it explicitly when it is not on by default.
- 5.7.4: `GetGameplayTags`, `GetNextMovementModeName`, `HasFeaturesWithTag` and `IsBackendAsync` on `UMoverComponent` do not exist.
- Both pins: treating the `MoverTests` plugin as engine coverage; it has no automation tests and is not on the allowlist.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mover:improvedphysics,animation,andnetworking
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Experimental/Mover/Source/Mover/Public/MoverComponent.h`, `MovementMode.h`; `Engine/Source/Runtime/CoreUObject/Private/Blueprint/BlueprintSupport.cpp` (`NativeParentClass` tag); repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->

---
name: plugin-das-shrinking-zone
description: "Set up a shrinking damage zone with DAS: ADeathArea sizes (BeginSize/EndSize/StepSize/AmountSeconds), replicated CurrentSize, XY-distance damage via ApplyDamage, ICharacterDAS enter/leave events. Use when a battle-royale zone is built."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, network-programmer, game-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin DAS (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [DAS]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, designer, qa]
  content_kinds: [cpp, blueprint, mesh, texture]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["DAS", "Death Area System", "battle royale zone", "ADeathArea", "ICharacterDAS", "shrinking circle"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `DAS`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/DAS`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# DAS (Death Area System): a replicated shrinking battle-royale zone with out-of-zone damage

DAS is one replicated actor that shrinks a sphere or cylinder from `BeginSize` to `EndSize` and damages every player pawn outside it on a timer. It is quick to drop in, but three details decide whether it works in a real match: every player pawn must implement its interface, only pawns with a PlayerState are checked, and the inside test uses horizontal distance only.

## What the plugin contains (read-only analysis)

- `Source/DAS/Public/DeathArea.h` (`ADeathArea : AActor`, `bReplicates = true`): editable `BeginSize` (default 1000), `EndSize` (50), `StepSize` (5), `PersistDamage` (10), `DelayDamageTime` (1 s), `AmountSeconds`, `Color`, `AreaType` (`AREA_Sphere`/`AREA_Cylinder`), `AreaMaterial` (`Simple`/`Lighting`); replicated `CurrentSize`; event `UpdateSizeEvent`.
- `Private/DeathArea.cpp`: step interval = `AmountSeconds / ((BeginSize - EndSize) / StepSize)`; `FindPlayersForDamageTF` runs on authority only, walks `GameState->PlayerArray`, tests `FVector::DistXY(pawn, area) <= CurrentSize` and calls `UGameplayStatics::ApplyDamage(Pawn, PersistDamage, GetInstigatorController(), this, UDamageType)` for pawns outside.
- Same function calls `IICharacterDAS::Execute_OnLeavingArea` / `Execute_EnteredArea` on the pawn on every transition; the generated `Execute_` functions assert that the pawn class implements the interface.
- The loop uses `ParallelFor(..., true)`; the third argument is `bForceSingleThread`, so it runs on the game thread (the source comment says "load balancing").
- Content: `BP_CircleDeath`, meshes `SM_DAS_Sphere`/`SM_DAS_Cylinder` and materials loaded by hard path in the constructor; an example map with Epic UE4 mannequin assets and widgets `WB_DAS_Timer`, `WB_DAS_PlayerInfo`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `DAS` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Module depends on OnlineSubsystem and OnlineSubsystemUtils. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A battle-royale or survival mode needs a closing safe zone.
- Zone timing, damage or networking is tuned or tested.

## When not to use

General damage and health pipelines (`plugin-resourcecomp-damage-modifiers`, GAS effects in `ue-gas-setup`), level streaming of the play area.

## Workflow

1. Write the zone sheet: start and end radius (cm), total collapse time, damage per tick and tick interval; compute the step interval with the plugin formula and keep it at or above 0.05 s.
2. Implement `ICharacterDAS` (both events) on every pawn class a player can possess, including spectator or vehicle pawns; a missing interface asserts on the first zone transition.
3. Place one `BP_CircleDeath` (or an `ADeathArea` child) per match on the server; clients get `CurrentSize` by replication and should only drive visuals and HUD from `UpdateSizeEvent`.
4. Handle damage in the pawn (`TakeDamage` / AnyDamage); the instigator controller can be null, so do not assume it for kill credit - record "zone" as the cause.
5. Decide whether AI bots count: only pawns in `PlayerArray` are checked, so bots without a PlayerState are never damaged unless the controller has `bWantsPlayerState`.
6. Choose `AREA_Cylinder` for gameplay readability: the inside test is horizontal only, so a sphere mesh misleads players about height.
7. Test on a listen server and a dedicated server with two clients: enter/leave events, damage ticks and visual size agree.

## Verify

- Two-client PIE log shows enter/leave events and damage ticks at the sheet interval on the server only.
- Final radius equals `EndSize` and the collapse time matches the sheet within one step interval.

## Gotchas found in the plugin

- A pawn without `ICharacterDAS` crashes the server with an interface assertion.
- Bots without PlayerState are immune.
- Height is ignored even for the sphere type.
- Changing `ParallelFor`'s last argument to false would call `ApplyDamage` off the game thread.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/DAS/` (read-only; never copied into the project)

## Related skills

- `plugin-resourcecomp-damage-modifiers`
- `ue-gas-setup`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a shrinking battle-royale damage zone is built or tuned with the DAS plugin. Do NOT use it for: General damage and health pipelines (`plugin-resourcecomp-damage-modifiers`, GAS effects in `ue-gas-setup`), level streaming of the play area.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the zone sheet and compute the step interval.
3. Implement ICharacterDAS on every possessable pawn class.
4. Place the zone on the server and drive HUD from UpdateSizeEvent.
5. Handle zone damage with "zone" as cause; decide bot inclusion.
6. Test listen and dedicated server with two clients.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER possess a pawn class that lacks `ICharacterDAS` while a zone is active.
- NEVER apply zone damage on clients; the plugin and your handlers run it on authority only.
- NEVER make the loop multi-threaded; damage and interface calls must stay on the game thread.
- NEVER ship the example map or its UE4 mannequin assets, or this `licencja_nieznana` plugin, in a product build without clearance.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the zone sheet with the computed step interval, the two-client server log of enter/leave and damage ticks, and the final-radius/time measurement.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Zone sheet written
- [ ] ICharacterDAS on all possessable pawns
- [ ] Damage handled with zone cause
- [ ] Bot inclusion decided
- [ ] Listen and dedicated server tested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `DAS` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Module depends on OnlineSubsystem and OnlineSubsystemUtils. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: assets are loaded by hard `/DAS/DeathAreaSystem/...` paths in the constructor; moving or renaming them breaks the actor silently (null mesh).
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) DAS tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

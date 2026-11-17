---
name: ue-chaos-cloth-runtime
description: "MUST use when official Chaos Cloth is simulated or proven at runtime (UChaosClothComponent, UChaosClothAsset, UChaosClothAssetInteractor, GetClothOutfitInteractor, teleport thresholds). Panel/Cloth Editor authoring stays in ue-chaos-cloth."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, unreal-specialist, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / simulation (runtime Chaos Cloth). Complements `ue-chaos-cloth`.

# Chaos Cloth runtime simulation

Panel Cloth Editor authoring, Dataflow outfit graphs, CLO/Marvelous import, and accessory-mesh conversion stay in `ue-chaos-cloth`. This skill covers placing and proving the runtime component.

On both pins the runtime component is `UChaosClothComponent` (`ClothComponent.h` under ChaosClothAsset). The asset is `UChaosClothAsset` (also `UChaosClothAssetBase`). Official runtime helpers include `UChaosClothAssetInteractor`, `GetClothOutfitInteractor`, and the teleport thresholds `Get/SetTeleportDistanceThreshold` and `Get/SetTeleportRotationThreshold`. The legacy Chaos Cloth interactor `UChaosClothingInteractor` (`ChaosClothingSimulationInteractor.h`) is also present on both pins. There is no official `UChaosClothComponentBase` type in these trees.

Plugins: `ChaosCloth` is `EnabledByDefault` true on both pins. `ChaosClothAsset` is `EnabledByDefault` false on both pins and is Beta on 5.7.4 (Beta field absent on 5.8.4). `ChaosClothAssetEditor` has no `EnabledByDefault` field (treat as not default) and is Beta on 5.7.4. Enable non-default or Beta plugins after sign-off, a lock, and "May I write this to [path]?".

5.8.4 only (forbidden on 5.7.4 as a required dependency): plugins `ChaosClothAssetDataflowNodes`, `ChaosClothAssetEditorCore`, `InterchangeChaosClothAsset`, `InterchangeOpenUSDChaosClothAsset`, and cvars such as `p.Chaos.Cloth.EnableBuoyancy`. Do not require them on a 5.7.4 project.

Cheap secondary motion without a cloth asset belongs to `ue-control-rig-physics`. Hair belongs to `ue-chaos-hair`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UChaosClothComponent`, `UChaosClothAsset`, `GetClothOutfitInteractor`, teleport thresholds | available | available |
| `UChaosClothingInteractor` | available | available |
| Plugin `ChaosCloth` (`EnabledByDefault` true); `ChaosClothAsset` (default off; Beta on 5.7.4) | available | available |
| Plugins `InterchangeChaosClothAsset`, `ChaosClothAssetDataflowNodes` | not available | available (5.8-only) |
| `p.Chaos.Cloth.EnableBuoyancy` | not available | available (5.8-only) |

## Proof

Place a cloth component with an official asset, run headless, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official cloth component or particle count from the written source (confirm the counter on this pin, or count components). `time_ms` is `STATGROUP_ChaosCloth` / `STATGROUP_ChaosClothAsset` or a named wall-clock. FAIL if the component never ticks, if counts or time miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Chaos Cloth is simulated or proven at runtime on `UChaosClothComponent`. Do NOT use it for: panel / Cloth Editor authoring (`ue-chaos-cloth`); Control Rig Dynamics (`ue-control-rig-physics`); grooms (`ue-chaos-hair`); requiring 5.8-only Interchange cloth plugins on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the cloth asset, the component, the skeletal or skinned mesh it is attached to, and the `bodies` / `time_ms` thresholds.
3. Confirm `ChaosCloth` / `ChaosClothAsset` on this pin. Enable non-default plugins only after sign-off, a lock, and "May I write this to [path]?". Do not require 5.8-only Interchange or Dataflow-node plugins on 5.7.4.
4. Configure only official runtime types and setters present on this pin. Leave panel-graph edits to `ue-chaos-cloth`.
5. Run the headless `CCGS_CHAOS` proof and record the official component or particle count plus `STATGROUP_ChaosCloth` or a named wall-clock.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER require `InterchangeChaosClothAsset`, `ChaosClothAssetDataflowNodes`, or `p.Chaos.Cloth.EnableBuoyancy` on 5.7.4.
- NEVER invent `UChaosClothComponentBase`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the cloth component never ticks or when the `CCGS_CHAOS` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the cloth asset and component, official evidence the simulation ticked, and a `CCGS_CHAOS` line with `bodies` and `time_ms` against pre-written thresholds.
- FAIL if the component did not tick, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Runtime type is `UChaosClothComponent` with an official `UChaosClothAsset`
- [ ] Panel/editor authoring was left to `ue-chaos-cloth`
- [ ] 5.8-only Interchange or buoyancy cvars were not required on 5.7.4
- [ ] Time came from `STATGROUP_ChaosCloth` or a named wall-clock
- [ ] Non-default plugins had sign-off
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official runtime cloth component, asset, interactors, and teleport setters are present. `ChaosClothAsset` is Beta and off by default. 5.8-only Interchange / Dataflow-node plugins are absent. A live cloth run was not executed in this staging pass. |
| 5.8.4 | The same official runtime types plus 5.8-only Interchange / Dataflow-node plugins (optional, not required). A live cloth run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: requiring a 5.8 Interchange cloth import plugin will fail the pin. `-nullrhi` can skip skinned updates so the cloth looks frozen in a capture.
- 5.8.4: `p.Chaos.Cloth.EnableBuoyancy` changes the sim and must be written down if used; it is not available on 5.7.4.
- Both pins: a cloth component without its asset assigned will not tick and looks like a solver failure. Teleport thresholds that are too tight will reset the sim every camera cut and inflate `time_ms`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 ChaosCloth / ChaosClothAsset trees on 2026-11-17.
- `ChaosClothAsset/ClothComponent.h`, `ChaosClothingSimulationInteractor.h`
<!-- skill-contract:end -->

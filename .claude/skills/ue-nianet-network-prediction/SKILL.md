---
name: ue-nianet-network-prediction
description: "MUST use when the official NetworkPrediction plugin types must be proven with a CCGS_NIANET NETPRED line. Complements ue-iris-replication and ue-mover; do not confuse these types with Character Movement FNetworkPredictionData_Client."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, engine-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking (official NetworkPrediction plugin; Beta, EnabledByDefault false on both pins). Complements `ue-iris-replication` (Iris enablement), `ue-replication-audit`, and `ue-mover` (movement; may mention prediction).

# NetworkPrediction plugin proof

Iris enablement stays in `ue-iris-replication`. Character Movement's `FNetworkPredictionData_Client` is not this plugin. This skill proves the official NetworkPrediction plugin.

Plugin `NetworkPrediction` is Beta and `EnabledByDefault` false on both 5.7.4 and 5.8.4. Official types present on both pins:

- `UNetworkPredictionComponent`
- `FNetworkPredictionProxy`
- `UNetworkPredictionWorldManager`
- `ENetworkPredictionTickingPolicy`

`INetworkPredictionModelDef` was not found in either tree. Do not invent it.

`UNetworkPredictionPhysicsComponent` is present in the 5.7.4 plugin tree and was not found in the 5.8.4 plugin tree. Treat it as 5.7-only: it may be used on 5.7.4 and must never be required on 5.8.4.

Related plugins: `NetworkPredictionExtras` is Beta; `NetworkPredictionInsights` has `EnabledByDefault` false and is not the same as this gameplay-component proof.

On 5.7.4, if an editor or PIE host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_NIANET NETPRED pin=<5.7.4|5.8.4> components=<int> ticking=<name>`

FAIL if the line is missing, if `components` is 0, if `INetworkPredictionModelDef` was invented, or if `UNetworkPredictionPhysicsComponent` was required on 5.8.4.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, attach UNetworkPredictionComponent to <ACTOR> using ENetworkPredictionTickingPolicy <POLICY>. Emit CCGS_NIANET NETPRED components=<int> ticking=<name> and FAIL if components is 0. Do not invent INetworkPredictionModelDef. Do not require UNetworkPredictionPhysicsComponent on 5.8.4.`
2. `Do not treat FNetworkPredictionData_Client (Character Movement) as this plugin.`

## Execution pack: tests, network emulation, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Plugin module | `NetworkPrediction` (one module) | same | `Engine/Plugins/Runtime/NetworkPrediction` |
| Engine automation tests | none in `NetworkPrediction` and none in `NetworkPredictionExtras` | none | plugin sources (no `IMPLEMENT_*_AUTOMATION_TEST`, spec or `TEST_CASE_NAMED`) |
| `NetworkPredictionExtras` | Beta, `EnabledByDefault` false, modules `NetworkPredictionExtras`, `NetworkPredictionExtrasLatentLoad`; not on the allowlist | same | `NetworkPredictionExtras.uplugin` |
| Network emulation console commands | `NetEmulation.PktEmulationProfile <Off\|Average\|Bad\|BufferBloat>`, `NetEmulation.Off`, `NetEmulation.DropAnyUnreliable` | same | `Engine/Source/Runtime/Engine/Private/Net/NetEmulationHelper.cpp`; profiles in `Engine/Config/BaseEngine.ini` `[PacketSimulationProfile.*]` |

There is no engine test to run. The proof is a project test: PIE with a listen server and one client (or a Functional Test with two players), first without emulation, then after `NetEmulation.PktEmulationProfile Bad`. The test moves the predicted actor along the same input sequence and logs the final server and client positions:

`CCGS_NIANET_TEST pin=<5.7.4|5.8.4> profile=<Off|Bad> components=<int> server_pos=<x,y,z> client_pos=<x,y,z> error_cm=<float>`

FAIL when `components` is 0 or `error_cm` is above the limit the design names. Without a written limit the verdict is NOT ASSESSED. Packet emulation tests in general belong to `ue-rep-network-emulation-tests`.

Genre profiles (from `.claude/docs/genres/genres.json`): `fighting`, system "Online versus with rollback (optional)"; modifier `multiplayer_online`, system "Prediction".

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official NetworkPrediction plugin types must be proven with `CCGS_NIANET NETPRED`. Do NOT use it for: Iris enablement (`ue-iris-replication`), a general replication audit (`ue-replication-audit`), Mover setup (`ue-mover`), or Character Movement `FNetworkPredictionData_Client`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the actor or component that should use `UNetworkPredictionComponent`, the ticking policy, and whether a physics component is in scope (5.7.4 only).
3. Confirm plugin `NetworkPrediction` (Beta, off by default) and the types `UNetworkPredictionComponent`, `FNetworkPredictionProxy`, `UNetworkPredictionWorldManager`, `ENetworkPredictionTickingPolicy` on this pin. Treat `INetworkPredictionModelDef` as absent. Treat `UNetworkPredictionPhysicsComponent` as 5.7-only.
4. After a lock and "May I write this to [paths]?", add or verify the component. Do not require the physics component on 5.8.4. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET NETPRED`. FAIL if `components` is 0, if `INetworkPredictionModelDef` was invented, or if the physics component was required on 5.8.4.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `INetworkPredictionModelDef`.
- NEVER require `UNetworkPredictionPhysicsComponent` on 5.8.4 (it is 5.7-only).
- NEVER treat Character Movement `FNetworkPredictionData_Client` as this plugin.
- NEVER pass `-nullrhi` when a PIE/editor host is used for the proof.

### 4. Definition of Done (evidence required)

- Required evidence: the actor/component path, the official NetworkPrediction types used, the ticking policy, and a `CCGS_NIANET NETPRED pin=... components=... ticking=...` line.
- FAIL if the line is missing, `components` is 0, `INetworkPredictionModelDef` was invented, or `UNetworkPredictionPhysicsComponent` was required on 5.8.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Component is `UNetworkPredictionComponent` from plugin `NetworkPrediction`
- [ ] `components>=1`; ticking policy is a sourced `ENetworkPredictionTickingPolicy` value
- [ ] `INetworkPredictionModelDef` was not invented
- [ ] `UNetworkPredictionPhysicsComponent` was not required on 5.8.4
- [ ] CMC `FNetworkPredictionData_Client` was not counted
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET NETPRED` is present
- [ ] The project test logged `CCGS_NIANET_TEST` for profile `Off` and for profile `Bad`, and `error_cm` stays within the limit the design names
- [ ] The report states that NetworkPrediction has no engine automation tests on either pin, so no engine test count is claimed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `NetworkPrediction` is Beta and off by default. The four shared types were found. `INetworkPredictionModelDef` is absent. `UNetworkPredictionPhysicsComponent` is present on this pin (5.7-only). A live component attach was not executed in this staging pass. |
| 5.8.4 | Plugin `NetworkPrediction` is still Beta and off by default. The four shared types were found. `INetworkPredictionModelDef` is absent. `UNetworkPredictionPhysicsComponent` was not found in this pin's plugin tree and must not be required. A live component attach was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: physics component may be used; still do not invent `INetworkPredictionModelDef`.
- 5.8.4: do not require `UNetworkPredictionPhysicsComponent`.
- Both pins: enabling Iris (`ue-iris-replication`) is not this proof.
- Both pins: `NetworkPredictionExtras` is Beta and not on the allowlist; do not enable it to borrow sample code.
- Both pins: running the prediction test only without emulation proves nothing about correction; the `Bad` profile run is required.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/NetworkPrediction` headers for `UNetworkPredictionComponent`, `FNetworkPredictionProxy`, `UNetworkPredictionWorldManager`.
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Runtime/NetworkPrediction`, `Engine/Plugins/Runtime/NetworkPredictionExtras/NetworkPredictionExtras.uplugin`, `Engine/Source/Runtime/Engine/Private/Net/NetEmulationHelper.cpp`, `Engine/Config/BaseEngine.ini`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->

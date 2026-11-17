---
name: ue-nianet-repgraph-vs-iris
description: "MUST use when Replication Graph and Iris are compared as alternative net-driver stacks with a CCGS_NIANET REPGRAPH line. Complements ue-iris-replication and ue-replication-audit; never require both active."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-replication-specialist, network-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking (official ReplicationGraph plugin vs Iris; both Beta, EnabledByDefault false). Complements `ue-iris-replication` (how to enable Iris) and `ue-replication-audit`.

# Replication Graph versus Iris (alternative stacks)

`ue-iris-replication` already covers Iris enablement (`SetupIrisSupport`, `bUseIris`, `net.Iris.UseIrisReplication`) and records that the Iris plugin remains Beta with `EnabledByDefault` false on both pins. This skill compares Replication Graph and Iris as alternatives.

Official ReplicationGraph types on both pins (plugin Beta, `EnabledByDefault` false):

- `UReplicationGraph`
- `UReplicationGraphNode`
- `UBasicReplicationGraph`
- `AReplicationGraphDebugActor`

Do not invent `repgraph.` or `net.RepGraph` console variables; those tokens were not found. Use the official classes above.

Iris and Replication Graph are alternative stacks. The proof records which stack is the active net-driver path and that the other is not also required as the active driver. Do not instruct a project to run both as the live net driver.

On 5.7.4, if an editor/PIE host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_NIANET REPGRAPH pin=<5.7.4|5.8.4> active=<Iris|RepGraph> graph_classes=<int>`

FAIL if the line is missing, if `active` is missing, if both stacks were required as the active driver, or if an unsourced `repgraph.` / `net.RepGraph` CVar was used as the proof.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, choose exactly one active stack (Iris or RepGraph). If RepGraph, identify UReplicationGraph / UBasicReplicationGraph. Emit CCGS_NIANET REPGRAPH active=<Iris|RepGraph> graph_classes=<int> and FAIL if both stacks are required as the active driver. Do not invent repgraph. or net.RepGraph CVars.`
2. `Leave Iris enablement steps to ue-iris-replication.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Replication Graph and Iris must be compared as alternative stacks and must emit `CCGS_NIANET REPGRAPH`. Do NOT use it for: enabling Iris (`ue-iris-replication`) or a property-level replication audit (`ue-replication-audit`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the intended active stack (`Iris` or `RepGraph`), the `UReplicationGraph` subclass if RepGraph is active, and confirmation that the other stack is not also the active driver.
3. Confirm plugin `ReplicationGraph` types (`UReplicationGraph`, `UReplicationGraphNode`, `UBasicReplicationGraph`, `AReplicationGraphDebugActor`) and that Iris enablement is already documented in `ue-iris-replication`. Do not invent `repgraph.` or `net.RepGraph` CVars.
4. Record the active stack only. After a lock and "May I write this to [paths]?", change driver/graph settings if required. Do not enable both as the live net driver. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET REPGRAPH`. FAIL if `active` is missing, if both stacks were required as the active driver, or if an unsourced RepGraph CVar was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER require Iris and Replication Graph as the active net driver at the same time.
- NEVER invent `repgraph.` or `net.RepGraph` console variables.
- NEVER treat this comparison as a substitute for the Iris enablement skill.
- NEVER pass `-nullrhi` when a PIE/editor host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the chosen active stack, the official graph classes if RepGraph is active, confirmation that the other stack is not the live driver, and a `CCGS_NIANET REPGRAPH pin=... active=<Iris|RepGraph> graph_classes=...` line.
- FAIL if the line is missing, `active` is missing, both stacks were required as the active driver, or an unsourced `repgraph.` / `net.RepGraph` CVar was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `active` is exactly `Iris` or `RepGraph`
- [ ] The other stack is not also the active net driver
- [ ] RepGraph work used official classes (`UReplicationGraph` / nodes / debug actor)
- [ ] Invented `repgraph.` / `net.RepGraph` CVars were not used
- [ ] Iris enablement details were left to `ue-iris-replication`
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET REPGRAPH` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ReplicationGraph` is Beta and off by default. The four official classes were found. No `repgraph.` / `net.RepGraph` CVars were found. Iris remains the subject of `ue-iris-replication`. A live driver switch was not executed in this staging pass. |
| 5.8.4 | The same ReplicationGraph types are present; the plugin is still Beta and off by default. No `repgraph.` / `net.RepGraph` CVars were found. A live driver switch was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: both plugins remain Beta with `EnabledByDefault` false; do not describe either as default-on.
- Both pins: a property replication audit (`ue-replication-audit`) is not a stack choice.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/ReplicationGraph` headers; Iris enablement remains in `ue-iris-replication`.

<!-- skill-contract:end -->

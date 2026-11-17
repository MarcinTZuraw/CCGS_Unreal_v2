---
name: ue-nianet-push-model
description: "MUST use when push-model replication dirtying must be proven with a CCGS_NIANET PUSH line (Net.IsPushModelEnabled, MARK_PROPERTY_DIRTY, UNetPushModelHelpers). Complements the push-model overview in ue-replication-audit."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-replication-specialist, network-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking (official push-model CVar and dirty macros). Complements `ue-replication-audit` (which mentions push-model readiness) and `ue-iris-replication`.

# Push-model property dirtying

`ue-replication-audit` already mentions push-model readiness at a high level. This skill is the dirtying proof.

Official identifiers on both pins:

- CVar / query `Net.IsPushModelEnabled` and `IsPushModelEnabled`
- Dirty macro `MARK_PROPERTY_DIRTY` (and the related official dirty helpers in the same headers)
- `UNetPushModelHelpers`
- Flags / options `bPushModel` and `NetPushModel` as they appear in official headers

Do not invent `bPushModelEnabled` or `FPushModelCondition`; those tokens were not found.

Enabling the CVar alone is not the proof: at least one replicated property must be marked dirty through the official macro or helper. Iris enablement stays in `ue-iris-replication`.

On 5.7.4, if an editor/PIE host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_NIANET PUSH pin=<5.7.4|5.8.4> enabled=<0|1> dirty=<int>`

FAIL if the line is missing, if `enabled` is 0 when push model was required, if `dirty` is 0, or if `bPushModelEnabled` / `FPushModelCondition` was invented.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable Net.IsPushModelEnabled and mark <PROPERTY> dirty with MARK_PROPERTY_DIRTY or UNetPushModelHelpers. Emit CCGS_NIANET PUSH enabled=1 dirty=<int> and FAIL if dirty is 0. Do not invent bPushModelEnabled or FPushModelCondition.`
2. `Do not treat the ue-replication-audit checklist tick as this proof.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when push-model dirtying must be proven with `CCGS_NIANET PUSH`. Do NOT use it for: a general replication audit checklist (`ue-replication-audit`) or Iris enablement (`ue-iris-replication`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the replicated properties, the required `Net.IsPushModelEnabled` state, and the official dirty path (`MARK_PROPERTY_DIRTY` or `UNetPushModelHelpers`).
3. Confirm `Net.IsPushModelEnabled` / `IsPushModelEnabled`, `MARK_PROPERTY_DIRTY` and `UNetPushModelHelpers` on this pin. Treat `bPushModelEnabled` and `FPushModelCondition` as absent.
4. After a lock and "May I write this to [paths]?", enable push model if required and mark at least one property dirty. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_NIANET PUSH`. FAIL if `enabled` is 0 when required, if `dirty` is 0, or if an unsourced flag/type was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `bPushModelEnabled` or `FPushModelCondition`.
- NEVER report PASS when the CVar is on but no property was marked dirty.
- NEVER treat the audit checklist in `ue-replication-audit` as this dirty count.
- NEVER pass `-nullrhi` when a PIE/editor host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the CVar state, the official dirty macros/helpers used, the dirty count, and a `CCGS_NIANET PUSH pin=... enabled=<0|1> dirty=...` line.
- FAIL if the line is missing, `enabled` is 0 when push model was required, `dirty` is 0, or `bPushModelEnabled` / `FPushModelCondition` was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `Net.IsPushModelEnabled` / `IsPushModelEnabled` state is recorded
- [ ] At least one property was marked dirty (`MARK_PROPERTY_DIRTY` or `UNetPushModelHelpers`)
- [ ] `dirty>=1`; required `enabled` matches the plan
- [ ] `bPushModelEnabled` and `FPushModelCondition` were not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET PUSH` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `Net.IsPushModelEnabled`, `MARK_PROPERTY_DIRTY` and `UNetPushModelHelpers` were found. `bPushModelEnabled` and `FPushModelCondition` were not found. A live dirtying pass was not executed in this staging pass. |
| 5.8.4 | The same push-model identifiers are present. Invented names remain absent. A live dirtying pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: enabling the CVar without a dirty mark is not this proof.
- Both pins: Iris push/replication details stay out of this skill except as a cross-reference.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Engine networking headers for `Net.IsPushModelEnabled`, `MARK_PROPERTY_DIRTY`, `UNetPushModelHelpers`.

<!-- skill-contract:end -->

---
name: ue-world-interaction-pickups
description: "Use when building interactive world actors: pickups, spawners, overlap or trace detection, eligibility checks, feedback and post-use lifecycle (disable, cooldown, respawn). MIT-adapted (UnrealXu)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, level-designer, network-programmer]
source: https://github.com/UnrealXu/UnrealEngine5-Skills
license: MIT
copyright: "Copyright (c) 2026 UnrealXu"
upstream-name: ue5-world-interaction
engine-pin: "Unreal Engine 5.7.4 and 5.8.4 (upstream targets 5.6-5.8); differences listed below"
---

> **Źródło / Source:** `ue5-world-interaction` from https://github.com/UnrealXu/UnrealEngine5-Skills (commit `c21bb876a128a7c06e2782769bda524a3301aa99`) - **MIT**, Copyright (c) 2026 UnrealXu. Licence text: `docs/third-party-licenses/LICENSE-UnrealXu-UnrealEngine5-Skills-MIT.txt`; notice: `THIRD_PARTY_NOTICES.md`. Changes for CCGS: name `ue-world-interaction-pickups`, CCGS frontmatter (`owners`, `source`, `license`, `engine-pin`), line endings and BOM normalised, this header, the availability section and the contract block; the upstream body below is unchanged. Upstream targets UE 5.6-5.8; CCGS checked identifier presence in both installed trees, not behaviour.
> **Właściciele / owners:** gameplay-programmer, level-designer, network-programmer

## CCGS: availability per engine pin (5.7.4 / 5.8.4)

Identifier check (2026-11-17): every C++-style identifier in code spans of this skill and its references was looked up, read-only, in the source and plugin trees (Marketplace and ThirdParty excluded) of the installed UE 5.7.4 and UE 5.8.4 engines. Presence of a name is not proof that its signature or behaviour is the same on both lines; behaviour NOT verified against an install.

| Result | Count | Identifiers |
|---|---|---|
| In both 5.7.4 and 5.8.4 | 7 | (not listed) |
| Only in 5.8.4 - do not use on a 5.7 pin | 0 | none |
| Only in 5.7.4 (removed/renamed in 5.8) | 0 | none |
| In neither tree (example/project names or non-engine) | 0 | none |

On a 5.7 pin (`project.yaml` `engine.version: "5.7"`): treat anything in the *Only in 5.8.4* row as `NOT ASSESSED - not available on the 5.7.4 pin`; anything else still needs a compile on the pinned engine before it counts. Cross-references to other upstream skills map to the CCGS skills listed in "CCGS related skills" below (see `docs/UE_SKILLS_IMPORTED.md`).

**CCGS related skills:** `ue-physics-chaos`, `ue-cpp-actor-components`, `plugin-narrativeinventory-server-items`, `ue-replication-audit`

---

# Quick Start
- Define interaction model: overlap-driven, trace-driven, or explicit use key.
- Define actor set: pickup actor, optional spawner, optional visual mapping data asset.
- Output runtime state transitions from spawn to interaction resolution.

# API Anchors (UE5.6-UE5.8)
- Detection anchors:
  - `USphereComponent`, `UBoxComponent`
  - `UPrimitiveComponent::OnComponentBeginOverlap`
  - `UPrimitiveComponent::OnComponentEndOverlap`
  - `FHitResult`
- Trace anchors:
  - `UWorld::LineTraceSingleByChannel(...)`
  - `UWorld::SweepSingleByChannel(...)`
  - `UKismetSystemLibrary::SphereTraceSingle(...)`
- Lifecycle anchors:
  - `AActor::SetActorHiddenInGame(...)`
  - `AActor::SetActorEnableCollision(...)`
  - `AActor::Destroy(...)`
  - `AActor::SetActorTickEnabled(...)`
- Networking anchors:
  - server authority validation for interaction success
  - replicated result state for client feedback

# Interaction Stage Contract
- Every interaction feature must define:
  - Detection source (overlap/trace/use-key)
  - Eligibility checks (distance, tags, inventory/capacity, authority)
  - Success and failure result payloads
  - Feedback path (VFX/SFX/UI)
  - Post-interaction lifecycle policy (destroy/disable/cooldown/respawn)
- If any item is missing, interaction behavior is underspecified.

# Workflow
## 1) Actor and Component Setup
- Build root + collision + visual components with explicit collision channels.
- Define default states (`active`, `cooldown`, `consumed`) and replication needs.
- Keep collision shape and bounds aligned with intended interaction distance.

## 2) Detection Path
- Overlap model: bind begin/end overlap delegates on collision component.
- Trace model: run line/sphere traces on input request and validate hit actor/component.
- Keep detection deterministic by explicit channels/profiles.

## 3) Eligibility and Authority
- Validate target state, range, actor validity, and gameplay conditions.
- In multiplayer, validate success on server before mutating shared state.
- Return structured failure reason on rejection.

## 4) Resolve Interaction
- On success: apply effect (grant item, trigger state change, start cooldown).
- On failure: keep state stable and emit reason-specific feedback.
- Prevent re-entrant execution during in-progress resolution.

## 5) Feedback Path
- Emit VFX/SFX/UI feedback for both success and failure paths.
- Separate cosmetic-only effects from authoritative gameplay mutations.
- Keep feedback idempotent for repeated client updates.

## 6) Lifecycle and Cleanup
- Choose lifecycle explicitly: destroy, hide+disable collision, or reuse via respawn timer.
- If spawner exists, track spawned instances and cleanup on reset/despawn.
- Disable tick for dormant interaction actors when not needed.

# Constraints
- Keep interaction validation server-authoritative in multiplayer.
- Ensure collision channels and trace responses are explicit.
- Keep spawner randomization deterministic when reproducibility is needed.
- Avoid hidden side effects in `Tick` without clear need.
- Do not destroy actors before broadcasting required success/failure feedback.
- Keep overlap and trace paths functionally equivalent when both are enabled.

# Failure Handling
- Symptom: overlap never triggers.
  - Locate: collision enabled state, overlap flags, collision channel responses.
  - Fix: enable overlap generation, set proper channel responses, verify component bounds.
- Symptom: trace path misses obvious targets.
  - Locate: trace channel/profile and ignore actor list.
  - Fix: align trace channel/profile and reduce self/owner ignore misuse.
- Symptom: interaction triggers multiple times.
  - Locate: missing in-progress guard and duplicated delegate bindings.
  - Fix: add state guard and ensure single bind per component.
- Symptom: client sees success but server rejects.
  - Locate: authority checks and RPC validation path.
  - Fix: move final validation to server and replicate authoritative result.
- Symptom: consumed pickup remains interactable.
  - Locate: lifecycle state and collision disable logic.
  - Fix: disable collision/interaction immediately after confirmed success.
- Symptom: spawned interactables leak over time.
  - Locate: spawner bookkeeping and reset cleanup path.
  - Fix: track spawned instances and destroy/disable stale instances on respawn cycle.
- Symptom: frame spikes near dense interaction areas.
  - Locate: per-frame trace/overlap workload and unnecessary ticking.
  - Fix: reduce polling frequency, gate traces by input/distance, disable idle tick.

# Interaction Authority Ops
- Use server-validated interaction resolution for shared gameplay effects.
- Use client-side prediction only for cosmetic feedback when acceptable.
- Replicate result state, not raw input spam.
- Keep cooldown/timer ownership on authority side for deterministic multiplayer behavior.

# UE5.6-UE5.8 Compatibility Notes
- Overlap, trace, and actor lifecycle APIs listed above are stable across UE5.6-UE5.8.
- Prefer explicit collision profile/channel configuration across all supported versions.

# Escalation
- Escalate when design requires persistent world state synchronization across sessions.
- Escalate when system must integrate with GAS ability targeting rules.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when pickups, spawners or other interactive world actors with overlap, trace or use-key detection are built.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Apply the "1) Actor and Component Setup" section where the task touches it
3. Apply the "2) Detection Path" section where the task touches it
4. Apply the "3) Eligibility and Authority" section where the task touches it
5. Apply the "4) Resolve Interaction" section where the task touches it
6. Apply the "5) Feedback Path" section where the task touches it
7. Apply the "6) Lifecycle and Cleanup" section where the task touches it
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER decide interaction success on the client; the server validates and replicates the result.
- NEVER destroy and respawn actors for frequent pickups when disabling and re-enabling is enough.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a PIE log (listen server plus client) showing detection, eligibility result, success/failure feedback and the lifecycle step for each interaction type.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Detection, eligibility, result, feedback and lifecycle defined
- [ ] Server-authoritative result
- [ ] Respawn or cooldown tested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers checked in both trees: 7; 0 only in 5.8.4 (see the table above). |
| 5.8.4 | Within the upstream range; 0 identifiers only in 5.7.4 (removed or renamed in 5.8). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER use the identifiers listed as "Only in 5.8.4" above (none found); the upstream text targets UE 5.6-5.8.
- 5.8.4: identifiers only in 5.7.4 (removed or renamed): none found.

### 8. Sources

- UnrealXu/UnrealEngine5-Skills `ue5-world-interaction` (MIT, Copyright (c) 2026 UnrealXu), https://github.com/UnrealXu/UnrealEngine5-Skills - licence: `docs/third-party-licenses/LICENSE-UnrealXu-UnrealEngine5-Skills-MIT.txt`.
- https://github.com/UnrealXu/UnrealEngine5-Skills
- Repository: `docs/UE_SKILLS_IMPORTED.md`
<!-- skill-contract:end -->

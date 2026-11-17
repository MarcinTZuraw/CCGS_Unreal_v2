---
name: ue-pcg-building-shape-grammar
description: "Use when PCG graphs generate buildings: lot inputs, filters, footprint transforms, Shape Grammar subdivision (GrammarSelection), mesh vs actor output and runtime refresh. MIT-adapted (UnrealXu)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, tools-programmer, level-designer]
source: https://github.com/UnrealXu/UnrealEngine5-Skills
license: MIT
copyright: "Copyright (c) 2026 UnrealXu"
upstream-name: ue5-pcg-building
engine-pin: "Unreal Engine 5.7.4 and 5.8.4 (upstream targets 5.6-5.8); differences listed below"
---

> **Źródło / Source:** `ue5-pcg-building` from https://github.com/UnrealXu/UnrealEngine5-Skills (commit `c21bb876a128a7c06e2782769bda524a3301aa99`) - **MIT**, Copyright (c) 2026 UnrealXu. Licence text: `docs/third-party-licenses/LICENSE-UnrealXu-UnrealEngine5-Skills-MIT.txt`; notice: `THIRD_PARTY_NOTICES.md`. Changes for CCGS: name `ue-pcg-building-shape-grammar`, CCGS frontmatter (`owners`, `source`, `license`, `engine-pin`), line endings and BOM normalised, this header, the availability section and the contract block; the upstream body below is unchanged. Upstream targets UE 5.6-5.8; CCGS checked identifier presence in both installed trees, not behaviour.
> **Właściciele / owners:** world-builder, tools-programmer, level-designer

## CCGS: availability per engine pin (5.7.4 / 5.8.4)

Identifier check (2026-11-17): every C++-style identifier in code spans of this skill and its references was looked up, read-only, in the source and plugin trees (Marketplace and ThirdParty excluded) of the installed UE 5.7.4 and UE 5.8.4 engines. Presence of a name is not proof that its signature or behaviour is the same on both lines; behaviour NOT verified against an install.

| Result | Count | Identifiers |
|---|---|---|
| In both 5.7.4 and 5.8.4 | 23 | (not listed) |
| Only in 5.8.4 - do not use on a 5.7 pin | 0 | none |
| Only in 5.7.4 (removed/renamed in 5.8) | 0 | none |
| In neither tree (example/project names or non-engine) | 0 | none |

Upstream says the runtime refresh API differs per pin: 5.7 `RefreshRuntimeGenComponent`/`RefreshAllRuntimeGenComponents`, 5.8 `RefreshRuntimeGenExecutionSource`/`RefreshAllRuntimeGenExecutionSources`/`DirtyRuntimeGenExecutionSources`; checked in the installed trees (2026-11-17): `RefreshRuntimeGenExecutionSource`, `RefreshAllRuntimeGenExecutionSources` and `DirtyRuntimeGenExecutionSources` exist only in 5.8.4; `RefreshRuntimeGenComponent`, `RefreshAllRuntimeGenComponents`, `CleanupLocalComponentsImmediate`, `GrammarSelection` and `IPCGGraphExecutionSource` exist in both (the component-named calls are still present in 5.8.4).

On a 5.7 pin (`project.yaml` `engine.version: "5.7"`): treat anything in the *Only in 5.8.4* row as `NOT ASSESSED - not available on the 5.7.4 pin`; anything else still needs a compile on the pinned engine before it counts. Cross-references to other upstream skills map to the CCGS skills listed in "CCGS related skills" below (see `docs/UE_SKILLS_IMPORTED.md`).

**CCGS related skills:** `ue-pcg-framework`, `ue-pcg-graph-authoring`, `ue-pcg-runtime-generation`, `ue-pcg-partitioned-world`

---

# Quick Start
- Define generation target: blockout towers, modular facades, or lot-based building sets.
- Define deterministic inputs: lot splines/points, district tags, style preset, and seed.
- Define runtime mode: static bake, on-demand, or runtime scheduled generation.
- Define output mode: Static Mesh instances first, Spawn Actor only for interactive/stateful parts.

# API Anchors (UE5.6-UE5.8)
- Runtime trigger and radii live on `UPCGComponent`:
  - `EPCGComponentGenerationTrigger::GenerateAtRuntime`
  - `bOverrideGenerationRadii`, `GenerationRadii`, `SchedulingPolicyClass`, `SchedulingPolicy`
  - `GenerateLocal(...)`, `Cleanup(...)`
- Runtime scheduler refresh lives on `UPCGSubsystem`:
  - UE5.6/UE5.7: `RefreshRuntimeGenComponent(...)`, `RefreshAllRuntimeGenComponents(...)`
  - UE5.8: `RefreshRuntimeGenExecutionSource(...)`, `RefreshAllRuntimeGenExecutionSources(...)`
  - UE5.8 deferred refresh: `DirtyRuntimeGenExecutionSources(...)`
  - Shared cleanup API: `CleanupLocalComponentsImmediate(...)`
- Output selection anchor classes:
  - `UPCGStaticMeshSpawnerSettings` for high-count rendering
  - `UPCGSpawnActorSettings` for interactive/stateful outputs
- Shape Grammar anchor classes:
  - `UPCGSubdivisionBaseSettings::GrammarSelection`
  - Do not rely on deprecated grammar fields (`bGrammarAsAttribute_DEPRECATED`, `Grammar_DEPRECATED`)

# Graph Stage Contract
- Every stage must explicitly declare:
  - Input data type (`EPCGDataType` or asset source)
  - Core node/classes (minimum two)
  - Required parameters (seed, tags, ranges, radii, or style keys)
  - Output data type
  - Debug method (node-level checks, debug node, or log/assert path)
- If a stage cannot satisfy these five items, treat the graph design as incomplete.

# Workflow
## 1) Input
- Input data type: actor/spline/point sources.
- Core node/classes: `UPCGDataFromActorSettings`, `UPCGGetActorPropertySettings`, `UPCGCreatePointsSettings`.
- Required parameters: lot tag filters, district/style tags, seed source, source bounds.
- Output: normalized lot point or spline data with stable ordering.
- Debug method: run `UPCGDebugSettings` after input stage and verify point count and bounds.

## 2) Filter
- Input data type: point/spline data from Input stage.
- Core node/classes: `UPCGAttributeFilteringSettings`, `UPCGDensityFilterSettings`, `UPCGFilterByTagSettings`.
- Required parameters: slope range, exclusion tags, min lot area/width, occupancy constraints.
- Output: only buildable lots/candidates.
- Debug method: compare candidate count before/after filter and inspect rejected tag distribution.

## 3) Transform
- Input data type: filtered buildable candidates.
- Core node/classes: `UPCGCopyPointsSettings`, `UPCGCreateSplineSettings`, `UPCGApplyScaleToBoundsSettings`.
- Required parameters: floor height, pivot convention, facade orientation basis, local axes.
- Output: footprint transforms and per-floor transforms.
- Debug method: inspect transform axes and floor index attributes on output points.

## 4) Grammar
- Input data type: segment/spline/point data from Transform stage.
- Core node/classes: `UPCGSubdivideSplineSettings`, `UPCGSubdivideSegmentSettings`, `UPCGSelectGrammarSettings`.
- Required parameters: `GrammarSelection`, module size limits, style-based grammar key mapping.
- Output: grammar-resolved module placements/attributes.
- Debug method: use `UPCGPrintGrammarSettings` for grammar parse and token validation.
- Rule: use `GrammarSelection` only; avoid deprecated grammar fields.

## 5) Output
- Input data type: grammar-resolved placements.
- Core node/classes: `UPCGStaticMeshSpawnerSettings`, `UPCGSpawnActorSettings`, `UPCGCreateTargetActor`.
- Required parameters:
  - Static path: mesh selector, instance packer, ISM/HISM policy.
  - Actor path: actor class, spawn attributes, state/interaction requirements.
- Output: rendered buildings and optional interactive building elements.
- Debug method: split output by layer/tag and validate per-layer counts.
- Default policy: prefer Static Mesh Spawner; use Spawn Actor only when stateful behavior is required.

## 6) Validate
- Input data type: final spawned result and runtime generation state.
- Core node/classes: `UPCGDebugSettings`, `UPCGComponent`, `UPCGSubsystem`.
- Required parameters: expected cell bounds, max per-update spawn budget, nav/collision expectations.
- Output: pass/fail signals and fix actions.
- Debug method: run staged checks for overlap, navigation impact, per-cell generation time, and deterministic replay.

# Constraints
- Keep the main pipeline compatible with UE5.6-UE5.8 unless a version-specific note is required.
- Runtime generation must explicitly set:
  - `GenerationTrigger = GenerateAtRuntime`
  - explicit `GenerationRadii` (do not rely on implicit defaults)
  - explicit `SchedulingPolicyClass` for predictable scheduler behavior
- Prefer ISM/HISM style output for large counts; avoid spawning heavyweight actors for each small part.
- Keep runtime generation bounds explicit to avoid uncontrolled world-wide regeneration.
- Avoid hidden dependency on editor-only data when runtime generation is expected.
- Treat World Partition boundaries as hard constraints for runtime scopes.

# Failure Handling
- Symptom: no buildings spawn.
  - Locate: Input stage output count, source bounds, lot tags.
  - Fix: verify source actor/spline ingestion and lot filter tags; confirm non-empty candidate set.
- Symptom: output exists in editor preview but not runtime.
  - Locate: `GenerationTrigger` and runtime radii/scheduling settings.
  - Fix: set `GenerateAtRuntime`, radii override, and valid scheduling policy.
- Symptom: runtime update regenerates too wide an area.
  - Locate: runtime radii and generation source movement.
  - Fix: reduce generation/cleanup radii and tighten source bounds.
- Symptom: stale generated pieces remain after rules shrink.
  - Locate: cleanup path and local component lifecycle.
  - Fix: trigger cleanup with remove-components behavior and force local cleanup when needed.
- Symptom: heavy hitching during runtime generation.
  - Locate: points-per-cell, actor spawn count, per-update workload.
  - Fix: reduce per-cell complexity, cap actor spawns, move non-interactive parts to static mesh instances.
- Symptom: deterministic replay mismatch with same seed.
  - Locate: unstable upstream point ordering or non-seeded random branch.
  - Fix: normalize ordering before random selection and bind every stochastic path to explicit seed inputs.
- Symptom: facade grammar fails or produces empty modules.
  - Locate: grammar parse logs and module token mapping.
  - Fix: validate grammar string, module dictionary, and segment size constraints.
- Symptom: overlap and collision issues.
  - Locate: filter thresholds and final placement constraints.
  - Fix: add clearance/slope filters and occupancy rejection before output stage.
- Symptom: navmesh degradation around generated buildings.
  - Locate: collision profile and nav-affecting flags on spawned outputs.
  - Fix: split nav-affecting vs non-nav-affecting outputs and rebuild nav only where required.
- Symptom: runtime changes do not apply after parameter edits.
  - Locate: scheduler refresh flow.
  - Fix: request runtime scheduler refresh for the modified component or all runtime components.

# Runtime Scheduler Ops
- Use component refresh when one runtime component changed style/radii/scheduling inputs.
- Use global refresh when style/global rules changed for many runtime components.
- Use immediate local cleanup when bounds shrink or partition ownership changed.
- After cleanup, trigger local regeneration only for affected runtime scope.

# UE5.6-UE5.8 Compatibility Notes
- Core runtime trigger and grammar APIs above are stable in UE5.6-UE5.8.
- UE5.8 adds non-destructive manual editing and complex metadata attribute values; treat these as optional 5.8 capabilities rather than requirements for cross-version graphs.
- Header path difference for subsystem:
  - UE5.6 commonly uses `Public/PCGSubsystem.h`
  - UE5.7/UE5.8 use `Public/Subsystems/PCGSubsystem.h` and include `Subsystems/PCGSubsystem.h`
- UE5.8 deprecates component-named scheduler refresh calls. Use the `IPCGGraphExecutionSource`-based APIs in 5.8 code; retain the component-based calls only for 5.6/5.7 branches.

# Escalation
- Escalate when architecture requires custom C++ PCG elements or engine plugin extension.
- Escalate when city-scale generation must be integrated with World Partition streaming policy.
- Escalate when generated layout must be synchronized with save/load or multiplayer authority rules.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG graph generates modular buildings, facades or lots, or Shape Grammar subdivision is used.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Apply the "1) Input" section where the task touches it
3. Apply the "2) Filter" section where the task touches it
4. Apply the "3) Transform" section where the task touches it
5. Apply the "4) Grammar" section where the task touches it
6. Apply the "5) Output" section where the task touches it
7. Apply the "6) Validate" section where the task touches it
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use the deprecated grammar fields (`Grammar_DEPRECATED`, `bGrammarAsAttribute_DEPRECATED`).
- NEVER call the 5.8 execution-source refresh functions on a 5.7.4 pin, or the 5.7 component-named ones in new 5.8 code.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a PCG debug capture or log per stage (input, filter, transform, grammar, output) with point counts, the same seed producing the same result twice, and a `stat pcg` / Insights capture for runtime generation.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every stage declares input, nodes, parameters, output and debug method
- [ ] Deterministic seed replay passes
- [ ] Static mesh output preferred over actors

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers checked in both trees: 23; 0 only in 5.8.4 (see the table above). |
| 5.8.4 | Within the upstream range; 0 identifiers only in 5.7.4 (removed or renamed in 5.8). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER use the identifiers listed as "Only in 5.8.4" above (none found); the upstream text targets UE 5.6-5.8.
- 5.8.4: identifiers only in 5.7.4 (removed or renamed): none found.

### 8. Sources

- UnrealXu/UnrealEngine5-Skills `ue5-pcg-building` (MIT, Copyright (c) 2026 UnrealXu), https://github.com/UnrealXu/UnrealEngine5-Skills - licence: `docs/third-party-licenses/LICENSE-UnrealXu-UnrealEngine5-Skills-MIT.txt`.
- https://github.com/UnrealXu/UnrealEngine5-Skills
- Repository: `docs/UE_SKILLS_IMPORTED.md`
<!-- skill-contract:end -->

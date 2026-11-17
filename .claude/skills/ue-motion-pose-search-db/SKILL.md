---
name: ue-motion-pose-search-db
description: "MUST use when a Pose Search schema, feature channels or database is authored or indexed with a CCGS_MOTION POSEDB line. Overview in ue-motion-matching. Game Animation Sample is a pochodny_od_producenta citation only, never copied."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, gameplay-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Animation assets (official Pose Search schema, channels and indexed database). Complements `ue-motion-matching` (overview only).

# Pose Search databases, schemas and channels

`ue-motion-matching` describes the Motion Matching workflow at overview level and does not emit a hard proof line. This skill is the producer pass: a `UPoseSearchSchema` with one or more `UPoseSearchFeatureChannel` entries, a `UPoseSearchDatabase` that indexes animation, and a play or query through `FAnimNode_MotionMatching` (optionally with `FAnimNode_PoseSearchHistoryCollector` and `FPoseSearchQueryTrajectory`). `UPoseSearchNormalizationSet` exists on both pins when normalization is in scope.

The official plugin is `PoseSearch` (`Engine/Plugins/Animation/PoseSearch/PoseSearch.uplugin`). It is `EnabledByDefault` false and not marked beta on 5.7.4 or 5.8.4. Enable it only after sign-off, a lock, and "May I write this to [path]?". Do not require Experimental `MovieScenePoseSearchTracks`, `MotionTrajectory`, or `UAFPoseSearch` for a basic database proof.

Epic's Game Animation Sample is not in the official engine trees checked for this skill. If the owner already has that sample, it may be cited as `pochodny_od_producenta` only. Never copy its assets, graphs or source into the project, and never make the sample a requirement for PASS.

5.8-only CVars such as `a.MotionMatch.RequestAsyncBuildIndexOnPostLoad` and `a.MotionMatch.UseRawAnimationData` must not be required on 5.7.4. 5.7-only `a.MotionMatch.PartialKeyHashesMode` must not be required on 5.8.4. Shared helpers include `a.MotionMatch.ReindexAllReferencedDatabases`.

On 5.7.4 the proof host uses `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION POSEDB pin=<5.7.4|5.8.4> schema=<name> db=<name> channels=<int> index=<0|1>`

FAIL if the line is missing, if `channels` is 0, or if `index` is 0 when the database was supposed to be indexed.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `PoseSearch` (`EnabledByDefault` false) | available | available |
| `UPoseSearchSchema`, `UPoseSearchFeatureChannel`, `UPoseSearchDatabase` | available | available |
| `FAnimNode_MotionMatching`, `FAnimNode_PoseSearchHistoryCollector`, `FPoseSearchQueryTrajectory` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Pose Search schema, feature channel set or database must be authored or indexed and must emit `CCGS_MOTION POSEDB`. Do NOT use it for: the Motion Matching overview or Chooser mention (`ue-motion-matching`); Chooser table evaluation (`ue-motion-chooser`); copying Game Animation Sample content; IK retarget (`ue-ik-retargeting`, `ue-ik-rig-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the skeleton, the schema, the required feature channels, the animation set for the database, and whether the index must already exist.
3. Confirm plugin `PoseSearch` on this pin and that it is enabled (it is not enabled by default). Do not require Experimental Pose Search companion plugins for this proof.
4. Record the official types: `UPoseSearchSchema`, each `UPoseSearchFeatureChannel`, and `UPoseSearchDatabase`. Index the database on this pin. Do not copy Game Animation Sample assets; a `pochodny_od_producenta` citation is optional and never required for PASS.
5. Run a query or `FAnimNode_MotionMatching` pass on the host. On 5.7.4 use `-RenderOffScreen`. Capture `CCGS_MOTION POSEDB`. FAIL if `channels` is 0 or `index` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION POSEDB` line is missing or when a written FAIL threshold is crossed.
- NEVER copy Game Animation Sample assets, graphs or source; cite it only as `pochodny_od_producenta` when the sample is already present.
- NEVER require 5.8-only CVars such as `a.MotionMatch.UseRawAnimationData` on 5.7.4, or 5.7-only `a.MotionMatch.PartialKeyHashesMode` on 5.8.4.
- NEVER treat an overview from `ue-motion-matching` as a substitute for the `CCGS_MOTION POSEDB` line.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, schema and database paths, channel count, index evidence, the launch command, and a `CCGS_MOTION POSEDB pin=... schema=... db=... channels=... index=...` line.
- FAIL if the line is missing, if `PoseSearch` was not enabled, if `channels` is 0, if `index` is 0, or if Game Animation Sample content was copied.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `PoseSearch` is enabled (not default)
- [ ] Schema, channels and database use the official types
- [ ] Database index is present (`index=1`)
- [ ] Game Animation Sample was not copied
- [ ] Pin-foreign MotionMatch CVars were not required
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION POSEDB` is in the log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `PoseSearch` is present and off by default. Schema, channel, database and `FAnimNode_MotionMatching` types were found. A live index/query was not executed in this staging pass. |
| 5.8.4 | The same plugin and types are present. Additional 5.8-only MotionMatch CVars exist and must not be required on 5.7.4. A live index/query was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before the node runs. Requiring `a.MotionMatch.UseRawAnimationData` fails this pin.
- 5.8.4: `a.MotionMatch.PartialKeyHashesMode` was not found on this pin. Do not keep it in a shared script.
- Both pins: an empty schema (zero channels) or a database that never finished indexing is FAIL, not a tool bug.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/PoseSearch/PoseSearch.uplugin` and the Pose Search Runtime sources for schema, database and `FAnimNode_MotionMatching`.
<!-- skill-contract:end -->

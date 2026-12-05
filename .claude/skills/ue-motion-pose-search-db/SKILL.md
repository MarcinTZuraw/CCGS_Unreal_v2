---
name: ue-motion-pose-search-db
description: "MUST use when a Pose Search schema, feature channels or database is authored or indexed with a CCGS_MOTION POSEDB line. Overview in ue-motion-matching. Game Animation Sample is a pochodny_od_producenta citation only, never copied."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, gameplay-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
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

## Execution pack: modules, Blueprint, data, Python, tests, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `PoseSearch` (runtime), `PoseSearchEditor` | same | `Engine/Plugins/Animation/PoseSearch/Source/*/*.Build.cs` |
| Blueprint on `UPoseSearchLibrary` | `MotionMatch`, `IsAnimationAssetLooping`, `GetDatabaseTags` | same plus `GetActor`, `GetActorForRole`, `OverridePoseHistoryFromOwningMesh`, `ClearPoseSearchDatabasesManagement` | `PoseSearch/PoseSearchLibrary.h` |
| Blueprint on `UPoseSearchDatabase` | `GetNumAnimationAssets`, `GetAnimationAsset` | same | `PoseSearch/PoseSearchDatabase.h` |
| Schema data | `SampleRate`, `Skeletons`, `Channels`, `DataPreprocessor`, `NumberOfPermutations` (EditAnywhere) | same | `PoseSearch/PoseSearchSchema.h` |
| Database data | `Schema`, `Tags`, `NormalizationSet` (EditAnywhere, BlueprintReadOnly), `PoseSearchMode`, cost biases; `AnimationAssets_DEPRECATED` replaced by `DatabaseAnimationAssets` | same plus `ContinuingContextInteractionCostBias` | `PoseSearch/PoseSearchDatabase.h` |
| Engine automation tests | none in the plugin | none in the plugin | plugin sources |

C++ uses the `PoseSearch` module in `PublicDependencyModuleNames` only when project code calls the library; an Animation Blueprint with the Motion Matching node needs no project module. `DatabaseAnimationAssets` has no editor or Blueprint flag, so scripts count assets with `GetNumAnimationAssets`, never by reading the array.

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/PoseSearch", "PoseSearchDatabase")):
    db = a.get_asset()
    schema = db.get_editor_property("schema")
    channels = len(schema.get_editor_property("channels")) if schema else 0
    rate = schema.get_editor_property("sample_rate") if schema else 0
    unreal.log("CCGS_POSEDB_AUDIT pin={} db={} schema={} channels={} assets={} sample_rate={}".format(
        pin, a.package_name, schema.get_name() if schema else "NONE", channels, db.get_num_animation_assets(), rate))
```

FAIL when a database has `schema=NONE`, `channels=0` or `assets=0`. The runtime proof stays the `CCGS_MOTION POSEDB` line above.

Tests: the plugin has no engine automation tests on either pin, so a filter such as `PoseSearch` returns zero tests and proves nothing. The project test is a Functional Test or PIE run that plays the Motion Matching node and logs the `CCGS_MOTION POSEDB` line with `index=1`.

Genre profiles (from `.claude/docs/genres/genres.json`, systems that list `ue-motion-matching`):

| Genre | System | What the database must cover |
|---|---|---|
| `tpp_action` | Third-person locomotion | idle, starts, stops, pivots and loops for every gait the design names |
| `sports` | Athlete animation | the athlete moves named in the design, with tags per move set |

Other genres use a database only when their design document asks for motion matching.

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
- [ ] The Python audit (or the editor) shows every database with a schema, at least one channel and at least one animation asset
- [ ] No code or script reads `AnimationAssets_DEPRECATED`; asset counts come from `GetNumAnimationAssets`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `PoseSearch` is present and off by default. Schema, channel, database and `FAnimNode_MotionMatching` types were found. A live index/query was not executed in this staging pass. |
| 5.8.4 | The same plugin and types are present. Additional 5.8-only MotionMatch CVars exist and must not be required on 5.7.4. A live index/query was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before the node runs. Requiring `a.MotionMatch.UseRawAnimationData` fails this pin.
- 5.8.4: `a.MotionMatch.PartialKeyHashesMode` was not found on this pin. Do not keep it in a shared script.
- Both pins: an empty schema (zero channels) or a database that never finished indexing is FAIL, not a tool bug.
- 5.7.4: `UPoseSearchLibrary::GetActor`, `GetActorForRole`, `OverridePoseHistoryFromOwningMesh` and `ClearPoseSearchDatabasesManagement` do not exist; they are 5.8.4 additions.
- Both pins: the plugin ships no engine automation tests; a test filter that returns zero tests is NOT ASSESSED, not PASS.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/PoseSearch/PoseSearch.uplugin` and the Pose Search Runtime sources for schema, database and `FAnimNode_MotionMatching`.
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Animation/PoseSearch/Source/Runtime/Public/PoseSearch/PoseSearchDatabase.h`, `PoseSearchSchema.h`, `PoseSearchLibrary.h`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->

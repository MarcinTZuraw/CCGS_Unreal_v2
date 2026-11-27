---
name: ue-aiinp-nne-denoiser
description: "MUST use when NNE Denoiser settings or assets are selected and proven with a CCGS_AIINP NNEDENOISE line (UNNEDenoiserSettings; CVars NNEDenoiser.Runtime.Type / .Name). Complements ue-aiinp-nne-runtime; not gameplay inference."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Rendering / performance (official NNE Denoiser developer settings). Complements `ue-aiinp-nne-runtime` (gameplay/model NNE inference) and `ue-insights-profile` (generic Insights, not denoiser settings).

# NNE Denoiser settings and assets

Plugin `NNEDenoiser` is present on both pins: `IsBetaVersion: true`, `IsExperimentalVersion: false`, `EnabledByDefault: true`. It is Beta (present-but-limited), not Experimental and not absent.

Owning types (both pins, public headers under `Engine/Plugins/NNE/NNEDenoiser/Source/NNEDenoiser/Public`):

- `UNNEDenoiserSettings` is declared in `NNEDenoiserSettings.h` as `class UNNEDenoiserSettings : public UDeveloperSettingsBackedByCVars`.
- `UNNEDenoiserAsset` is declared in `NNEDenoiserAsset.h` as `class UNNEDenoiserAsset : public UDataAsset`.
- `EDenoiserRuntimeType` is a plain `UENUM` (not `enum class`) with values `CPU`, `GPU`, `RDG`. Quote those tokens exactly.

Settings fields (exact CVar names from the UPROPERTY meta, case-sensitive):

- `DenoiserAsset` — `TSoftObjectPtr<UNNEDenoiserAsset>`
- `RuntimeType` — backed by console variable `NNEDenoiser.Runtime.Type`
- `RuntimeName` — backed by console variable `NNEDenoiser.Runtime.Name`

`TemporalDenoiserAsset` (`TSoftObjectPtr<UNNEDenoiserTemporalAsset>`) is present in the header but commented as currently not used and hidden. Describe it as present-but-limited (unused/hidden), not absent.

`RDG` is a valid enum value; the `NNERuntimeRDG` plugin itself is Experimental. Selecting `RDG` does not make that runtime a production requirement.

Do not require Private classes such as those in `NNEDenoiser.h` under Private. This is not `UE::NNE::GetRuntime` gameplay inference.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP NNEDENOISE pin=<5.7.4|5.8.4> asset=<path|-> type=<CPU|GPU|RDG> cvar=NNEDenoiser.Runtime.Type set=<0|1>`

FAIL if the line is missing, if the CVar was misspelled, if `UNNEDenoiserSettings` was not the settings owner, if `TemporalDenoiserAsset` was called absent, or if this was used as a gameplay `GetRuntime` proof.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set NNE Denoiser via UNNEDenoiserSettings (UDeveloperSettingsBackedByCVars) with DenoiserAsset <ASSET> and CVars NNEDenoiser.Runtime.Type / NNEDenoiser.Runtime.Name. EDenoiserRuntimeType values are CPU, GPU, RDG. Treat TemporalDenoiserAsset as present-but-limited (unused/hidden), not absent. The plugin is Beta and EnabledByDefault true. Emit CCGS_AIINP NNEDENOISE and FAIL if a CVar is misspelled.`
2. `Leave gameplay NNE GetRuntime / CreateModelCPU to ue-aiinp-nne-runtime. Leave Insights captures to ue-insights-profile.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official NNE Denoiser settings or assets must be selected and emit `CCGS_AIINP NNEDENOISE`. Do NOT use it for: NNE gameplay inference (`ue-aiinp-nne-runtime`), or generic Insights captures (`ue-insights-profile`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the denoiser asset and the requested `EDenoiserRuntimeType` / runtime name.
3. Confirm `UNNEDenoiserSettings` and the exact CVars `NNEDenoiser.Runtime.Type` and `NNEDenoiser.Runtime.Name` on this pin. Treat the plugin as Beta. Treat `TemporalDenoiserAsset` as present-but-limited, not absent.
4. After a lock and "May I write this to [paths]?", change only approved settings. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP NNEDENOISE`. FAIL if the CVar spelling is wrong or the settings class was mis-owned.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER misspell the CVars; the registered names are `NNEDenoiser.Runtime.Type` and `NNEDenoiser.Runtime.Name`.
- NEVER describe `TemporalDenoiserAsset` as absent; it is present and marked unused/hidden.
- NEVER require Private denoiser implementation headers as the public API.
- NEVER use this skill as a `UE::NNE::GetRuntime` gameplay inference proof.

### 4. Definition of Done (evidence required)

- Required evidence: the settings class, the asset path, the exact CVar names, and a `CCGS_AIINP NNEDENOISE pin=... asset=... type=<CPU|GPU|RDG> cvar=NNEDenoiser.Runtime.Type set=<0|1>` line.
- FAIL if the line is missing, a CVar was misspelled, the settings owner was wrong, `TemporalDenoiserAsset` was called absent, or this was used as a gameplay NNE proof.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Settings owner is `UNNEDenoiserSettings`
- [ ] CVars quoted as `NNEDenoiser.Runtime.Type` and `NNEDenoiser.Runtime.Name`
- [ ] `EDenoiserRuntimeType` values are `CPU`, `GPU`, `RDG` (plain UENUM)
- [ ] Plugin treated as Beta, EnabledByDefault true

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `NNEDenoiser` (Beta, enabled by default), `UNNEDenoiserSettings`, `UNNEDenoiserAsset` and the two CVars are present. A live denoiser bind was not executed in this staging pass. |
| 5.8.4 | The same plugin, types and CVars are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `EDenoiserRuntimeType` is a plain `UENUM`, not `enum class`; values are `CPU`, `GPU`, `RDG`.
- `NNEDenoiser.Runtime.Type` is the registered CVar; do not invent `nne.denoiser.type`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/NNE/NNEDenoiser/NNEDenoiser.uplugin`
- `Engine/Plugins/NNE/NNEDenoiser/Source/NNEDenoiser/Public/NNEDenoiserSettings.h`
- `Engine/Plugins/NNE/NNEDenoiser/Source/NNEDenoiser/Public/NNEDenoiserAsset.h`
<!-- skill-contract:end -->

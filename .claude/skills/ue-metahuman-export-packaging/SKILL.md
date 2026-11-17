---
name: ue-metahuman-export-packaging
description: "MUST use when MetaHuman characters are exported or packaged (5.8-only UMetaHumanCharacterExportBlueprintLibrary ExportDCC/ExportDNA; MetaHumanForMaya/Houdini; assemble-then-cook on 5.7.4). Complements ue-build-package."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, release-manager, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / release (export and packaging). Complements `ue-metahuman-creator` and `ue-build-package`.

# MetaHuman export and packaging

Creator unbaked-assembly authoring stays in `ue-metahuman-creator`. Generic cook/package stay in `ue-build-package`. This skill covers official MetaHuman export helpers and the pin split for packaging.

On 5.8.4 only, `UMetaHumanCharacterExportBlueprintLibrary` (`MetaHumanCharacterExportBlueprintLibrary.h`) declares `ExportDCC`, `ExportDNA`, `ExportGeometry`, `ExportMaterials`, and `ExportPosedDNA`. Official Python on 5.8.4 includes `examples/example_export_tools.py` and `test_export_tools.py`. Those types, methods, and example files are absent from the 5.7.4 Character Editor public tree and are forbidden on 5.7.4.

On 5.7.4 the in-engine path is: assemble through official Character APIs (`ue-metahuman-character-lods` / `BuildMetaHuman` / `Assemble` after confirming them), then cook and package with the project's official `ue-build-package` process. Do not invent a 5.7 `ExportDCC` function.

Marketplace DCC plugins present on both pins (folder names are pin-specific): `MetaHumanForMaya_5.7` / `MetaHumanForMaya_5.8` and `MetaHumanForHoudini_5.7` / `MetaHumanForHoudini_5.8`. They have no `EnabledByDefault` field (treat as not default). They are official Epic Marketplace/Fab plugins for DCC-side work, not a substitute for the 5.8 in-editor export library. Enable only after sign-off, a lock, and "May I write this to [path]?".

5.8.4 also has `EMetaHumanInstanceCookBehavior` on `MetaHumanInstance.h`. That enum is not available on 5.7.4.

Record the MetaHuman licence before any export or package leaves the project. UE-only use still applies to exported DNA and meshes used with Unreal.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMetaHumanCharacterExportBlueprintLibrary` (`ExportDCC`, `ExportDNA`, `ExportGeometry`, `ExportMaterials`, `ExportPosedDNA`) | not available | available (5.8-only) |
| Official `example_export_tools.py` | not available | available (5.8-only) |
| Marketplace `MetaHumanForMaya_*`, `MetaHumanForHoudini_*` | available (`_5.7` folder) | available (`_5.8` folder) |
| `EMetaHumanInstanceCookBehavior` | not available | available (5.8-only) |

## Proof

Export or package the written character set, then log `CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`. `count` is the official number of exported files or cooked characters in the plan. FAIL if a required export/package output is missing, if 5.8-only APIs were used on 5.7.4, if counts or time miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official MetaHuman characters are exported to DCC/DNA/geometry or packaged into a game build. Do NOT use it for: Creator unbaked material authoring (`ue-metahuman-creator`); generic cook steps with no MetaHuman pin split (`ue-build-package` alone); calling `ExportDCC` on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the characters, the export or package target (DCC, DNA, cook), and the `count` / `time_ms` thresholds.
3. On 5.8.4, use `UMetaHumanCharacterExportBlueprintLibrary` only after confirming it on this pin. On 5.7.4, assemble then cook via official packaging — do not call `ExportDCC` / `ExportDNA`.
4. If Maya or Houdini plugins are in scope, use the pin-matched Marketplace folder (`_5.7` or `_5.8`) after sign-off, a lock, and "May I write this to [path]?". Record the MetaHuman licence.
5. Run the export or package and emit `CCGS_MH`. On 5.7.4 use `-RenderOffScreen` if an editor host is required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `ExportDCC`, `ExportDNA`, `ExportGeometry`, `ExportMaterials`, or `ExportPosedDNA` on 5.7.4.
- NEVER use a 5.8 Marketplace folder on a 5.7.4 engine, or the reverse.
- NEVER ignore the MetaHuman licence for exported DNA, meshes, or packaged characters.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when required outputs are missing or when the `CCGS_MH` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the export or package command, the official output list, a licence note, and a `CCGS_MH` line against pre-written thresholds.
- FAIL if a required output is missing, if a 5.8-only API was used on 5.7.4, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] 5.7.4 used assemble-then-cook, not invented ExportDCC
- [ ] 5.8.4 export used official `UMetaHumanCharacterExportBlueprintLibrary` when in-editor export was in scope
- [ ] Marketplace Maya/Houdini folders matched the pin
- [ ] Licence was recorded before assets left the project
- [ ] Packaged characters still follow UE-only MetaHuman terms
- [ ] 5.7.4 used `-RenderOffScreen` when an editor host ran

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | No in-editor `UMetaHumanCharacterExportBlueprintLibrary`. Official path is assemble then cook. Marketplace Maya/Houdini `_5.7` plugins are present. A live export/package run was not executed in this staging pass. |
| 5.8.4 | Official export library and `example_export_tools.py` are present, plus Marketplace `_5.8` DCC plugins. A live export/package run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: following a 5.8 export tutorial that calls `ExportPosedDNA` will fail the pin. The `_5.8` Marketplace DCC plugin must not be enabled on 5.7.4.
- 5.8.4: `EMetaHumanInstanceCookBehavior` is not a substitute for a successful cook log. `ExportDCC` is not the same as `ExportDNA`.
- Both pins: exporting does not remove the MetaHuman licence. Shipping DNA or meshes into a non-Unreal toolchain still has to follow the current official terms — this skill does not restate them.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHumanCharacter trees and Marketplace MetaHumanForMaya / MetaHumanForHoudini folders on 2026-11-17.
- 5.8.4: `MetaHumanCharacterExportBlueprintLibrary.h`
<!-- skill-contract:end -->

---
name: plugin-kimodo-export-constraints
description: "Use when Sequencer key poses are exported with Kimodo Exporter (beta): ValidateSkeleton first, ExportSequenceToKimodo to SOMA-format JSON, error reporting via GetLastErrorMessage, and checking where solving happens before data leaves the PC."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, tools-programmer, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin KimodoExporter (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [KimodoExporter]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, tools]
  content_kinds: [animation, python]
  engine_574: "plugin installed (0.6.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (0.13.6); workflow NOT ASSESSED until run"
  trigger_keywords: ["Kimodo", "SOMA JSON", "motion generation", "ExportSequenceToKimodo", "ValidateSkeleton", "key poses"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `KimodoExporter`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Kimodo Exporter: exporting Sequencer key poses as motion constraints

Kimodo generates in-between motion from a few key poses. The exporter writes the constraints; a valid skeleton and a decision about where the data goes come first.

## What the plugin contains (read-only analysis)

- Beta plugin, Win64 only, modules UncookedOnly/Editor (`KimodoExporter`, `KimodoExporterEditor`); depends on ControlRig, IKRig, AnimationModifierLibrary. Interface `IKimodoExporter`: `ExportSequenceToKimodo`, `ValidateSkeleton`, `GetLastErrorMessage`. Where the motion solving runs (local or a service) must be checked before sending project animation.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Kimodo Exporter (Animotive, beta) 0.6.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Kimodo Exporter (Animotive, beta) 0.13.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Animotiva7ec6e436aeaV2/`. Descriptor comparison with 5.7 (2026-11-17): 5.8 adds the `KimodoExporterCommandlets` module and MeshModelingToolset dependency, drops `KimodoExporterTests`, and its description adds importing generated motion back onto the rig. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Animators block key poses and want generated in-betweens.

## When not to use

importing results (`plugin-kimodo-generate-import`), manual retargeting (`ue-ik-retargeting`).

## Workflow

1. Run `ValidateSkeleton` on the target rig and fix reported bones.
2. Block key poses in a dedicated sequence; keep it small.
3. Export with `ExportSequenceToKimodo`; on failure log `GetLastErrorMessage`.
4. Confirm where the solving runs; get the owner's approval before sending project animation to any service.
5. Store exported JSON outside content folders.

## Verify

- Validation output, export log and the approval note if a service is used.

## Gotchas found in the plugin

- Beta API may change between versions (0.6.1 vs 0.13.6).
- Unsupported skeletons fail late without validation.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1/` (read-only; never copied into the project)

## Related skills

- `plugin-kimodo-generate-import`
- `ue-sequencer-anim-tools`
- `ue-ik-rig-setup`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Kimodo constraints are exported. Do NOT use it for: importing results (`plugin-kimodo-generate-import`), manual retargeting (`ue-ik-retargeting`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Run `ValidateSkeleton` on the target rig and fix reported bones.
3. Block key poses in a dedicated sequence.
4. Export with `ExportSequenceToKimodo`.
5. Confirm where the solving runs.
6. Store exported JSON outside content folders.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Kimodo Exporter (Animotive, beta) is installed for both pins (0.6.1 on 5.7.4, 0.13.6 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER send project animation to a remote service without approval.
- NEVER skip skeleton validation.
- NEVER treat beta output as final animation without review.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: logs and approval note on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Skeleton valid
- [ ] Key-pose sequence
- [ ] Export logged
- [ ] Data location approved
- [ ] JSON stored

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Kimodo Exporter (Animotive, beta) 0.6.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Kimodo Exporter (Animotive, beta) 0.13.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Animotiva7ec6e436aeaV2/`. Descriptor comparison with 5.7 (2026-11-17): 5.8 adds the `KimodoExporterCommandlets` module and MeshModelingToolset dependency, drops `KimodoExporterTests`, and its description adds importing generated motion back onto the rig. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: exporter 0.6.1 (export only).
- 5.8.4: exporter 0.13.6 with commandlets and import back onto the rig.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) KimodoExporter tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

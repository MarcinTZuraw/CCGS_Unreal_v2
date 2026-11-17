---
name: plugin-kimodo-generate-import
description: "Use when Kimodo-generated in-betweens come back into Unreal (5.8 build imports onto the rig; 5.7 build exports only): review against key poses, foot contact and joint limits, batch runs via the 5.8 commandlets module, and versioning results."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, qa-lead, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin KimodoExporter (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [KimodoExporter]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, qa]
  content_kinds: [animation]
  engine_574: "plugin installed (0.6.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (0.13.6); workflow NOT ASSESSED until run"
  trigger_keywords: ["Kimodo", "generated animation", "inbetweens", "commandlet", "import onto rig"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `KimodoExporter`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Kimodo: reviewing and importing generated motion back onto the rig

Generated motion still needs review: key poses must be hit, feet must not slide, joints must stay in range. Results are versioned like any other animation.

## What the plugin contains (read-only analysis)

- Beta plugin, Win64 only, modules UncookedOnly/Editor (`KimodoExporter`, `KimodoExporterEditor`); depends on ControlRig, IKRig, AnimationModifierLibrary. Interface `IKimodoExporter`: `ExportSequenceToKimodo`, `ValidateSkeleton`, `GetLastErrorMessage`. Where the motion solving runs (local or a service) must be checked before sending project animation.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Kimodo Exporter (Animotive, beta) 0.6.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Kimodo Exporter (Animotive, beta) 0.13.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Animotiva7ec6e436aeaV2/`. Descriptor comparison with 5.7 (2026-11-17): 5.8 adds the `KimodoExporterCommandlets` module and MeshModelingToolset dependency, drops `KimodoExporterTests`, and its description adds importing generated motion back onto the rig. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Generated motion is brought back for use.

## When not to use

exporting constraints (`plugin-kimodo-export-constraints`), mocap cleanup (`ue-sequencer-anim-tools`).

## Workflow

1. On 5.8.4 use the plugin import; on 5.7.4 treat it as export-only.
2. Compare generated frames at key-pose times with the authored poses.
3. Check foot contacts and joint limits on a test level.
4. Batch runs on 5.8.4 through the commandlets module, with logs.
5. Version results and keep the key-pose source next to them.

## Verify

- Review sheet (pose error, foot slide notes) and batch log.

## Gotchas found in the plugin

- Generated motion can drift between key poses.
- Beta import may overwrite existing tracks.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1/` (read-only; never copied into the project)

## Related skills

- `plugin-kimodo-export-constraints`
- `ue-sequencer-anim-tools`
- `ue-control-rig-physics`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Kimodo results are imported. Do NOT use it for: exporting constraints (`plugin-kimodo-export-constraints`), mocap cleanup (`ue-sequencer-anim-tools`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. On 5.8.4 use the plugin import.
3. Compare generated frames at key-pose times with the authored poses.
4. Check foot contacts and joint limits on a test level.
5. Batch runs on 5.8.4 through the commandlets module, with logs.
6. Version results and keep the key-pose source next to them.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Kimodo Exporter (Animotive, beta) is installed for both pins (0.6.1 on 5.7.4, 0.13.6 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER overwrite hand-keyed animation without a backup.
- NEVER accept results without the key-pose comparison.
- NEVER claim import support on 5.7.4.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: review sheet on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Pin path
- [ ] Pose comparison
- [ ] Contacts/limits
- [ ] Batch log
- [ ] Versioning

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Kimodo Exporter (Animotive, beta) 0.6.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Animotiv412d217e0067V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Kimodo Exporter (Animotive, beta) 0.13.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Animotiva7ec6e436aeaV2/`. Descriptor comparison with 5.7 (2026-11-17): 5.8 adds the `KimodoExporterCommandlets` module and MeshModelingToolset dependency, drops `KimodoExporterTests`, and its description adds importing generated motion back onto the rig. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: export only in 0.6.1.
- 5.8.4: import and commandlets in 0.13.6.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) KimodoExporter tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

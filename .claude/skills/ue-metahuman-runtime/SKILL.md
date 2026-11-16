---
name: ue-metahuman-runtime
description: "Using assembled MetaHumans at runtime on 5.7.4/5.8.4: assembly pipeline choice, MetaHuman component LOD thresholds, LODSync drive/passive and custom mapping, scalable normals, upgrade rules. MUST use when MetaHumans ship in gameplay."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer, performance-analyst, unreal-specialist, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MetaHumans at runtime

After creation, a MetaHuman is assembled into project assets. Epic's assembly pipelines are UE Cine (highest fidelity), UE Optimized (High/Medium/Low for real time) and UEFN; in 5.8 DCC Export moved to Export > DCC Export, and an experimental UAF assembly option exists through the MetaHuman Creator UAF plugin. At runtime the MetaHuman component sets per-LOD thresholds for body correctives, facial animation (Rig Logic), neck correctives and procedural control rigs (-1 = always evaluate). The LODSync component coordinates Face, hair, body and clothing LODs: Number of LODs, Forced LOD (-1 = automatic), Min LOD, components set to Drive or Passive, and Custom LOD Mapping. The legacy `MetaHumanRuntime` plugin is deprecated and redirected to `MetaHumanSDK` on both pins.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | MetaHuman docs (5.7): assembly, MetaHuman component, LODSync. Plugins `MetaHumanSDK` (EnabledByDefault), `MetaHumanCharacter` (beta), `MetaHumanRuntime` deprecated (redirects to MetaHumanSDK). `UMetaHumanComponentUE`, `ULODSyncComponent`, `UGroomComponent` present. |
| UE 5.8.4 | Same pages plus 5.8 upgrade scenarios and scalable normals assembly (5.8 page only). Adds plugins `MetaHumanCrowd` (experimental), `MetaHumanAnimationTools`, `MetaHumanCoreML`. MetaHuman assets assembled for 5.8 work only on 5.8 or later. |

## When to use

- MetaHumans are placed in gameplay levels, cutscenes in the game, or as NPCs.
- LOD or animation cost of MetaHumans must be budgeted.
- A project with MetaHumans moves from 5.7 to 5.8.

## When not to use

Creating or editing the character (`ue-metahuman-creator`); facial capture (`ue-metahuman-animator`); crowds of many MetaHumans (`ue-metahuman-crowds`).

## Workflow

1. Choose the assembly pipeline per use: UE Cine for cinematics, UE Optimized (High/Medium/Low) for gameplay; write the choice per character in the asset list.
2. Enable scalable normals at assembly (5.8) when several MetaHuman NPCs share the screen and texture memory is tight.
3. In the MetaHuman Blueprint set the MetaHuman component thresholds (facial animation, body correctives, neck correctives) to the lowest LOD that still reads on screen.
4. Configure LODSync: keep Body and Face as Drive, others Passive, set Min LOD for distant NPCs and Forced LOD only for fixed-distance crowds or captures.
5. Use Custom LOD Mapping for grooms instead of adding LODs (Epic: manually added LODs are not a supported workflow).
6. Do not enable the deprecated `MetaHumanRuntime` plugin; depend on `MetaHumanSDK`.
7. When upgrading 5.7 -> 5.8, open the project in 5.8 (assets upgrade) and re-run assembly only if the new character features are needed; never copy 5.8-assembled assets back to 5.7.
8. Profile in a packaged build with the expected number of MetaHumans on screen.

## Verify

- Packaged-build capture with N MetaHumans on screen and the LOD each uses, on the active pin.
- The MetaHuman Blueprint settings (component thresholds, LODSync) are screenshotted in the review.

## Gotchas

- Forced LOD ignores screen size entirely; leaving it set after a capture ships a low-quality hero.
- 5.8-assembled MetaHuman assets do not load on 5.7.
- Assembly needs a rigged character and downloaded high-resolution textures (Epic).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Assembly (5.8)](https://dev.epicgames.com/documentation/en-us/metahuman/assembly?application_version=5.8)
- [Assembly (5.7)](https://dev.epicgames.com/documentation/en-us/metahuman/assembly?application_version=5.7)
- [The MetaHuman Component (5.8)](https://dev.epicgames.com/documentation/en-us/metahuman/the-metahuman-component-for-unreal-engine?application_version=5.8)
- [The MetaHuman Component (5.7)](https://dev.epicgames.com/documentation/en-us/metahuman/the-metahuman-component-for-unreal-engine?application_version=5.7)
- [LODSync Component (5.8)](https://dev.epicgames.com/documentation/en-us/metahuman/lodsync-component-for-unreal-engine?application_version=5.8)
- [LODSync Component (5.7)](https://dev.epicgames.com/documentation/en-us/metahuman/lodsync-component-for-unreal-engine?application_version=5.7)
- [MetaHuman 5.8 Upgrade Scenarios (5.8)](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-5-8-upgrade-scenarios-in-unreal-engine?application_version=5.8)
- [Scalable Normals Assembly (5.8)](https://dev.epicgames.com/documentation/en-us/metahuman/scalable-normals-assembly-in-metahuman-creator?application_version=5.8)
- Engine plugins (both pins): `Engine/Plugins/MetaHuman/MetaHumanSDK`, `Engine/Plugins/Experimental/MetaHuman/MetaHumanRuntime` (deprecated .uplugin description).

## Related skills

- `ue-metahuman-creator`
- `ue-metahuman-animator`
- `ue-metahuman-crowds`
- `perf-profile`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when assembled MetaHumans are used in gameplay or in-game cinematics. Do NOT use it for: Creating or editing the character (`ue-metahuman-creator`); facial capture (`ue-metahuman-animator`); crowds of many MetaHumans ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Choose the assembly pipeline per use: UE Cine for cinematics, UE Optimized (High/Medium/Low) for gameplay; write the choice per character in the ...
3. Enable scalable normals at assembly (5.8) when several MetaHuman NPCs share the screen and texture memory is tight.
4. In the MetaHuman Blueprint set the MetaHuman component thresholds (facial animation, body correctives, neck correctives) to the lowest LOD that still ...
5. Configure LODSync: keep Body and Face as Drive, others Passive, set Min LOD for distant NPCs and Forced LOD only for fixed-distance crowds or ...
6. Use Custom LOD Mapping for grooms instead of adding LODs (Epic: manually added LODs are not a supported workflow).
7. Do not enable the deprecated `MetaHumanRuntime` plugin; depend on `MetaHumanSDK`.
8. When upgrading 5.7 -> 5.8, open the project in 5.8 (assets upgrade) and re-run assembly only if the new character features are needed; never copy ...
9. Profile in a packaged build with the expected number of MetaHumans on screen.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable the deprecated MetaHumanRuntime plugin; NEVER copy 5.8-assembled MetaHumans into a 5.7 project.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a packaged-build `stat unit`/`stat gpu` capture with the planned number of MetaHumans and their LODs.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Assembly pipeline is chosen per character use
- [ ] LODSync keeps Body and Face as drivers
- [ ] Forced LOD is cleared after captures
- [ ] Packaged-build capture with N MetaHumans on screen and the LOD each uses, on the active pin.
- [ ] The MetaHuman Blueprint settings (component thresholds, LODSync) are screenshotted in the review.
- [ ] Forced LOD ignores screen size entirely; leaving it set after a capture ships a low-quality hero.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | MetaHuman docs (5.7): assembly, MetaHuman component, LODSync. Plugins `MetaHumanSDK` (EnabledByDefault), `MetaHumanCharacter` (beta), `MetaHumanRuntime` deprecated (redirects to MetaHumanSDK). `UMetaHumanComponentUE`, `ULODSyncComponent`, `UGroomComponent` present. |
| 5.8.4 | Same pages plus 5.8 upgrade scenarios and scalable normals assembly (5.8 page only). Adds plugins `MetaHumanCrowd` (experimental), `MetaHumanAnimationTools`, `MetaHumanCoreML`. MetaHuman assets assembled for 5.8 work only on 5.8 or later. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Plugins `MetaHumanSDK` (EnabledByDefault), `MetaHumanCharacter` (beta), `MetaHumanRuntime` deprecated (redirects to MetaHumanSDK).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-metahuman-runtime` before relying on them.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/metahuman/assembly?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/assembly?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/metahuman/the-metahuman-component-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/the-metahuman-component-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/metahuman/lodsync-component-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/lodsync-component-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-5-8-upgrade-scenarios-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/scalable-normals-assembly-in-metahuman-creator?application_version=5.8
<!-- skill-contract:end -->

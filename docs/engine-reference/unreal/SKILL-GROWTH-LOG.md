# Skill growth log

One row per batch: skill count before and after, what was added, and what was dropped or merged so the catalog does not fill with near-duplicates. The duplicate lint (`tools/test_skill_contract.py`, steps + checklist similarity below 0.85) stays on for every batch.

## 2026-11-16 - batch "wlasny_PP 2" (Epic 5.7/5.8 docs only)

| | Count |
|---|---|
| Skills before | 194 (109 slash commands + 85 knowledge) |
| Skills after | 212 (109 slash commands + 103 knowledge) |
| Added | 18 |
| Dropped as duplicates | 1 |
| Merged into another new skill instead of a separate skill | 6 |

Added (all `wlasny_PP`, owners in each SKILL.md and in the catalog):
`ue-navigating-engine-source`, `ue-core-types-and-containers`, `ue-pie-python`, `ue-debugging-techniques`, `ue-material-graph-effects`, `ue-master-material-authoring`, `ue-landscape-and-foliage`, `ue-auto-landscape-materials`, `ue-landscape-rvt-and-grass`, `ue-niagara-flamethrower`, `ue-niagara-sequenced-effects`, `ue-niagara-custom-modules`, `ue-niagara-mesh-disintegration`, `ue-metahuman-runtime`, `ue-smart-objects`, `ue-interchange-58`, `ue-platform-targets`, `ue-xr-openxr`.

Split on purpose (producer view: different owner, workflow and evidence): "platforms/XR" became `ue-platform-targets` (device profiles, SDKs, Windows ARM64) and `ue-xr-openxr` (headsets, OpenXR CVars per pin).

Dropped as duplicate:
- MetaHuman crowds: `ue-metahuman-crowds` already exists (5.8 MetaHumanCrowd plugin); `ue-metahuman-runtime` links to it instead.

Merged (kept as a section of a new skill, not a separate skill, because the workflow and evidence would repeat):
- Niagara module and emitter versioning -> `ue-niagara-custom-modules`.
- Niagara sim cache and pre-roll -> `ue-niagara-sequenced-effects`.
- Foliage mode -> `ue-landscape-and-foliage`.
- Gameplay Debugger, Visual Logger and stat commands -> `ue-debugging-techniques`.
- MetaHuman 5.8 upgrade rules and scalable normals -> `ue-metahuman-runtime`.
- Interchange 5.8 USD and uFBX changes -> `ue-interchange-58` (the CCGS import executor stays `ue-import-interchange`).

Not written: the three 5.9-only topics (`ue-ai-toolsets`, `ue-sequencer-python`, `ue-web-wasm-webgpu`; marked unavailable on the pins in `KEVINPBUCKLEY-TOPIC-MAP.md`) (Ultra Dynamic Sky / Weather: see the next batch).

Index: every catalog skill entry now carries `plugin`, `role`, `engine`, `content_kind` and `keywords` (`tools/skill_index_build.py`), checked by `tests/lint/test_skill_index.py` with a fixture of example tasks; agents run `python tools/skill_index.py "<task>"` first.

## 2026-11-16 - batch "wlasny_PP 3" (native sky and weather)

| | Count |
|---|---|
| Skills before | 212 (109 slash commands + 103 knowledge) |
| Skills after | 218 (109 slash commands + 109 knowledge) |
| Added | 6 |
| Dropped as duplicates | 0 |
| Merged into an existing skill instead of a new one | 4 |

Added (`wlasny_PP`, native UE features only, topic areas from the Ultra Dynamic Sky / Weather list in `KEVINPBUCKLEY-TOPIC-MAP.md`; pack not installed, nothing read or copied): `ue-sky-time-of-day`, `ue-clouds-and-fog-authoring`, `ue-weather-state-system`, `ue-weather-precipitation-surfaces`, `ue-weather-audio-and-gameplay-hooks`, `ue-sky-weather-performance`.

Linked instead of a new skill (existing skill already owns the topic):
- Fog Screen Space Scattering and heterogeneous volumes -> `ue-volumetrics`.
- GI and reflections under a moving sun -> `ue-lumen-gi`; many local lights -> `ue-megalights`.
- Foliage wind -> `ue-nanite-foliage` (Dynamic Wind).
- MetaSound graph authoring -> `ue-metasounds`.

Checked and left out: `r.Shadow.CSMShadowDepthReuse*` (on the 5.8 Directional Lights page, not in the Renderer source of either pin; recorded as a prohibition in `ue-sky-weather-performance`). Stars, moon disc and seasons have no native engine feature; the skills mark them as project-authored.

## 2026-11-16 - review fixes (merge of duplicates)

| | Count |
|---|---|
| Skills before | 218 (109 slash commands + 109 knowledge) |
| Skills after | 213 (109 slash commands + 104 knowledge) |
| Added | 0 |
| Merged into another skill (folder removed, old name kept as alias) | 5 |

Merged (old name -> skill that holds it now; catalog `aliases`, SKILL.md frontmatter `aliases`, `python tools/skill_index.py <old-name> --canonical`):
- `ue-niagara` -> `ue-niagara-vfx` (adapted Niagara knowledge folded into the CCGS slash skill `/ue-niagara-vfx`; slash count stays 109).
- `ue-packaging` -> `ue-build-package` (`references/packaging-guide.md`).
- `ue-cook-iteration` -> `ue-build-package` (`references/cook-iteration-zen.md`).
- `ue-blueprints` -> `ue5-blueprint-specialist` (`references/blueprints-guide.md`, `references/communication.md`).
- `ue-cpp-gameplay` -> `ue5-cpp-programmer` (`references/cpp-gameplay-guide.md`, `references/components-and-gc.md`).

The `ue5-*` packages stay the entry point because `tools/test_agent_skills.py` and the seven-package spec require them; their references carry the Apache-2.0 notice of the merged text.

## 2026-11-16 - batch 4: headless test runner (project-owner contribution)

| | Count |
|---|---|
| Skills before | 213 (109 slash commands + 104 knowledge) |
| Skills after | 214 (110 slash commands + 104 knowledge) |
| Added | 1 |

Added: `/ue-headless-tests` (provenance `wlasny_PP`; owners qa-lead, qa-tester, gameplay-programmer, engine-programmer, tools-programmer, devops-engineer). Overlap check: `ue-automation-tests` writes tests and now hands every run to the new skill; `tools/ue_cmd_common.py` / `tools/ue_engine_path.py` provide the engine binding the runner reuses (no separate engines file). Identifiers checked in both installed trees: `Automation RunTests`, `-testexit=`, `Automation Test Queue Empty`, `index.json` fields, `EAutomationState`, Gauntlet `UE.EditorBootTest` / `UE.EditorAutomation` / `UE.TargetAutomation`, `ResumeOnCriticalFailure`, `Windows_SDK.json`.

Updated, not added: `ue-import-interchange` gets the alias `ue-asset-import` and a terminal-only execution rule (no MCP / editor bridge).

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

Not written: the three 5.9-only topics (`ue-ai-toolsets`, `ue-sequencer-python`, `ue-web-wasm-webgpu`; marked unavailable on the pins in `KEVINPBUCKLEY-TOPIC-MAP.md`) and Ultra Dynamic Sky / Weather (waiting for the owner's decision).

Index: every catalog skill entry now carries `plugin`, `role`, `engine`, `content_kind` and `keywords` (`tools/skill_index_build.py`), checked by `tests/lint/test_skill_index.py` with a fixture of example tasks; agents run `python tools/skill_index.py "<task>"` first.

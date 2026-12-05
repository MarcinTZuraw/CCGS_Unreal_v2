---
licence: wlasny_PP
---

# CCGS agent prompt index

195 prompts (5 for each of 39 agents), in the format from `docs/PROMPTY.md`: place, context, rule, one verb, scope, input, criterion, and a large task with a criterion for each point. Each prompt points to one skill from `.claude/skills/`; every skill in this table exists in the catalog (checked at the merge).

Pins: Unreal Engine 5.7.4 and 5.8.4. Licence of these files: `wlasny_PP`. The similarity of each prompt pair (together with the blocks from `docs/PROMPTY.md`) is below 0.85.

Prompts: 200. Agents: 40.

| ID | Agent | Skill | Verb | Title | Set | File |
|---|---|---|---|---|---|---|
| `P-accessibility-specialist-01` | `accessibility-specialist` | `ue-enhanced-input` | Check | Check of rebinding one Enhanced Input action | A (design, content, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-02` | `accessibility-specialist` | `ux-review` | Assess | Accessibility review of one UX specification or one HUD | A (design, content, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-03` | `accessibility-specialist` | `ue-ui-accessibility-hud` | Verify | HUD accessibility evidence: color-vision preview, subtitles, bindings screen | A (design, content, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-04` | `accessibility-specialist` | `ue-ui-accessibility-screen-reader` | Indicate | Check of screen-reader support in one Slate or UMG widget | A (design, content, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-05` | `accessibility-specialist` | `ue-designops-motor-cognitive` | Check | Check of labels, focus, and confirmations on one menu screen | A (design, content, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-art-director-01` | `art-director` | `art-bible` | Record | Recording or checking one chapter of the visual bible | A (design, content, UX) | [art-director.md](art-director.md) |
| `P-art-director-02` | `art-director` | `asset-audit` | Review | Audit of one category of existing assets | A (design, content, UX) | [art-director.md](art-director.md) |
| `P-art-director-03` | `art-director` | `asset-spec` | Specify | Specification of one asset type before production | A (design, content, UX) | [art-director.md](art-director.md) |
| `P-art-director-04` | `art-director` | `ue-master-material-authoring` | Assess | Review of the architecture of one master material | A (design, content, UX) | [art-director.md](art-director.md) |
| `P-art-director-05` | `art-director` | `ue-substrate` | Determine | Assessment of Substrate adoption for an existing project | A (design, content, UX) | [art-director.md](art-director.md) |
| `P-audio-director-01` | `audio-director` | `disc-audio-design` | Assess | Review of the bus layout and loudness of one mix | A (design, content, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-02` | `audio-director` | `ue-audio-insights` | Verify | Diagnosis of one mix problem in Audio Insights | A (design, content, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-03` | `audio-director` | `ue-metasounds` | Check | Check of submix structure and concurrency in MetaSounds | A (design, content, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-04` | `audio-director` | `ue-audio-subtitles` | Record | Check of the direction of subtitles and closed audio description | A (design, content, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-05` | `audio-director` | `ue-audio-perf-budgets` | Collate | Verification of the voice budget and mixer time | A (design, content, UX) | [audio-director.md](audio-director.md) |
| `P-community-manager-01` | `community-manager` | `patch-notes` | Record | Writing a patch note for the indicated release | A (design, content, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-02` | `community-manager` | `team-live-ops` | Arrange | Arrangement of the live-ops team handoff for one event | A (design, content, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-03` | `community-manager` | `changelog` | Separate | Preparation of a player-facing changelog version | A (design, content, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-04` | `community-manager` | `ue-designops-feedback-triage` | Extract | Routing of feedback from existing notes to community, bug, or design | A (design, content, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-05` | `community-manager` | `launch-checklist` | Mark | Check of community and marketing items on the launch list | A (design, content, UX) | [community-manager.md](community-manager.md) |
| `P-creative-director-01` | `creative-director` | `brainstorm` | Examine | Examination of one idea before a GDD exists | A (design, content, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-02` | `creative-director` | `design-review` | Review | Review of one design document before handoff | A (design, content, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-03` | `creative-director` | `review-all-gdds` | Compare | Search for contradictions between two indicated GDDs | A (design, content, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-04` | `creative-director` | `scope-check` | Indicate | Assessment of scope growth against the original plan | A (design, content, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-05` | `creative-director` | `vertical-slice` | Determine | Determination of the criteria of one vertical slice | A (design, content, UX) | [creative-director.md](creative-director.md) |
| `P-economy-designer-01` | `economy-designer` | `balance-check` | Indicate | Search for deviations in existing economy formulas | A (design, content, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-02` | `economy-designer` | `team-live-ops` | Collate | Determination of economy changes for one live event | A (design, content, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-03` | `economy-designer` | `ue-designops-source-sink` | Record | Check of sources and sinks of one existing currency | A (design, content, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-04` | `economy-designer` | `ue-designops-loot-datatables` | Check | Check of the loot table in a DataTable or CurveTable | A (design, content, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-05` | `economy-designer` | `review-all-gdds` | Compare | Comparison of the economy in two indicated documents | A (design, content, UX) | [economy-designer.md](economy-designer.md) |
| `P-game-designer-01` | `game-designer` | `design-system` | Specify | Specification of one system in a GDD, section by section | A (design, content, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-02` | `game-designer` | `consistency-check` | Compare | Comparison of documents with the entity registry | A (design, content, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-03` | `game-designer` | `playtest-report` | Record | Drafting a report from one playtest | A (design, content, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-04` | `game-designer` | `map-systems` | Map | Breakdown of one concept into systems and dependencies | A (design, content, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-05` | `game-designer` | `quick-design` | Describe | Light specification of one small mechanic change | A (design, content, UX) | [game-designer.md](game-designer.md) |
| `P-level-designer-01` | `level-designer` | `ue-world-partition` | Check | Check of the World Partition configuration on one map | A (design, content, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-02` | `level-designer` | `ue-landscape-and-foliage` | Review | Review of terrain and foliage on one map niche | A (design, content, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-03` | `level-designer` | `disc-level-design` | Assess | Assessment of the pacing and gates of one existing route | A (design, content, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-04` | `level-designer` | `ue-pcg-graph-authoring` | Verify | Check of one PCG graph on the indicated map | A (design, content, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-05` | `level-designer` | `ue-smart-objects` | Record | Inventory of Smart Objects on one niche | A (design, content, UX) | [level-designer.md](level-designer.md) |
| `P-live-ops-designer-01` | `live-ops-designer` | `team-live-ops` | Arrange | Arrangement of team coordination for one season or event | A (design, content, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-02` | `live-ops-designer` | `patch-notes` | Record | Drafting a patch note for the indicated live change | A (design, content, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-03` | `live-ops-designer` | `hotfix` | Assess | Assessment of an urgent live fix against a normal sprint | A (design, content, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-04` | `live-ops-designer` | `ue-designops-live-event-gdd` | Indicate | Check of rewards in the GDD of one live event | A (design, content, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-05` | `live-ops-designer` | `ue-designops-season-cadence` | Record | Recording the calendar and drop cadence of one season | A (design, content, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-localization-lead-01` | `localization-lead` | `localize` | Extract | Extraction of hardcoded text and the freeze state | A (design, content, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-02` | `localization-lead` | `ue-ui-localization-gather` | Verify | Check of one UI text gather pass | A (design, content, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-03` | `localization-lead` | `ue-ui-string-tables` | Check | Check of UI text in FText and string tables | A (design, content, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-04` | `localization-lead` | `ue-cine-dialogue-subtitles` | Record | Check of dialogue text on the track of one sequencer | A (design, content, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-05` | `localization-lead` | `ue-audio-subtitles` | Compare | Comparison of audio subtitles with locale preparation | A (design, content, UX) | [localization-lead.md](localization-lead.md) |
| `P-narrative-director-01` | `narrative-director` | `lore-guard` | Check | Lore guard for one existing record | A (design, content, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-02` | `narrative-director` | `consistency-check` | Compare | Comparison of two documents for story contradictions | A (design, content, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-03` | `narrative-director` | `disc-dialogue-systems` | Assess | Assessment of the architecture of one existing dialogue tree | A (design, content, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-04` | `narrative-director` | `team-narrative` | Arrange | Arrangement of narrative team coordination for one scene | A (design, content, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-05` | `narrative-director` | `ue-cine-sequencer-authoring` | Check | Check of the structure of one story sequence | A (design, content, UX) | [narrative-director.md](narrative-director.md) |
| `P-producer-01` | `producer` | `sprint-plan` | Arrange | Arrangement of a sprint plan from an existing milestone | A (design, content, UX) | [producer.md](producer.md) |
| `P-producer-02` | `producer` | `scope-check` | Indicate | Indication of scope growth in the indicated slice | A (design, content, UX) | [producer.md](producer.md) |
| `P-producer-03` | `producer` | `estimate` | Estimate | Estimate of the effort of one indicated task | A (design, content, UX) | [producer.md](producer.md) |
| `P-producer-04` | `producer` | `milestone-review` | Assess | Review of the progress of one milestone | A (design, content, UX) | [producer.md](producer.md) |
| `P-producer-05` | `producer` | `gate-check` | Verify | Check of readiness to pass one phase | A (design, content, UX) | [producer.md](producer.md) |
| `P-release-manager-01` | `release-manager` | `release-checklist` | Mark | Review of the list before releasing one candidate | A (design, content, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-02` | `release-manager` | `changelog` | Record | Drafting the changelog of one release from existing sources | A (design, content, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-03` | `release-manager` | `patch-notes` | Restate | Preparation of a player note from the release changelog | A (design, content, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-04` | `release-manager` | `ue-build-package` | Verify | Check of an existing build, cook, or package run | A (design, content, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-05` | `release-manager` | `ue-platform-targets` | Check | Check of the settings of one target platform | A (design, content, UX) | [release-manager.md](release-manager.md) |
| `P-sound-designer-01` | `sound-designer` | `ue-audio-metasound-assets` | Mark | Classification of one existing MetaSound asset | A (design, content, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-02` | `sound-designer` | `ue-audio-import-wav` | Verify | Check of the import of one WAV file into a SoundWave | A (design, content, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-03` | `sound-designer` | `ue-audio-submix-spatial` | Check | Check of the submix, spatialization, and attenuation of one sound | A (design, content, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-04` | `sound-designer` | `ue-audio-concurrency-voices` | Compare | Check of the concurrency limit of one sound event | A (design, content, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-05` | `sound-designer` | `ue-weather-audio-and-gameplay-hooks` | Record | Recording weather hooks for one set of sounds | A (design, content, UX) | [sound-designer.md](sound-designer.md) |
| `P-systems-designer-01` | `systems-designer` | `design-system` | Specify | Specification of the formulas of one subsystem in a GDD | A (design, content, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-02` | `systems-designer` | `balance-check` | Indicate | Search for broken progressions in existing formulas | A (design, content, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-03` | `systems-designer` | `map-systems` | Map | Mapping the dependencies of one systems slice | A (design, content, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-04` | `systems-designer` | `disc-save-systems` | Determine | Determination of what one system must save in a save game | A (design, content, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-05` | `systems-designer` | `ue-learning-agents-rewards-completions` | Check | Check of rewards and episode completions in Learning Agents | A (design, content, UX) | [systems-designer.md](systems-designer.md) |
| `P-ue-umg-specialist-01` | `ue-umg-specialist` | `ue-umg-commonui` | Review | Review of the stack of CommonUI activatable widgets | A (design, content, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-02` | `ue-umg-specialist` | `ue-ui-commonui-actions` | Verify | Evidence of CommonUI action binding in one widget | A (design, content, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-03` | `ue-umg-specialist` | `ue-ui-mvvm` | Check | Check of the MVVM binding of one UMG widget | A (design, content, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-04` | `ue-umg-specialist` | `ue-ui-widget-invalidation` | Assess | Check of the invalidation of one widget | A (design, content, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-05` | `ue-umg-specialist` | `disc-game-ui-ux` | Check | Check of the anchors and safe zone of one HUD | A (design, content, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ui-programmer-01` | `ui-programmer` | `ue-enhanced-input` | Check | Check of Enhanced Input interaction with one UI screen | A (design, content, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-02` | `ui-programmer` | `ue-ui-mvvm` | Verify | Check of the view-model in C++ or Blueprint of one screen | A (design, content, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-03` | `ui-programmer` | `ue-ui-string-tables` | Extract | Extraction of hardcoded strings from one screen into FText | A (design, content, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-04` | `ui-programmer` | `ue-ui-perf-budgets` | Compare | Comparison of one screen with the recorded UI budget | A (design, content, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-05` | `ui-programmer` | `ue-core-types-and-containers` | Mark | Check of the choice of FText, FString, and FName in one UI file | A (design, content, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ux-designer-01` | `ux-designer` | `ux-design` | Specify | Specification of the UX of one screen or flow | A (design, content, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-02` | `ux-designer` | `ux-review` | Assess | Assessment of the readiness of one UX specification or HUD | A (design, content, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-03` | `ux-designer` | `disc-input-systems` | Review | Review of the action map and rebinding of one scheme | A (design, content, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-04` | `ux-designer` | `playtest-report` | Extract | Extraction of UX findings from one playtest | A (design, content, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-05` | `ux-designer` | `ue-ui-accessibility-hud` | Check | Check of the readability of one HUD for color vision and subtitles | A (design, content, UX) | [ux-designer.md](ux-designer.md) |
| `P-world-builder-01` | `world-builder` | `lore-guard` | Check | Lore guard for one geography or faction record | A (design, content, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-02` | `world-builder` | `ue-landscape-and-foliage` | Measure | Bounds of a terrain niche against the World Partition grid | A (design, content, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-03` | `world-builder` | `ue-pcg-density-biomes` | Assess | Assessment of the density and filters of one PCG biome graph | A (design, content, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-04` | `world-builder` | `ue-sky-time-of-day` | Check | Check of the native day cycle on an existing map | A (design, content, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-05` | `world-builder` | `ue-mesh-terrain` | Determine | Assessment of whether the indicated terrain can use Mesh Terrain | A (design, content, UX) | [world-builder.md](world-builder.md) |
| `P-writer-01` | `writer` | `lore-guard` | Check | Lore guard for one existing player-facing text | A (design, content, UX) | [writer.md](writer.md) |
| `P-writer-02` | `writer` | `disc-dialogue-systems` | Review | Review of one existing conversation and its identifiers | A (design, content, UX) | [writer.md](writer.md) |
| `P-writer-03` | `writer` | `ue-ui-string-tables` | Record | Recording descriptions from one string table or widget | A (design, content, UX) | [writer.md](writer.md) |
| `P-writer-04` | `writer` | `localize` | Extract | Extraction of writer text for a string freeze | A (design, content, UX) | [writer.md](writer.md) |
| `P-writer-05` | `writer` | `ue-cine-dialogue-subtitles` | Record | Recording lines from the track of one dialogue sequence | A (design, content, UX) | [writer.md](writer.md) |
| `ai-programmer-01` | `ai-programmer` | `ue-behavior-trees` | Verify |  | B (programming, technical) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-02` | `ai-programmer` | `ue-cpp-state-trees` | Compare |  | B (programming, technical) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-03` | `ai-programmer` | `ue-smart-objects` | List |  | B (programming, technical) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-04` | `ai-programmer` | `npc-ai-engineer` | Confirm |  | B (programming, technical) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-05` | `ai-programmer` | `ue-mass-ai` | Mark |  | B (programming, technical) | [ai-programmer.md](ai-programmer.md) |
| `analytics-engineer-01` | `analytics-engineer` | `playtest-report` | Arrange |  | B (programming, technical) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-02` | `analytics-engineer` | `playtest-report` | Mark |  | B (programming, technical) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-03` | `analytics-engineer` | `team-live-ops` | List |  | B (programming, technical) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-04` | `analytics-engineer` | `team-live-ops` | Split |  | B (programming, technical) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-05` | `analytics-engineer` | `playtest-report` | Collate |  | B (programming, technical) | [analytics-engineer.md](analytics-engineer.md) |
| `devops-engineer-01` | `devops-engineer` | `ue-headless-tests` | Verify |  | B (programming, technical) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-02` | `devops-engineer` | `toolchain-check` | Draft |  | B (programming, technical) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-03` | `devops-engineer` | `ue-build-package` | List |  | B (programming, technical) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-04` | `devops-engineer` | `safe-delete` | Confirm |  | B (programming, technical) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-05` | `devops-engineer` | `ue-source-control` | Check |  | B (programming, technical) | [devops-engineer.md](devops-engineer.md) |
| `engine-programmer-01` | `engine-programmer` | `ue-cpp-module-build-system` | Verify |  | B (programming, technical) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-02` | `engine-programmer` | `ue-logging-and-assertions` | Collate |  | B (programming, technical) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-03` | `engine-programmer` | `ue-physics-chaos` | Compare |  | B (programming, technical) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-04` | `engine-programmer` | `ue-navigating-engine-source` | List |  | B (programming, technical) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-05` | `engine-programmer` | `ue-cpp-async-threading` | Mark |  | B (programming, technical) | [engine-programmer.md](engine-programmer.md) |
| `gameplay-programmer-01` | `gameplay-programmer` | `ue-enhanced-input` | Verify |  | B (programming, technical) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-02` | `gameplay-programmer` | `ue-cpp-gameplay-tags-messaging` | Confirm |  | B (programming, technical) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-03` | `gameplay-programmer` | `ue-subsystems` | List |  | B (programming, technical) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-04` | `gameplay-programmer` | `ue-debugging-techniques` | Collate |  | B (programming, technical) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-05` | `gameplay-programmer` | `ue-cpp-savegames` | Mark |  | B (programming, technical) | [gameplay-programmer.md](gameplay-programmer.md) |
| `lead-programmer-01` | `lead-programmer` | `story-done` | Verify |  | B (programming, technical) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-02` | `lead-programmer` | `code-review` | Arrange |  | B (programming, technical) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-03` | `lead-programmer` | `ue-cpp-conventions` | Compare |  | B (programming, technical) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-04` | `lead-programmer` | `tech-debt` | List |  | B (programming, technical) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-05` | `lead-programmer` | `ue5-cpp-programmer` | Confirm |  | B (programming, technical) | [lead-programmer.md](lead-programmer.md) |
| `network-programmer-01` | `network-programmer` | `ue-iris-replication` | Verify |  | B (programming, technical) | [network-programmer.md](network-programmer.md) |
| `network-programmer-02` | `network-programmer` | `ue-replication-audit` | Arrange |  | B (programming, technical) | [network-programmer.md](network-programmer.md) |
| `network-programmer-03` | `network-programmer` | `ue-mover` | Mark |  | B (programming, technical) | [network-programmer.md](network-programmer.md) |
| `network-programmer-04` | `network-programmer` | `ue-debugging-techniques` | List |  | B (programming, technical) | [network-programmer.md](network-programmer.md) |
| `network-programmer-05` | `network-programmer` | `security-audit` | Collate |  | B (programming, technical) | [network-programmer.md](network-programmer.md) |
| `performance-analyst-01` | `performance-analyst` | `perf-profile` | Confirm |  | B (programming, technical) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-02` | `performance-analyst` | `ue-insights-profile` | List |  | B (programming, technical) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-03` | `performance-analyst` | `world-optimization` | Mark |  | B (programming, technical) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-04` | `performance-analyst` | `disc-performance-optimization` | Compare |  | B (programming, technical) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-05` | `performance-analyst` | `ue-sky-weather-performance` | Collate |  | B (programming, technical) | [performance-analyst.md](performance-analyst.md) |
| `prototyper-01` | `prototyper` | `prototype` | Arrange |  | B (programming, technical) | [prototyper.md](prototyper.md) |
| `prototyper-02` | `prototyper` | `wf-prototype-fast` | List |  | B (programming, technical) | [prototyper.md](prototyper.md) |
| `prototyper-03` | `prototyper` | `vertical-slice` | Mark |  | B (programming, technical) | [prototyper.md](prototyper.md) |
| `prototyper-04` | `prototyper` | `wf-game-jam` | Compare |  | B (programming, technical) | [prototyper.md](prototyper.md) |
| `prototyper-05` | `prototyper` | `prototype` | Confirm |  | B (programming, technical) | [prototyper.md](prototyper.md) |
| `qa-lead-01` | `qa-lead` | `ue-headless-tests` | Collate |  | B (programming, technical) | [qa-lead.md](qa-lead.md) |
| `qa-lead-02` | `qa-lead` | `ue-automation-tests` | List |  | B (programming, technical) | [qa-lead.md](qa-lead.md) |
| `qa-lead-03` | `qa-lead` | `test-flakiness` | Arrange |  | B (programming, technical) | [qa-lead.md](qa-lead.md) |
| `qa-lead-04` | `qa-lead` | `soak-test` | Mark |  | B (programming, technical) | [qa-lead.md](qa-lead.md) |
| `qa-lead-05` | `qa-lead` | `qa-plan` | Draft |  | B (programming, technical) | [qa-lead.md](qa-lead.md) |
| `qa-tester-01` | `qa-tester` | `smoke-check` | List |  | B (programming, technical) | [qa-tester.md](qa-tester.md) |
| `qa-tester-02` | `qa-tester` | `bug-report` | Arrange |  | B (programming, technical) | [qa-tester.md](qa-tester.md) |
| `qa-tester-03` | `qa-tester` | `ue-headless-tests` | Confirm |  | B (programming, technical) | [qa-tester.md](qa-tester.md) |
| `qa-tester-04` | `qa-tester` | `test-helpers` | Collate |  | B (programming, technical) | [qa-tester.md](qa-tester.md) |
| `qa-tester-05` | `qa-tester` | `regression-suite` | Mark |  | B (programming, technical) | [qa-tester.md](qa-tester.md) |
| `security-engineer-01` | `security-engineer` | `security-audit` | Search |  | B (programming, technical) | [security-engineer.md](security-engineer.md) |
| `security-engineer-02` | `security-engineer` | `security-audit` | Mark |  | B (programming, technical) | [security-engineer.md](security-engineer.md) |
| `security-engineer-03` | `security-engineer` | `security-audit` | Verify |  | B (programming, technical) | [security-engineer.md](security-engineer.md) |
| `security-engineer-04` | `security-engineer` | `security-audit` | List |  | B (programming, technical) | [security-engineer.md](security-engineer.md) |
| `security-engineer-05` | `security-engineer` | `security-audit` | Compare |  | B (programming, technical) | [security-engineer.md](security-engineer.md) |
| `technical-artist-01` | `technical-artist` | `ue-movie-render-graph` | Verify |  | B (programming, technical) | [technical-artist.md](technical-artist.md) |
| `technical-artist-02` | `technical-artist` | `ue-master-material-authoring` | List |  | B (programming, technical) | [technical-artist.md](technical-artist.md) |
| `technical-artist-03` | `technical-artist` | `ue-import-interchange` | Compare |  | B (programming, technical) | [technical-artist.md](technical-artist.md) |
| `technical-artist-04` | `technical-artist` | `asset-audit` | Arrange |  | B (programming, technical) | [technical-artist.md](technical-artist.md) |
| `technical-artist-05` | `technical-artist` | `ue-niagara-vfx` | Mark |  | B (programming, technical) | [technical-artist.md](technical-artist.md) |
| `technical-director-01` | `technical-director` | `setup-engine` | Verify |  | B (programming, technical) | [technical-director.md](technical-director.md) |
| `technical-director-02` | `technical-director` | `architecture-review` | Draft |  | B (programming, technical) | [technical-director.md](technical-director.md) |
| `technical-director-03` | `technical-director` | `architecture-decision` | List |  | B (programming, technical) | [technical-director.md](technical-director.md) |
| `technical-director-04` | `technical-director` | `create-architecture` | Mark |  | B (programming, technical) | [technical-director.md](technical-director.md) |
| `technical-director-05` | `technical-director` | `ue-platform-targets` | Compare |  | B (programming, technical) | [technical-director.md](technical-director.md) |
| `tools-programmer-01` | `tools-programmer` | `ue-editor-bridge-574` | Confirm |  | B (programming, technical) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-02` | `tools-programmer` | `ue-unreal-mcp` | Mark |  | B (programming, technical) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-03` | `tools-programmer` | `ue-pie-python` | List |  | B (programming, technical) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-04` | `tools-programmer` | `ue-plugin-dev` | Collate |  | B (programming, technical) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-05` | `tools-programmer` | `skill-improve` | Arrange |  | B (programming, technical) | [tools-programmer.md](tools-programmer.md) |
| `ue-blueprint-specialist-01` | `ue-blueprint-specialist` | `ue5-blueprint-specialist` | Verify |  | B (programming, technical) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-02` | `ue-blueprint-specialist` | `ue5-blueprint-specialist` | Mark |  | B (programming, technical) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-03` | `ue-blueprint-specialist` | `ue-bp-cpp-boundary` | Split |  | B (programming, technical) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-04` | `ue-blueprint-specialist` | `ue-bp-cpp-boundary` | List |  | B (programming, technical) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-05` | `ue-blueprint-specialist` | `ue5-blueprint-specialist` | Confirm |  | B (programming, technical) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-gas-specialist-01` | `ue-gas-specialist` | `ue-gas-setup` | Verify |  | B (programming, technical) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-02` | `ue-gas-specialist` | `ue-gas-setup` | Mark |  | B (programming, technical) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-03` | `ue-gas-specialist` | `ue-gas-setup` | Compare |  | B (programming, technical) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-04` | `ue-gas-specialist` | `ue-behavior-trees` | Split |  | B (programming, technical) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-05` | `ue-gas-specialist` | `ue-gas-setup` | Confirm |  | B (programming, technical) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-replication-specialist-01` | `ue-replication-specialist` | `ue-replication-audit` | Draft |  | B (programming, technical) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-02` | `ue-replication-specialist` | `ue-replication-audit` | Mark |  | B (programming, technical) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-03` | `ue-replication-specialist` | `ue-iris-replication` | Compare |  | B (programming, technical) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-04` | `ue-replication-specialist` | `ue-iris-replication` | Verify |  | B (programming, technical) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-05` | `ue-replication-specialist` | `ue-replication-audit` | List |  | B (programming, technical) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `unreal-specialist-01` | `unreal-specialist` | `ue-cpp-project-context` | Arrange |  | B (programming, technical) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-02` | `unreal-specialist` | `ue5-cpp-programmer` | Verify |  | B (programming, technical) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-03` | `unreal-specialist` | `setup-engine` | Confirm |  | B (programming, technical) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-04` | `unreal-specialist` | `ue-build-package` | Mark |  | B (programming, technical) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-05` | `unreal-specialist` | `ue-navigating-engine-source` | Locate |  | B (programming, technical) | [unreal-specialist.md](unreal-specialist.md) |

## Blender pack

A separate prompt pack for Blender 5.2 LTS (the Blender path -> Unreal Engine 5.7.4 and 5.8.4): 11 prompts in [blender.md](blender.md). Each ends with a check in UE by the skill that accepts the asset. The producer arranges packs for other programs in the same format.

| ID | Agent | Skill | Verb | Title | Set | File |
|---|---|---|---|---|---|---|
| `blender-01` | `technical-artist` | `ue-import-interchange` | Export | Static mesh with collision, LODs, and sockets | Blender | [blender.md](blender.md) |
| `blender-02` | `technical-artist` | `ue-skeleton-reimport-compat` | Prepare | Skeletal mesh and skeleton for import | Blender | [blender.md](blender.md) |
| `blender-03` | `technical-artist` | `ue-ik-rig-setup` | Match | Bone names for IK Rig and retargeting | Blender | [blender.md](blender.md) |
| `blender-04` | `technical-artist` | `ue-motion-import-anim` | Export | Animation clips for the skeleton from the project | Blender | [blender.md](blender.md) |
| `blender-05` | `technical-artist` | `ue-motion-warping` | Verify | Root motion for Motion Warping and Pose Search | Blender | [blender.md](blender.md) |
| `blender-06` | `technical-artist` | `ue-motion-contextual-anim` | Synchronize | Pair clips and multi-actor scenes | Blender | [blender.md](blender.md) |
| `blender-07` | `technical-artist` | `ue-chaos-destruction` | Prepare | Source mesh for a Geometry Collection | Blender | [blender.md](blender.md) |
| `blender-08` | `technical-artist` | `ue-world-landmass` | Save | Height texture for a Landscape Texture Patch | Blender | [blender.md](blender.md) |
| `blender-09` | `technical-artist` | `ue-chaos-hair` | Export | Hair and fur as Alembic for a groom | Blender | [blender.md](blender.md) |
| `blender-10` | `technical-artist` | `ue-chaos-cloth` | Split | Skeletal mesh with a section for cloth | Blender | [blender.md](blender.md) |
| `blender-11` | `technical-artist` | `ue-chaos-vehicles` | Name | Vehicle skeleton with wheel bones | Blender | [blender.md](blender.md) |

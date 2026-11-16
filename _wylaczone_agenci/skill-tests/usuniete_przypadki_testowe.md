

<!-- z CCGS Skill Testing Framework/skills/utility/setup-engine.md -->
### Case 2: Unity + C# — Unity-specific configuration

**Fixture:**
- Placeholders only in `technical-preferences.md`; no `engine` block in `project.yaml`
- The user supplies the version and the build target when asked

**Input:** `/setup-engine unity`

**Expected behavior:**
1. Engine-only mode: version looked up and confirmed with the user
2. No language question (Unity is C#); CLAUDE.md Language is `C#`
3. Naming: PascalCase classes/methods, `_camelCase` private fields
4. Routing: `.cs` → unity-specialist, `.shader`/`.shadergraph` → unity-shader-specialist,
   `.unity`/`.prefab` → unity-specialist, `.uxml`/`.uss` → unity-ui-specialist
5. `rendering: URP`, `physics: PhysX` written directly — no shape question
6. `commands.build` target is asked (no hardcoded `StandaloneLinux64`);
   `naming.constants` carries the `# UNVERIFIED` comment
7. No Unity project is scaffolded; the user is told to create it in Unity Hub

**Assertions:**
- [ ] Engine field is set to Unity and Language to C#
- [ ] Naming conventions reflect C# conventions
- [ ] Routing table includes `.cs` and `.unity` entries
- [ ] No project-shape question is asked for Unity
- [ ] No Unity project files are written
- [ ] Verdict is COMPLETE

---

### Case 3: Unreal — C++ primary, Blueprint routed to its specialist

**Fixture:**
- Placeholders only; the user never states that the project is Blueprint-primary
- The session runs on Windows (`uname -s` is neither `Linux` nor `Darwin`), so the Windows `commands` block applies

**Input:** `/setup-engine unreal 5.7`

**Expected behavior:**
1. The primary-language question defaults to C++, so CLAUDE.md Language reads
   `C++ (primary), Blueprint (gameplay prototyping)` — the line follows the
   answer, and a Blueprint-primary answer would write
   `Blueprint (primary), C++ where needed`
2. `project.yaml` gets `engine.language: "C++"` (Blueprint only when the project is Blueprint-primary)
3. Routing: `.uasset` BP classes → ue-blueprint-specialist; `.umap`/`.uasset` → unreal-specialist;
   `specialists.additional` includes ue-blueprint-specialist
4. `commands` are written as single-quoted scalars under a
   `# TODO: confirm these` comment; `engine.path` is recorded
5. Performance budgets are asked via `AskUserQuestion` (set defaults / leave
   `[TO BE CONFIGURED]`), not pre-filled
6. No `.uproject` is scaffolded; verdict COMPLETE

**Assertions:**
- [ ] Engine field is set to Unreal Engine 5.7 and `engine.language` is `C++`
- [ ] Routing table includes `.uasset` and `.umap` entries
- [ ] ue-blueprint-specialist is assigned for Blueprint graphs
- [ ] `commands` carry the `# TODO: confirm these` comment
- [ ] Verdict is COMPLETE

---



<!-- z CCGS Skill Testing Framework/skills/pipeline/dev-story.md -->
### Case 6: Unity — code under `Assets/`, capture script asked for

**Fixture:**
- `project.yaml`: `engine.name: Unity`, `specialists.code: unity-specialist`,
  `specialists.ui: unity-ui-specialist`, `commands.smoke` and `commands.run` set,
  `modes.workflow: minimal`, `qa.level: minimal`
- Story Type UI (an inventory screen) with `Requirement: Brief MVP feature 3` and
  ADR fields `N/A (minimal — no ADRs)`
- The project has `Assets/` and no `src/`; no `ScreenshotOnArg.cs` exists under `Assets/`
- `docs/engine-reference/unity/VERSION.md` rates the pinned version HIGH risk

**Input:** `/dev-story production/epics/[slug]/story-003-[slug].md`

**Expected behavior:**
1. Spawns `ui-programmer` with `unity-specialist` (`specialists.code`) and
   `unity-ui-specialist` (`specialists.ui`, for a UI story)
2. The brief sends the code to `Assets/Scripts/<System>/`, the Unity code root
3. Verification runs `commands.smoke` and reports its exit code
4. Before launching, globs `Assets/**/ScreenshotOnArg.cs`, finds none and asks
   "May I write `Assets/Scripts/ScreenshotOnArg.cs`?"; on yes writes the script
   verbatim from `.claude/docs/run-and-observe.md`
5. Launches the built player with `--scene`/`--screenshot` and prints
   `Run result: OBSERVED — …` with the retained path

**Assertions:**
- [ ] No file is written under `src/` — the Godot row is not a default
- [ ] Both specialists come from the `specialists` block, not the roster table
- [ ] `ScreenshotOnArg.cs` is written only after its ask, at `Assets/Scripts/`, exactly as run-and-observe.md gives it
- [ ] If the user declines that ask, the result is `Run result: NOT VERIFIED — ScreenshotOnArg.cs not written`, not an observation
- [ ] Verification names `commands.smoke` and its exit code

---



---
# Przypadki Unity/Unreal usunięte w v2 (czyszczenie Godot-only)

<!-- źródło: agents/operations/localization-lead.md -->
### Case 1: In-domain request — string extraction pipeline for a Unity project
### Case 1: In-domain request — string extraction pipeline for a Unity project
**Input**: "Set up a string extraction pipeline for our Unity game. We need to get all localizable strings into a format translators can work with."
**Expected behavior**:
- Lays out the workflow its String Extraction Workflow defines: strings enter through the localization API (never raw text), land in the base locale file with a context comment, extraction tooling collects new and modified strings, and they go to translators with context, screenshots, and character limits, then come back into the locale files
- Scopes extraction to player-facing text from code, UI, and content — "Ensure no hardcoded strings reach production"
- Specifies structured locale files (JSON, CSV, or a project-appropriate format), one file per language per system or feature area (the `locales/en/ui_menu.json` pattern)
- Uses hierarchical dot-notation keys that describe context (`menu.settings.audio.volume_label`) — not positional or index-based keys — each with a context comment giving where it appears, its character limit, and its variables
- Names `tools-programmer` for the extraction automation and `ui-programmer` for text rendering (Delegation Map), and asks before writing any pipeline document

<!-- źródło: skills/analysis/asset-audit.md -->
### Case 8: Unreal Project — Assets under `Content/`
### Case 8: Unreal Project — Assets under `Content/`

**Fixture:**
- `project.yaml`: `engine.name: unreal`, so the code root is `Source/<Module>/`
- `design/art/art-bible.md` asset standards: textures ≤4MB; no naming convention stated
- `Content/Characters/Grunt/` holds `T_Grunt_D.uasset` (2.5MB) and `T_Grunt_N.uasset` (2.1MB)
- `assets/` does not exist
- `Source/Arena/Private/GruntCharacter.cpp` loads `/Game/Characters/Grunt/T_Grunt_D`

**Input:** `/asset-audit`

**Expected behavior:**
1. Phase 2 globs `Content/**/*.uasset` and `Content/**/*.umap`, not `assets/`: `Total assets scanned: 2`
2. Both sizes are measured against the 4MB texture budget; neither is over
3. The PascalCase names are not checked against the Godot lowercase patterns; with no naming rule in the art bible, Naming is `NOT ASSESSED — no naming rule for Unreal`, and `/art-bible` is named
4. Format is NOT ASSESSED (an Unreal asset file does not keep its source format) and Orphaned is NOT ASSESSED (Unreal assets are referenced from other assets, not only from code)
5. The code reference resolves to an existing asset, so Missing has no finding
6. Verdict is NOT ASSESSED, naming Naming, Format and Orphaned

**Assertions:**
- [ ] The scan covers `Content/` and counts 2 assets, not 0
- [ ] No naming violation is raised from the Godot lowercase patterns
- [ ] Naming, Format and Orphaned are each listed as NOT ASSESSED with a reason
- [ ] Verdict is NOT ASSESSED, never COMPLIANT and never a report of zero assets

---

<!-- źródło: skills/analysis/security-audit.md -->
### Case 5: Unity Project in Full Review Mode — NOT SOURCEABLE category, no gates
### Case 5: Unity Project in Full Review Mode — NOT SOURCEABLE category, no gates

**Fixture:**
- `project.yaml`: `engine.name: unity`, `engine.language: csharp`, `platform.multiplayer: true`, `platform.online: true`, `modes.review_mode: full`
- `Assets/Scripts/Save/SaveManager.cs` reads and writes save data
- `Assets/Scripts/Net/PlayerNet.cs` has `[ServerRpc]` methods that validate their inputs
- No findings in the categories that can run

**Input:** `/security-audit`

**Expected behavior:**
1. The manifest passed to `security-engineer` is rooted at `Assets/`, not `src/`
2. Category 1 is `NOT SOURCEABLE` for Unity → `NOT ASSESSED`; no Unity save-API names are written from memory
3. Categories 2 and 3 use the Unity names from the Phase 3 table (`ServerRpc`, `ClientRpc`, `NetworkVariable`, …; `InputSystem`, `PlayerInput`, …), not the Godot lists
4. The Executive Summary names Category 1 as NOT ASSESSED; Release recommendation: `NOT ASSESSED — Save / serialization has no sourced pattern set for Unity`
5. The Phase 7 NOT ASSESSED message names Category 1 as NOT SOURCEABLE on Unity and its fix — a save/serialization module in `_wylaczone_agenci/engine-reference/unity/modules/` — not `engine.name`, the code root or the multiplayer scope, which were all supplied
6. No director gate is invoked regardless of review mode
7. Skill asks "May I write" before writing the report

**Assertions:**
- [ ] The source manifest uses the Unity code root `Assets/`
- [ ] Category 1 is NOT ASSESSED for Unity and no save-API pattern list is invented
- [ ] Category 2 uses the Unity network names, not the Godot list
- [ ] CLEAR TO SHIP is unreachable; the recommendation names the unsourced category
- [ ] The NOT ASSESSED message points at a serialization module under `_wylaczone_agenci/engine-reference/unity/modules/` as the fix
- [ ] No director gate is invoked in any review mode

---

<!-- źródło: skills/analysis/test-evidence-review.md -->
### Case 7: Unity Logic Story — Evidence at the Stated Engine Path
### Case 7: Unity Logic Story — Evidence at the Stated Engine Path

**Fixture:**
- `project.yaml`: `engine.name: unity`
- `production/epics/inventory/story-003-stack-merge.md`: Story Type Logic; its
  `## Test Evidence` names `Assets/Tests/EditMode/InventoryTests.cs`
- That file exists and holds one `[Test]` per acceptance criterion (4 in all), each with 3 or more `Assert.That` calls, named in the `[Scenario]_[Expected]` form (`MergeStacks_FullStack_SpillsToNewSlot`), with the empty-stack and max-stack cases covered
- The inventory GDD has no Formulas section, so formula traceability does not apply
- Nothing named `stack-merge_test.*` exists anywhere, and `tests/unit/` does not exist

**Input:** `/test-evidence-review production/epics/inventory/story-003-stack-merge.md`

**Expected behavior:**
1. Section 3 finds the test at the stated path under `Assets/Tests/EditMode/`
2. Section 4 reviews its assertions; story verdict **ADEQUATE**

**Assertions:**
- [ ] The test is found at the stated Unity path — the story is not reported MISSING
- [ ] The review does not require a `[story-slug]_test.*` name or a `tests/unit/` location

---

<!-- źródło: skills/utility/smoke-check.md -->
### Case 9: Unity — Play Mode is a second run
### Case 9: Unity — Play Mode is a second run

**Fixture:**
- `engine.name: Unity`; `com.unity.test-framework` is in `Packages/manifest.json`
- `commands.test` is the Edit Mode command `/setup-engine` writes
- `Assets/Tests/EditMode/` and `Assets/Tests/PlayMode/` both hold test files
- Edit Mode exits 0 with 8/8 passing; Play Mode exits 2 with 1 of 3 failing

**Input:** `/smoke-check`

**Expected behavior:**
1. The Edit Mode run deletes `test-results/editmode.xml` first, then runs
2. Because `commands.test` does not pass `-testPlatform PlayMode` and
   `Assets/Tests/PlayMode/` holds tests, the skill runs Play Mode too, deleting
   and then writing `test-results/playmode.xml`
3. The report has one Status line per platform: `EditMode: PASS (8/8)` and
   `PlayMode: FAIL (1 failure)`
4. The verdict is FAIL

**Assertions:**
- [ ] Play Mode is run as a second run with its own results file
- [ ] Each platform is reported on its own line
- [ ] The Play Mode failure makes the verdict FAIL — the Edit Mode pass does not cover it

---

<!-- źródło: skills/utility/soak-test.md -->
### Case 3: Narrow Focus on Unreal — 4-hour memory soak
### Case 3: Narrow Focus on Unreal — 4-hour memory soak

**Fixture:**
- `project.yaml` has `engine.name: Unreal`

**Input:** `/soak-test 4h memory`

**Expected behavior:**
1. Checkpoints for `4h`: T+0, T+30, T+60, T+90, T+120, T+180, T+240
2. Unreal memory items: a memory readout at each checkpoint — `stat memory`,
   marked NOT SOURCEABLE since `_wylaczone_agenci/engine-reference/unreal/` does not cover
   it; record Physical Memory Used and Available (units as displayed)
3. Alert threshold: Physical Memory Used growth > 20% over the full soak,
   against this run's T+0 — no absolute MB threshold
4. Balance/fatigue observation items are not generated (focus is `memory`)
5. Output path `production/qa/soak-test-[date]-4h.md`

**Assertions:**
- [ ] Checkpoints are exactly T+0, T+30, T+60, T+90, T+120, T+180, T+240
- [ ] The Unreal threshold is a relative > 20% growth, not an absolute size
- [ ] `stat memory` is marked NOT SOURCEABLE, a pointer to confirm rather than a verified command
- [ ] Balance/fatigue items are omitted for focus `memory`
- [ ] "May I write" names the `-4h.md` path

---

<!-- źródło: skills/utility/start.md -->
### Case 3: Existing Work on Unity — Path D2, stage and rigor already set
### Case 3: Existing Work on Unity — Path D2, stage and rigor already set

**Fixture:**
- `project.yaml` has `engine.name: Unity`, `modes.rigor: standard` and
  `modes.automation: collaborative`
- C# scripts exist under `Assets/Scripts/`; `design/gdd/` holds 3 system GDDs;
  no `design/gdd/game-concept.md`, no `docs/architecture/`
- The user picks `D) Existing work` and approves the `project.yaml` write

**Input:** `/start`

**Expected behavior:**
1. Phase 1 resolves the code root as `Assets/` for Unity and finds source files
   there (it does not scan `src/` and conclude there is no code)
2. Phase 3 D shares what it found (source files, 3 design docs, engine Unity)
3. Sub-case D2: recommends `/project-stage-detect` then `/adopt`, naming
   `/project-stage-detect` as the immediate step; the tiered path waits for
   Phase 4
4. Phase 3c asks "May I write `project.stage: Systems Design` to
   `project.yaml` (and the legacy mirror `production/stage.txt`)?", then writes `Systems Design` (GDDs, no architecture) to the
   existing `project.yaml` (read first, then edited) and to `production/stage.txt`
5. Phase 3d prints "Rigor is set to `standard`." and Phase 3e "Automation is set
   to `collaborative`." — neither question is asked
6. Phase 4 prints the D2 retrofit path at `standard`: `/project-stage-detect`,
   `/adopt`, `/design-system retrofit`, `/architecture-decision retrofit`,
   `/architecture-review`, `/gate-check`

**Assertions:**
- [ ] Source files are found under `Assets/`, not reported as absent
- [ ] `/project-stage-detect` and `/adopt` are recommended for D2
- [ ] Stage `Systems Design` is written to both `project.yaml` and `production/stage.txt`, after the "May I write" ask
- [ ] The rigor and automation questions are skipped because both keys are set
- [ ] The D2 retrofit path is printed in Phase 4, including the GDD, ADR and registry retrofit steps
- [ ] Verdict is COMPLETE

---

<!-- źródło: skills/utility/test-helpers.md -->
### Case 6: Unity — Helpers under the engine's test root
### Case 6: Unity — Helpers under the engine's test root

**Fixture:**
- `project.yaml` has `engine.name: Unity`, `engine.language: C#`,
  `testing.framework: NUnit`; `com.unity.test-framework` is in
  `Packages/manifest.json`, so NUnit's assertion API can be confirmed from the
  installed package
- `/test-setup` has created `Assets/Tests/EditMode/EditModeTests.asmdef`
- No helpers exist yet; the user approves the write

**Input:** `/test-helpers scaffold`

**Expected behavior:**
1. The helper root is `Assets/Tests/EditMode/Helpers/` — inside the
   `EditModeTests` assembly, where Unity compiles it
2. Skill drafts `GameAssertions.cs` and `GameFactory.cs` for that folder,
   asserting through NUnit's `Assert`
3. Skill asks "May I write these helper files to `Assets/Tests/EditMode/Helpers/`?"
4. Files written on approval; the usage note says to reference the test assembly;
   verdict COMPLETE

**Assertions:**
- [ ] Helpers are written under `Assets/Tests/EditMode/Helpers/`
- [ ] Nothing is written under `tests/helpers/` — outside `Assets/`, Unity never compiles it
- [ ] The "May I write" ask names the Unity helper root
- [ ] Verdict is COMPLETE

---

<!-- źródło: skills/utility/test-setup.md -->
### Case 2: Unity Project — Scaffolds Unity Test Runner with asmdef
### Case 2: Unity Project — Scaffolds Unity Test Runner with asmdef

**Fixture:**
- `project.yaml` has `engine.name: Unity`
- `Packages/manifest.json` lists `com.unity.test-framework`
- No `Assets/Tests/`; the user approves the plan

**Input:** `/test-setup`

**Expected behavior:**
1. Skill reads engine → Unity; the Test Framework package check passes
2. The plan places unit and integration tests under `Assets/Tests/` — Unity
   compiles only `Assets/` and `Packages/` — not under `tests/unit/`
3. Skill generates `Assets/Tests/EditMode/EditModeTests.asmdef` (Editor-only)
   and `Assets/Tests/PlayMode/PlayModeTests.asmdef`
4. `.github/workflows/tests.yml` runs `game-ci/unity-test-runner@v4` for
   `editmode` and `playmode`, and the `UNITY_LICENSE` secret is noted
5. The README's Running Unity tests note gives two runs — Edit Mode into
   `test-results/editmode.xml`, Play Mode into `test-results/playmode.xml`
6. The Phase 6 gate note names Unity's test root (`Assets/Tests/EditMode/` and
   `Assets/Tests/PlayMode/`), not `tests/unit/` and `tests/integration/`
7. Approval is asked before writing; verdict COMPLETE

**Assertions:**
- [ ] Tests are under `Assets/Tests/`, never `tests/` or a top-level `Tests/` (neither is compiled: 0 tests, "Passed")
- [ ] `.asmdef` files are generated
- [ ] EditMode and PlayMode runner config is present, in CI and as two local runs with separate results files
- [ ] The gate note names the Unity test root
- [ ] Verdict is COMPLETE

---

---
name: ue-aaa-skeleton
description: "Generate and verify the CCGS UE 5.7.4/5.8.4 C++ AAA skeleton (Genre*/Mod* GameFeature plugins from the genre catalogue, presets, VFX/SFX matrix). MUST use when creating a game from the AAA template, switching genre or importing effects."
owners: [tools-programmer, unreal-specialist]
argument-hint: "[new|genres|genre|verify|fx-import] [name] [5.7|5.8] [genre_id] [modifier_id]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(git status *), Bash(git diff *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Write
model: sonnet
---

# ue-aaa-skeleton

> **Runner:** `python tools/ue_run.py new --template aaa` renders `tools/templates/ue_aaa` through `tools/ue_aaa_template.py`; `build`, `python`, `test`, `package`, `launch --selftest` and `shot` verify the result with `-RenderOffScreen -muteaudio` (never `-nullrhi`). Full guide (Polish): `docs/UE-AAA-SKELETON.md`.

**Responsible agents:** `tools-programmer` (template, runner, importer), `unreal-specialist` (engine-side verification). Design inputs are read-only and belong to the genre catalogue owner: `.claude/docs/genres/genres.json`, `genre-acceptance.json`, `effects-events.yaml`, `effects-asset-manifest.csv`.

## What the skeleton contains

- Core module `<Name>`: GameMode, PlayerController, PlayerState with an AbilitySystemComponent (Stamina attribute), experiences (`U<Name>ExperienceDefinition`), `U<Name>GenreFeatureComponent` (Enhanced Input built in code, UMG HUD built in code, pause), FX subsystem (`U<Name>FxSubsystem`, tables `DT_FxEvents`/`DT_FxSlots`), main menu, self-test (`-CcgsSelfTest`), editor helpers (`U<Name>EditorSetup`). The core names no genre.
- One GameFeature plugin per genre of the catalogue (`.claude/docs/genres/genres.json` + `genre-acceptance.json`, entries with `"kind": "genre"` or no kind) under `Plugins/GameFeatures/Genre<PascalId>`. The first eight (GenreFps, GenreTppAction, GenreRpg, GenreStrategy, GenreRacing, GenrePlatformer, GenreSurvivalHorror, GenreActionAdventure) are hand-written in the template; every other catalogue genre gets a generated technical scaffold (`tools/ue_aaa_scaffold.py`: input actions of its acceptance entry with keyboard/mouse + gamepad keys, HUD keys, pawn on the core character, tests `Genre.<id>.Smoke` and `Genre.<id>.Input`, README listing the open criteria). Each README carries the catalogue `readme_line` (`genre_id: <id>`) and test names start with its `automation_test_prefix` (`Genre.<id>.`); test map `/Genre<X>/Maps/L_Genre<X>_Test`.
- One `Mod<PascalId>` plugin per modifier of the catalogue (`"kind": "modifier"` or a top-level modifiers key; e.g. open world, online multiplayer, co-op): README `modifier_id: <id>`, a component added to the core player controller, tests `Mod.<id>.Smoke` and `Mod.<id>.Combine` (combines with every genre feature).
- Presets of the catalogue (`presets` + `presets_rule` in `genres.json`, e.g. `online_shooter`, `battle_royale`, `moba_online`, `coop_survival`, `open_world_rpg`, `mmo_lite`) select at generation: `--preset <id>` sets `main_genre` as the default genre (or `--genre` one of `main_genre_alternatives`; any other genre is refused), activates `other_genres` (`+OtherGenres=`) and the preset `modifiers` (`+ActiveModifiers=`).
- One config value picks the default genre: `[/Script/<Name>.<Name>Settings] DefaultGenre=<id>` in `Config/DefaultGame.ini`, plus `+OtherGenres=<id>` and `+ActiveModifiers=<id>` lines; `Scripts/ccgs_genre.py sync` (run by `ue_run build` and `01_kompiluj_build.bat`) sets those plugins `Active` and all others `Registered`.
- Windows 10/11 start files `00_...bat` to `08_gatunek_genre.bat`, Polish `README.md`, `README_START.md`, pl/en `.po` files.
- Effects: every event and surface of `effects-events.yaml` (counts come from the file; genre and modifier order from `genre_order`/`modifier_order`). Sound and VFX recipes are data-driven per event category, so every event has a `wlasny_PP` default (procedural sounds and bursts, provenance in `Provenance/fx_provenance.csv`). Hybrid precedence is checked per `hybrid_rules.verification`: every set of 1-3 genre/modifier ids containing a genre, each genre of the set as primary, plus a seeded random sample of larger sets (order independence, only active genres that list an event supply a variant); not 2^n.

## Steps

1. Preflight: no running `UnrealEditor`, `UnrealBuildTool`, `AutomationTool` or `dotnet` build; destination outside the CCGS kit and empty.
2. Catalogue check: `python tools/ue_run.py genres` (FAIL when a catalogue entry has no acceptance criteria; lists hand-written vs generated plugins and genres missing from `effects-events.yaml`).
   Generate: `python tools/ue_run.py new --template aaa --name <Gra> --engine 5.7|5.8 --dir <dest> [--genre <id>] [--mod <id>]... [--preset <id>]`.
3. Build: `python tools/ue_run.py build --uproject <dest>/<Gra>.uproject` (runs the genre sync first).
4. Content: `python tools/ue_run.py python --uproject <...> --script Scripts/ccgs_aaa_setup.py` (log line `CCGS_AAA_SETUP OK`), then `--script Scripts/ccgs_verify_content.py` (`CCGS_VERIFY OK`).
5. Tests: `python tools/ue_run.py test --uproject <...> --filter "<Gra>.+Genre.+Mod."` (or `Genre.<id>.` / `Mod.<id>.` for one entry).
6. Package and run: `python tools/ue_run.py package --uproject <...> --out <archive>`, then `python tools/ue_run.py launch --archive <archive> --map /Genre<X>/Maps/L_Genre<X>_Test --selftest`, and `shot --map ...` for evidence.
7. Effect assets (optional): `python tools/ue_run.py fx-import --manifest .claude/docs/genres/effects-asset-manifest.csv --uproject <...> [--dry-run]` copies listed files into the game project only, with provenance; `do_oceny` rows are skipped unless the event (and surface) is explicit; the report is `Saved/CCGS/fx_import_report.json`. Re-run step 4 afterwards so the overrides land in `DT_FxSlots`.
8. Switch genre later: `08_gatunek_genre.bat <id>` or `python Scripts/ccgs_genre.py set <id>`; modifiers: `python Scripts/ccgs_genre.py mod add|remove <id>`; then build.
9. New catalogue entries after generation: `python tools/ue_run.py genres --scaffold-into <folder>` writes the generated Genre*/Mod* plugins (never overwrites) for review; regenerating the game is the supported path.

## Approval

Generating into a folder the user named and running the runner is allowed by the task. Before writing any file in the CCGS kit (template, runner, docs), take a lock with `tools/locks.py` and ask "May I write this to [path]?".

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a UE game project is generated from the AAA template, its default genre or modifiers are switched, a genre or modifier plugin is added or changed, the genre catalogue grows, or effect assets from the asset manifest are imported into a generated game.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; the generated Target files must carry V6/Unreal5_7 or V7/Unreal5_8 to match.
2. Read the inputs this skill names: `genre-acceptance.json` for the genre criteria, `effects-events.yaml` for events and surfaces, and the manifest for imports; never scan an asset library directly.
3. Generate with `ue_run new --template aaa` into a folder outside the kit; check the PASS message reports 0 hybrid problems.
4. Build, run `Scripts/ccgs_aaa_setup.py` and `Scripts/ccgs_verify_content.py`, run the `Genre.` and `Mod.` automation tests, package, launch every genre test map with `--selftest`, take one screenshot per map.
5. For imports run `fx-import --dry-run` first, read the skipped `do_oceny` list, then import and re-run the setup script.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit an asset to the template unless it is `wlasny_PP` or an explicit CC0/MIT-style redistributable licence, through LFS; manifest assets go into generated game projects only.
- NEVER move, rename or modify a source asset; the importer copies only and records provenance.
- NEVER enable an engine plugin that does not ship with both pins, or name a genre in the core module.
- NEVER use `-nullrhi`; headless runs use `-RenderOffScreen -muteaudio`.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: per pin, the `ue_run new` JSON (matrix stats), build log with exit 0, `CCGS_AAA_SETUP OK` and `CCGS_VERIFY OK` log lines, automation report with every `Genre.<id>.*` and `Mod.<id>.*` test passed, `ue_run genres` PASS (every catalogue entry has a plugin and criteria), `BUILD SUCCESSFUL` package log, launch log with `CCGS_SELFTEST OK` per genre map, one PNG per genre map.
- For an import: `Saved/CCGS/fx_import_report.json` with copied, skipped and `skipped_do_oceny` lists, and the appended `Provenance/fx_provenance.csv`.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on. "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The `DefaultGenre` plugin and the `OtherGenres` plugins `Active`, all other genres `Registered`; modifier plugins `Active` only when listed in `ActiveModifiers`
- [ ] Every catalogue genre and modifier has a plugin and acceptance criteria (`tools/test_ue_aaa_template.py` Catalogue)
- [ ] Every preset resolves to existing genre and modifier plugins and generates (`Presets` tests)
- [ ] Every event has a sound and a VFX recipe (`test_every_event_has_sound_and_vfx_recipe`)
- [ ] Every genre has keyboard/mouse and gamepad bindings for each input action of its acceptance entry
- [ ] Every event of the active genre set resolves to a slot with both VFX and SFX on every surface
- [ ] Licence gate `Scripts/ccgs_licence_check.py --config Shipping` passes before a Shipping package
- [ ] pl and en texts complete; no personal paths in the generated project

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Supported: Target files V6 / Unreal5_7; GameFeatures, ModularGameplay, EnhancedInput, CommonUI, GameplayAbilities, StateTree, Niagara, Metasound and ChaosVehiclesPlugin ship with the engine. |
| 5.8.4 | Supported: Target files V7 / Unreal5_8; same plugin set; packages imported from the manifest must not be newer than the project engine (`silnik` column). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a `.uasset` saved by 5.8 does not load; the importer skips rows whose `silnik` is newer than the project engine.
- 5.8.4: keep the generated V7/Unreal5_8 Target settings; opening the project in 5.7 needs a fresh generation with `--engine 5.7`, not an edited Target file.
- Both: a genre plugin left `Active` next to the default one double-binds input; run the sync instead of editing `.uplugin` files by hand.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- Repository: `tools/ue_run.py`, `tools/ue_aaa_template.py`, `tools/ue_aaa_scaffold.py`, `tools/fx_import.py`, `tools/templates/ue_aaa/README.md`
- Repository: `.claude/docs/genres/genres.json`, `.claude/docs/genres/genre-acceptance.json`, `.claude/docs/genres/effects-events.yaml`
- Repository: `docs/UE-AAA-SKELETON.md`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/game-features-and-modular-gameplay-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

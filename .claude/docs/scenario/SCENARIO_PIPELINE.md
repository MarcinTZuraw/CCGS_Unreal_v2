# Scenario pipeline - production in the author's order

Machine-readable source: `scenario-pipeline.yaml` (JSON-compatible YAML; drop `#` lines, parse as JSON).
Agent rules: `.claude/rules/author-scenario.md` (loaded through `.claude/rules/team-protocol.md`).
Test: `python -m pytest -q tools/test_scenario_pipeline.py`.

## Hard rule
Only the human author approves the scenario and any scenario change. Agents never approve or decide
on the author's behalf; they only propose and ask.

## Whole scenario first
`gate.whole-scenario`: no stage after `author.scenario` starts until the whole scenario passes
`scenario_completeness` (checks SCN-01..SCN-12: all SC-* sections filled, every act, chapter and scene
written, endings defined, SC-OPEN without open items, no unfinished-work markers or placeholders, version
not `SV-DRAFT`, approval record sha256 matches). One failed check blocks everything. `per_scene` and
`per_system` are work units after the gate only. Example that passes: `example/scenario.example.md`;
fixture that must fail: `example/scenario.incomplete.example.md`.

## What the file holds
| Key | Content |
|---|---|
| `scenario_spec` | scenario file, template, approval record, proposal path, section ids, `scenario_version` format and stamps |
| `gates`, `scenario_completeness` | the whole-scenario gate and its machine checks (pure data for step.py) |
| `departments`, `department_notes` | nine studio departments: lead, members, ordered `approval_chain` (see STUDIO_STRUCTURE.md) |
| `milestones`, `milestone_rule`, `criterion_types` | seven milestones with stages, `entry_criteria`, `exit_criteria` (stable ids) |
| `artifacts` | stable id, path globs (+ exclude), exactly one owner, readers, proposers, producing stage, sample paths |
| `stages` | stable id `<phase>.<step>`, order, one owner, inputs, outputs, done_when, scenario scope, `hand_to`, `handoff` |
| `agent_access` | per agent (40 + `user`): owned paths, read-only artifacts, proposals, stages |
| `handoff_contract` | the existing team.py CARD plus four pipeline fields |
| `enforcement_spec_for_technical_side` | what team.py, step.py and locks.py are to check (implemented on the technical side) |
| `open_decisions_for_author` | choices only the author makes |

## Ids
- Scenario sections: `SC-META`, `SC-PREMISE`, `SC-TONE`, `SC-CAST`, `SC-STRUCTURE`, `SC-ENDINGS`, `SC-OPEN`;
  act `A01`, chapter `A01.C02`, scene `A01.C02.S03`. Approved ids are never reused or renumbered.
- `scenario_version`: `SV-<YYYYMMDD>-<NN>` (approval date + sequence), draft `SV-DRAFT`.
  Markdown stamp on line 1: `<!-- scenario_version: SV-20261127-01 -->`.
- Stages: `<phase>.<step>`; phases and step ids reuse `.claude/docs/workflow-catalog.yaml`
  (`catalog_step`); stages without a catalog step have `catalog_step: null`.
- Artifacts: kebab-case ids.

## Stage order (summary)
author.scenario -> concept (engine-setup, game-concept, narrative-canon, art-bible, map-systems)
-> systems-design (design-system, balance, audio-direction, review-all-gdds, world-locations,
narrative-content, level-design) -> technical-setup (architecture, engine-config, ADRs, review,
control-manifest, accessibility, interaction-patterns, test-setup, ci) -> pre-production (asset-spec,
prototype, epics, stories, sprint-plan) -> production (implement, content) -> polish (perf, playtest,
security, release-checklist). Full list with inputs, outputs and done criteria: `stages` in the YAML.

## Ownership
Every game data path belongs to at most one artifact, and every artifact to exactly one owner.
Path-level splits resolve the overlaps of the earlier folder lists: `design/gdd/` (concept and
cross-review: creative-director; system GDDs and index: game-designer), `design/narrative/`
(canon and scene-breakdown: narrative-director; characters and scenes: writer; world: world-builder),
`Source/` and `Content/` (area folders per specialist; the rest of `Source/` unreal-specialist, of `Content/` art-director),
`production/` (sub-folders per lead; tool-managed folders written only through the tools).
A stage owner is accountable for the stage; each output is written only by its artifact owner.
Executors write: after the whole-scenario gate and `step.py begin --stage <stage>`, the specialist that owns
an artifact writes its work units there (`tests/**` qa-tester, `SourceArt/**` technical-artist, `Source/**`
outside the area folders unreal-specialist, `Content/UI/**` ue-umg-specialist, `Source/*/UI/**` ui-programmer).
Department leads are proposers on those paths and approve at milestones (`exit_review` + `approval_chain`);
the author gives the final sign-off.

## Criterion data (`criterion_formats`)
The milestone criterion types that cannot be read from prose carry fixed data fields (the gate fails closed:
a missing field, file or id = not met). Scene ids of any file are its scenario stamp ids
(`<!-- scenario_ids: A01.C01, A02 -->`, written by `team.py scenario stamp <file> --ids ..`); an id covers
the ids below it by whole segments (`id_match: prefix`).

| Type | Fields | Met when |
|---|---|---|
| `story_status` | `stories` (glob), `scene_ids_source: stamp`, `status_field`, `status`, `scope` (`all` / `field` + `field`, `value` / `scene_ids_of` + `file`), `min_matches`, `ignore_status` | at least `min_matches` stories in scope, each with `<status_field>: <status>` (`status_line_regex`) |
| `coverage` | `source` (glob), `scene_ids_source: stamp`, `against: scenario_scene_ids`, `skip_cut_scenes`, `id_match`, `min_files`, optional `require_field` (`field`, `path_template`) | every non-cut scene id of the approved scenario is covered by a counting file |
| `command` | `command`, `evidence` (`production/milestones/<milestone>/evidence/<name>.json`), `evidence_format: ccgs.command-evidence/1`, `expect` (object) | the evidence file has every required field, the same command, the current `scenario_version`, a matching `log_sha256`, and every `expect` key holds |

Evidence file `ccgs.command-evidence/1` (JSON): required `schema`, `command`, `exit_code`, `started_at`,
`finished_at` (ISO 8601 UTC), `scenario_version`, `log`, `log_sha256`; optional `passed`, `failed`, `errors`,
`skipped`, `error_lines`, `engine_version`, `engine_pin`, `configuration`, `platform`, `by`. The gate never
runs the command; the agent that ran it writes the file. Criteria with this data: MS-PRE_PRODUCTION-EX-23,
MS-VERTICAL_SLICE-EX-04/05, MS-ALPHA-EX-02/03, MS-BETA-EX-03, MS-RELEASE_CANDIDATE-EX-02/03.

## Flow of a scenario change
1. An agent writes an SP proposal in its workspace and asks the author. 2. The author edits the
scenario or rejects. 3. Only on the author's command a new `scenario_version` is recorded with
`changed_ids`. 4. Owners of outputs covering those ids re-check them.

## Example
`example/scenario.example.md` and `example/plan.example.json` show the format; the test checks them.

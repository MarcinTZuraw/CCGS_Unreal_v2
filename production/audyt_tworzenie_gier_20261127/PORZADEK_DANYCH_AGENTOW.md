# Agent data order — audit and technical enforcement (2026-11-27)

Goal (the game author's orders): agents are to have their data arranged so they do not tangle their own work, and instead work
successively, following the scenario given by the game author. Addition: the scenario first — without the whole
scenario, work does not start; agents work inside the system, not chaotically.

Split: the design side (game-designer) delivered the design data — `.claude/docs/scenario/scenario-pipeline.yaml`
(33 stages in order, 84 artifacts with one owner, the `scenario_version` format, a handoff template, an enforcement
specification), the rule `.claude/rules/author-scenario.md`, and the static test `tools/test_scenario_pipeline.py`.
The technical side (this document) delivered enforcement at work time: `tools/data_order.py` and the wiring into
`tools/team.py`, `tools/locks.py`, `tools/step.py`, and the hook `.claude/hooks/data-order-brief.sh`.

## 1. Audit — state before the change

### 1.1 Sources of truth

| Data | File | Who approves | Notes |
|---|---|---|---|
| Project truth | `PROJECT_TRUTH.md` + `production/truth/approval.json` (sha256) | the author; `governance.can_approve` also allows directorate agents | currently unapproved (the hash does not match) |
| Author scenario | absent before the change; now `design/scenario/scenario.md` + `production/truth/scenario-approval.json` | the author | the scenario file does not exist yet |
| Stage order | `production/stage.txt`, `set-stage.sh`, `/gate-check` | — | advisory only ("nothing stops the user working") |
| Path ownership | `production/team/hierarchy.json` → `owns` | — | used only to display the board, with no write block |
| Department boundaries | `production/team/boundaries.json` (`boundaries.py`) | — | enforced in `locks.py` for departments, not for individual files |
| Handoffs | `production/handoffs/HO-*.md` (`team.py handoff`) | the receiver | not tied to a stage or a scenario version |

### 1.2 Main findings

1. **Overlapping ownership.** 13 identical patterns in `owns` had two or three owners each:
   `design/gdd/` (×3), `design/narrative/` (×3), `Source/`, `Source/*/Net/`, `Content/UI/`, `SourceArt/`, `design/art/`,
   `design/audio/`, `design/balance/`, `docs/architecture/`, `production/qa/`, `tests/`, `Source/*/Private/Tests/`.
   Two agents could legally write the same file.
2. **No ownership enforcement.** `owns` served only the board (`board`) and the team README; locks (`locks.py`)
   checked lock conflicts and department boundaries, but not whether the agent owns the file.
3. **Stages advisory only.** `set-stage.sh` and `/gate-check` blocked nothing; `step.py begin` checked STOP,
   tools, and locks, but not stage order. An agent could start a stage before its input existed.
4. **Director gates only in the prompts.** Directorate approvals existed as text in the agent prompts.
5. **Handoffs without a stage and a version.** The handoff card did not say which stage it closes, on which scenario version
   it was made, or which artifacts it hands over; after a scenario change nothing marked stale cards.
6. **No scenario and no version stamps.** There was no scenario file, version, change history, or stamps in
   artifacts. A scenario change had no way to reach the agents.
7. **Agents do not read the scenario first.** Only one agent file mentioned `PROJECT_TRUTH.md`; none of the 40
   told them to read the scenario before work.
8. **Project truth approvable by directorate agents.** `governance.can_approve` allows the directorate — that stands in
   contradiction to the rule "agents never approve project truth". Not changed (author decision, section 4).
9. **Change propagation descriptive only.** `coordination-rules.md`: "the producer coordinates" — with no mechanism.
10. **`production/**` entirely with the producer** in the new map (including the audit folders). Team registries
    (`production/team`, `handoffs`, `journal`, `locks`, and so on) are written by kit tools and are excluded from the check.

## 2. What is enforced now, and how

Source: `.claude/docs/scenario/scenario-pipeline.yaml` (read only; the owner is the design side).
When the file and `owns` from `hierarchy.json` differ, the design file wins; the other differences are printed by
`python tools/team.py owner reconcile` and `team.py validate` (WARN).

| Check | Where | Refusal |
|---|---|---|
| A write to a game-data path only by the artifact owner | `locks.py acquire`, `guard`, `guard-bash` (hook `lock-guard.sh`) | `OWNERSHIP not-owner` / `unowned-path` / `ownership-conflict` |
| No agent writes `design/scenario/**` or `production/truth/scenario-approval.json` | same | `OWNERSHIP scenario-author-only` |
| Scenario first: no game-data write by an agent before the whole scenario is approved (outside their own folder and proposals; no mode turns this off) | same | `OWNERSHIP scenario-first` |
| A write to an artifact of a stage that is closed | same | `OWNERSHIP stage-gate` |
| Every step before the whole scenario is approved — every agent, every stage after `author.scenario`; only steps with `--paths` entirely outside game data pass (kit maintenance) | `step.py begin` | exit 1, `stage_scenario_*` |
| A step of a closed stage (`--stage S` or the stage implied by `--paths`) | `step.py begin` | exit 1, `stage_<cause>` |
| A stage of the next milestone before the previous milestone's exit criteria are met and signed | `step.py begin`, guard | `milestone_exit` |
| A file in two artifacts, a game-data file with no owner, an unknown owner, a stage without one owner, an input from a later stage, the author as an agent | `team.py validate` | ERROR |
| A stage handoff on an older scenario version whose ids changed | `team.py handoff set … accepted/done` | exit 2 |
| An unreadable design file | all of the above | refusal (fail-closed) |

A stage is open when: the caller owns the stage (or its output artifact); the scenario matches the
author's approval record (sha256, `scenario_version` in the format `SV-YYYYMMDD-NN`, approved by the author, never by an agent);
project truth is approved; every input from an earlier stage has a handoff card in state `done`, with the four
fields (`Stage`, `Scenario version`, `Scenario ids`, `Artifacts`) on the approved version — or on an older one, if
no later change touched its ids (`A01` covers `A01.C02.S03`, `whole` covers everything).

The whole scenario (`team.py scenario check`): checks SCN-01..SCN-11 from the `scenario_completeness` block of the design
file (text normalized to LF; the same verdicts as the design side's reference implementation — a conformance
test guards that), SCN-12 = approval (sha256 of the normalized text, version = the stamp, approved by the author).
One failed check = a block; there is no start from a single scene or act. `scenario approve` refuses an
incomplete scenario, writes the new version into the stamp and into `SC-META`, checks the whole again, and only then computes
sha256. No switch: `CCGS_STAGE_MODE` was removed, and `CCGS_OWNERSHIP_MODE` does not lift the scenario rule.
A scenario change after approval closes every stage until approval again; `changed_ids` mark
stale artifacts and cards, and dependent stages wait for a fresh handoff.

Milestones (concept, pre-production, vertical slice, alpha, beta, release candidate, gold) and the nine departments from
the design file: milestone stage N starts only when entry criteria N are met and every exit criterion of the
previous milestone is met. Checked types: `stage_done`, `scenario_gate`, `exit_review` (a review file + approvals
in order according to `approval_chain`, the department head first), `author_signoff` (a write only on the author's order),
`file_glob`, `glob_none_with`, `milestone_exit`. Commands: `team.py milestone list|check|approve|skip|signoff`.
Approvals and signatures are tied to the scenario version — after a scenario change they must be repeated.

Scenario version and changes: `team.py scenario approve --by <author> --changed-ids …` appends history
(`production/truth/scenario-history.jsonl`), and the owners of stale artifacts and cards get a message in the inbox.
`team.py scenario stamp` writes the stamp (a comment on the first line of `.md`, the key `scenario_version` in YAML/JSON,
a file `<file>.scenario.json` for the rest); `team.py scenario stale [--strict]` shows what is stale.

At the start of every agent the hook `data-order-brief.sh` (SubagentStart) states: what to read first (the scenario and its
version, project truth), their own paths, and the state of their own stages. It never blocks.

Exclusions: calls with no agent identity (no `agent_type`/`CCGS_AGENT`) and the author pass; kit paths
(`tools/`, `.claude/`, `docs/` outside `docs/architecture/`) are checked only where an artifact maps them.
No `tools/data_order.py` in a copied kit: without the design file the tools work as before, with the file —
agent writes are rejected; `team-init.py` already copies `data_order.py`.
Modes: `CCGS_OWNERSHIP_MODE=enforce|warn|off`, `CCGS_STAGE_MODE=off`, `CCGS_PIPELINE_FILE=<path>`.
Paths are compared case-insensitively (Windows), the same glob rules as in the design test
(the conformance test guards that).

### 2.1 Conflict simulations (tests `tools/test_data_order.py`)

| Simulation | Result |
|---|---|
| Two agents on one artifact | `validate` ERROR; the second agent's write rejected |
| A path with no owner | `validate` ERROR; the write rejected (`unowned-path`) |
| A stage before its input | `step.py begin`, `guard`, and `stage check` refuse |
| An agent writing the scenario or the approval record | refusal in `acquire`, `guard`, `guard-bash` |
| An approval record changed by hand | `approval_invalid`, every stage closed |
| A scenario change | only artifacts/cards with touched ids go stale; an old card cannot be marked `done` |

## 3. Remaining differences `hierarchy.json` ↔ the design file (15, WARN)

creative-director: `design/gdd/**`, `design/narrative/**`, `design/art/**`; game-designer: `design/balance/**`;
gameplay-programmer: `Source/*/Private/Tests/**`; lead-programmer: `docs/architecture/**`; qa-tester: `production/qa/**`,
`tests/**`; sound-designer: `design/audio/**`; systems-designer: `design/gdd/**`; technical-artist: `SourceArt/**`;
ue-replication-specialist: `Source/*/Net/**`; ui-programmer: `Content/UI/**`; unreal-specialist: `Source/**`;
writer: `design/narrative/**`. The design file wins; fixing `owns` or the map belongs to the design side
and the author.

## 3a. Gaps in the design data (to be filled by the design side, not invented on the technical side)

1. `story_status` (criteria MS-VERTICAL_SLICE-EX-04, MS-ALPHA-EX-02, MS-BETA-EX-03): the scope is described in prose — a
   machine-readable scope is needed (a glob of stories or a list of scene ids). Until then the criterion is never met.
2. `coverage` (MS-PRE_PRODUCTION-EX-23, MS-ALPHA-EX-03): the rule is in prose — a pointer is needed to which field of which file
   carries the scene ids.
3. `command` (MS-VERTICAL_SLICE-EX-05, MS-RELEASE_CANDIDATE-EX-02, -EX-03): no evidence-file format (path, exit
   code, counters); the gate does not run builds itself.
4. `exit_review`: the definition speaks of a write through `team.py review`, but a review in the kit has one reviewer from
   the hierarchy; the approval chain is written by `team.py milestone approve` (production/milestones/approvals.jsonl).
   To be confirmed by the design side.
5. Skipping an optional criterion: the "producer record" is written by `team.py milestone skip … --by producer`.

## 4. Game-author decisions (not taken by agents)

1. Approving project truth: `python tools/team.py truth approve --by user` (until then every stage is closed).
2. Creating `design/scenario/scenario.md` from the template (`.claude/docs/scenario/example/scenario.example.md`) and approving it:
   `python tools/team.py scenario approve --by user`; later changes: `… --changed-ids A01.C02,A03 --proposals SP-0001`.
3. The author role stays `user` (field `scenario_spec.owner`).
4. Whether directorate agents may approve project truth (`governance.can_approve`) — currently yes.
5. Open decisions from the design file (`open_decisions_for_author`, now six): departments in `departments.json` versus
   the studio's nine departments; the author's signature at concept and gold, or only gold;
   the owner and stage of `project.yaml`; ownership of stories; the scenario approval record as a separate file or a section
   of project truth.
6. The audit folder is in `production/**`, that is with the producer; this report was written under a lock from the technical task
   taken before the new rules were wired in — the next change to the report needs the producer or the author.
7. Until the scenario is approved, the producer also writes nothing in `production/**` outside the team registries
   (`production/team`, `handoffs`, `journal`, and so on) — that is how the "scenario first" rule works; whether it should stay that way.
8. `CCGS_OWNERSHIP_MODE=warn|off` and `CCGS_LOCK_MODE=off` still soften the ownership and lock rules (not the scenario);
   whether agents should have that switch.

## 5. Missing agent wiring (outside the technical scope)

The files `.claude/agents/*` were not changed. One "read first" line is needed: `python tools/team.py owner brief
<id>` and `.claude/rules/author-scenario.md` — to be done by the design side.

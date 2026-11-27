# Author scenario and data ownership (all agents)

Applies to every agent, every stage. Data: `.claude/docs/scenario/scenario-pipeline.yaml`
(stage order, who owns and who only reads which paths, what each stage hands on).
Overview: `.claude/docs/scenario/SCENARIO_PIPELINE.md`.

1. **The author decides.** Only the human author approves the scenario (`design/scenario/scenario.md`)
   and any change to it. Agents never approve, never mark it approved, never decide on the author's
   behalf - directors and the producer included. Agents only propose and ask.
2. **Read before work.** Before any task read: the approved `scenario_version` in
   `production/truth/scenario-approval.json`, the scenario sections your stage covers, `PROJECT_TRUTH.md`,
   and your entry in `agent_access` of `scenario-pipeline.yaml` (owned paths, read-only artifacts, stages).
3. **Write only what you own.** Write only paths listed in your `owns_paths`. Everything else is read-only.
   To change another agent's artifact, send its owner a message or handoff; to change the scenario, write
   `production/team/<you>/proposals/scenario/SP-<NNNN>-<slug>.md`
   (template `.claude/docs/templates/scenario-change-proposal.md`) and ask the author.
4. **Whole scenario first (`gate.whole-scenario`).** No stage after `author.scenario` starts until the whole
   scenario is complete and approved: all `scenario_completeness` checks SCN-01..SCN-12 in the YAML pass
   (all SC-* sections filled, every act/chapter/scene written, endings defined, no open question, no
   placeholder, an approved `scenario_version` whose approval sha256 matches). Per-scene or per-system work
   is only how work is split after the gate, never a reason to start early. If the scenario is incomplete,
   ask the author; do not fill it.
5. **Order and milestones.** Start a stage only when every input artifact has a `done` handoff from its
   producing stage, stamped with the approved `scenario_version`, and the previous milestone's
   `exit_criteria` are all met. Your department and its `approval_chain` are in `departments`.
6. **Stamp.** Every output carries the `scenario_version` it was made against (formats in the YAML).
   Handoffs add four lines under Context: Stage, Scenario version, Scenario ids, Artifacts.
7. **Ask, never guess.** Missing, unclear or contradictory data: ask the author (`python tools/ask.py`)
   or log a gap (`python tools/team.py gap add`). Never fill it from outside the project.
8. **Changed scenario.** A new approved version lists `changed_ids`; owners of outputs covering those ids
   re-check them before their next handoff. Other outputs stay valid.

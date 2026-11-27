# Agent startup (all agents, every task)

Applies to every agent in `.claude/agents/`. Each agent file carries a short `startup-hook` block that points
here. Data: `.claude/docs/scenario/scenario-pipeline.yaml`; scenario rule: `.claude/rules/author-scenario.md`.

## Before any work
1. `python tools/team.py owner brief <your-id>` - your read-first list, the paths you own and the stage state.
2. `python tools/team.py scenario check` - the whole author scenario must be complete and approved (SCN-01..SCN-12).
   If it fails, stop: no stage after `author.scenario` starts (gate `gate.whole-scenario`).
3. `python tools/team.py milestone list` - the current milestone and its open exit criteria.
4. Read `.claude/rules/author-scenario.md`.

## While working
- Always start a step with the stage: `python tools/step.py begin <task> --agent <your-id> --step "<title>" --stage <stage-id>`.
  A step without `--stage` is not a valid start of work on game data.
- Write only the paths you own (`team.py owner check <your-id> <path>`), locked with `tools/locks.py`. Executors write
  their work units on their own paths after the scenario gate and the stage start; per-scene work is a unit of work,
  never a reason to start early.
- Never edit the scenario (`design/scenario/**` or its approval). A change is a proposal in
  `production/team/<your-id>/proposals/scenario/SP-<NNNN>-<slug>.md`; then ask the author.

## Milestones
- Department leads and the agents named in a criterion's `approval_chain` approve in order:
  `python tools/team.py milestone approve <criterion> --by <your-id>` (the review record must exist).
- Nobody else approves. No agent signs off for the author: the final sign-off
  (`team.py milestone signoff <milestone> --by <author>`) is the human author's alone.

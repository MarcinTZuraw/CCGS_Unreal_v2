# Agent startup (all agents, every task)

Applies to every agent in `.claude/agents/`. Each agent file carries a short `startup-hook` block that points
here. Data: `.claude/docs/scenario/scenario-pipeline.yaml`; scenario rule: `.claude/rules/author-scenario.md`.

## Before any work
0. Studio launch gate: `python tools/td_launch.py allow-start`. Non-zero: **STOP**, except `technical-director`.
   Then `python tools/ccgs_load.py check --agent <you>`. Exit 3 (OVERLOAD/STALL): **do not** start another step; wait. Unreal Editor/UBT is allowed to keep using the machine. Cap: `CCGS_MAX_LIVE_STEPS` (default 3 in-progress checkpoints).
   Libraries, engine plugins and CCGS structure updates belong to that post. That agent does **web research**
   for both pins, then `python tools/td_launch.py research --by technical-director --notes "..." --source URL`
   and `python tools/td_launch.py update --by technical-director --kind none|applied`. CCGS START (`/start`,
   desk START) runs only after both records exist. Other agents do not invent library upgrades.
1. `python tools/team.py owner brief <your-id>` - your read-first list, the paths you own and the stage state.
2. `python tools/team.py scenario check` - SCN-01..SCN-12. If it fails **and** the current work is a stage after
   `author.scenario`, stop (`gate.whole-scenario`). If `project.stage` is `concept`, or the step `--stage` is
   `author.scenario`, or the task is kit/docs/tools with no game stage: print the incompleteness, treat as
   **NOT ASSESSED**, continue. Do not fill SCN sections. Do not skip the gate once the owner has left `concept`.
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

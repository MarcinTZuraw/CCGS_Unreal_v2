# Task card (v1.3.0 draft)

Every handoff (`python tools/team.py handoff new`) is a task card. `team.py` writes it to `production/handoffs/HO-*.md`
and refuses (exit 2, nothing written) when a field is missing or breaks its rule. `handoff check <id>` and
`handoff set <id> accepted|done` apply the same rules again. The field set is the same as the Godot kit's proposal.

| Field | Option | Rule |
|---|---|---|
| Who | `--to` | exactly one agent from `.claude/agents/` |
| Supervisor | `--supervisor` | an agent above Who in `hierarchy.json` (or `user`); default: Who's `reports_to` |
| Level | (automatic) | `tier 1 - director`, `tier 2 - lead`, `tier 3 - specialist` from `hierarchy.json` |
| Goal | `--goal` | one sentence: what exists when the task is finished |
| Inputs | `--inputs` | repo-relative file paths that exist; no folders, no wildcards |
| Outputs | `--outputs` | repo-relative file paths the task creates or changes; no folders, no wildcards |
| Done when | `--done-when` | checkable: a command in backticks, `exit 0`, or one of the output paths |
| Out of scope | `--out-of-scope` | what the receiver must not do |
| Hand result to | `--hand-to` | one agent or `user` |
| Escalate to | `--escalate-to` | one agent or `user`; default: Supervisor |
| Attempt budget | `--budget` | `1` or `2` (`tools/step.py` stops after 2 failed attempts) |

`python tools/step.py begin <id> --agent <Who> --step "..." --card <HO-id>` applies the card's Attempt budget to the checkpoint (1 = STOP after the first failed attempt).

Optional sections written by `team.py`: Context, Locks held, Open questions
(required with a reason when the receiver rejects the card).

Example:

```
python tools/team.py handoff new --from lead-programmer --to gameplay-programmer --task T-12 --slug jump \
  --goal "Hero jump matches the GDD values." --inputs design/gdd/hero.md --outputs Source/Game/Hero.cpp \
  --done-when "`python tools/step.py verify T-12` exits 0" --out-of-scope "no new mechanics; only design/gdd/hero.md" \
  --hand-to qa-lead --budget 2
```

## Questions
An unclear card is not guessed at: check `python tools/ask.py find "<words>"`, otherwise `python tools/ask.py ask` the producer
(register `production/questions/<section>.md`) and note the Q-ID in Open questions.

## No invention

Create only what the task card and the project's existing design documents or assets define. Do not invent
roles, mechanics, content, data or assets, and do not bring in material from outside the project. If something is
missing, log a gap (`python tools/team.py gap add ...` or `/gap-fill`) and escalate to the card's "Escalate to";
never make it up. Refuse a task card whose output is outside the project's scope
(`python tools/team.py handoff set <id> rejected --by <you>` with the reason in Open questions).

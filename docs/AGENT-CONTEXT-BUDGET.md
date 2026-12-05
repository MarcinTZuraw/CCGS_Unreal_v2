# Agent context budget — CCGS alignment

Refines five token-and-throughput ideas so they sit on this kit.
They are **not** implemented by this file. Do not rewrite 39 agent personalities.
Do not add a second studio product, a skill pack, or auto-translation.

Pins: Unreal Engine **5.7.4** and **5.8.4**. Owner conversation stays Polish.
Kit artefacts stay English. Game facts stay in `PROJECT_TRUTH.md`.

Owners: `producer` (spawn and cards), `technical-director` (policy),
`tools-programmer` (index / seat CLI), `qa-lead` (tests).

## Already in the kit (do not rebuild)

| Need | Existing surface |
| --- | --- |
| Two skills per task | `python tools/skill_index.py "<task>"` default `--top 2 --allowlist` |
| Spawn cap | `team-*` and `design-review`: only `team.size: studio` may issue more than one `Agent` call per phase. `modes.rigor: minimal` resolves `team.size: individual` |
| Ownership source of truth | `SKILL.md` frontmatter `owners:`; `catalog.yaml` `owner` / `consumers`; `tools/test_skill_ownership.py` |
| File-backed resume | `production/session-state/active.md`, `/day-start`, `team.py briefing` |
| Leaf checklists (GUI) | `studio-gui/algorithms.js` — 12 seats, not a second roster |
| Whole-scenario gate | `gate.whole-scenario` in `scenario-pipeline.yaml`; `python tools/team.py scenario check` (SCN-01..12) |
| English kit language | `.claude/rules/polish.md` |

## Option 1 — Skill-routing block is an index, not a catalog dump

**Intent.** Keep routing. Stop pasting hundreds of skill names into every spawned agent.

**Binding.**

1. Each agent **keeps** `<!-- skill-routing:begin -->` … `end`. Tests already require the markers (`test_every_agent_has_a_routing_block`, `test_agents_route_through_the_index`).
2. Inside the block, keep only: Skill index first, Load rule, Preloaded (frontmatter `skills:`), `Skills loaded:`, `--canonical`, `--allowlist` / `--uproject`.
3. **Delete** the `**Owner of:**` and `**Also uses:**` lines from the agent files. Those names stay in `catalog.yaml` and `SKILL.md`.
4. On demand (not at spawn): `python tools/skill_index.py --owned-by <agent>` prints owner vs consumer names from the catalog. Do not open SKILL.md for that list.
5. Change `tools/test_skill_ownership.py` `test_owner_agent_routes_the_skill`: assert ownership from `SKILL.md` + catalog, **not** from agent prompt lists. Keep `test_catalog_mirrors_owners` and `test_every_skill_has_existing_owner_agents`.
6. `tests/lint/test_skill_index.py` still requires `tools/skill_index.py`, `Load rule`, `Skills loaded:` in the block. It must **not** require Owner/Also uses lines.

**Do not.** Generate a second ownership file. Preload extra skills in frontmatter to “make up” for the missing lists. Read the skills folder.

## Option 2 — One specialist per card; directors only on dispute

**Intent.** 39 roles are a map, not 39 parallel sessions.

**Binding.** This is already the spawn cap. Do **not** copy it into 39 agent bodies.

1. `team.size: individual` (this project's `modes.rigor: minimal`): one `Agent` call per phase. Index `--top 1` names the agent when a `team-*` skill picks who to spawn. Fallback: first core agent that skill lists for `individual`.
2. Directors (`creative-director`, `technical-director`, `producer`) spawn only when the **task card** names arbitration, or the specialist escalates a conflict (coordination-rules 3). A normal `/dev-story` card does not spawn a director.
3. `team.size: studio` keeps parallel specialists. That is an owner knob, not the default.
4. Add **one** sentence to `.claude/docs/coordination-rules.md` (Subagents): at individual/small, do not spawn a second agent to “be thorough”. Do not edit every `team-*` SKILL.md unless a file still contradicts the cap.

**Do not.** Collapse the roster. Route all work through one generalist. Skip `/peer-review` when the card requires it.

## Option 3 — Twelve leaf seats as algorithms, not LLM agents

**Intent.** Checklists that do not invent game content should not pay for a subagent.

**Seats (closed list, from `studio-gui/algorithms.js`):**
`qa-tester`, `accessibility-specialist`, `devops-engineer`, `performance-analyst`, `security-engineer`, `analytics-engineer`, `tools-programmer`, `ui-programmer`, `ue-blueprint-specialist`, `ue-gas-specialist`, `ue-replication-specialist`, `ue-umg-specialist`.

**Cannot replace (unchanged):** vision, gameplay implementation, balance, human playtest, original ideas, player feedback, director arbitration.

**Binding.**

1. One JSON list under the kit (e.g. `production/team/algorithm-seats.json`) becomes the source. GUI `algorithms.js` is generated from it or loads it; do not keep two handwritten step lists.
2. CLI: `python tools/algorithm_seat.py <agent>` prints the steps and the existing commands those steps already name (`step.py`, `gate_precheck`, `ask.py`, `ue_run.py`). Exit 0 = printed. Exit 2 = unknown id. Exit 3 = seat is not an algorithm.
3. At `team.size: individual` / `small`, an orchestrator **runs the CLI** for those twelve ids instead of `Agent`. The 39 agent files stay; they remain the definition of the role when `studio` spawns them or the owner names them.
4. Steps stay what the GUI already encodes. Do not invent new C++, Blueprints, mechanics, or KEEP assets.

**Do not.** Delete the twelve agents. Run algorithms for `gameplay-programmer` or `creative-director`. Mount this as FastAPI.

## Option 4 — Scenario check is a gate after `author.scenario`, not a kit freeze

**Intent.** Empty SCN-01..12 must not block `/start`, `/brainstorm`, `/setup-engine`, or a `project.stage: concept` brief. They **must** still block production stages that the pipeline stamps with `starts_only_after: gate.whole-scenario`.

**Binding.** `author-scenario.md` point 4 and `gate.whole-scenario` stay. The bug is the **startup hook** (“failed scenario check = stop”) on every task, including authoring the scenario and kit work.

1. Agents still **run** `python tools/team.py scenario check` (keep `tools/test_agent_startup.py` strings).
2. Fail (exit 1) + current work is a stage **after** `author.scenario` → STOP, same as today.
3. Fail + `project.stage` is `concept` (this template) **or** the step `--stage` is `author.scenario` **or** the task is kit/docs/tools with no game stage → print the incompleteness, treat as **NOT ASSESSED**, continue. Do not fill SCN sections.
4. `scenario approve --by` stays author-only. Do not weaken SCN-12.

**Do not.** Remove `scenario check` from the hook. Let specialists write `design/scenario/` when the check fails. Skip the gate for `pre-production` once the owner has left `concept`.

## Option 5 — Index query is English; owner talk stays Polish

**Intent.** Keyword ranking is English. Polish owner prompts are correct. Mixing them in the index query is the waste.

**Binding.**

1. `.claude/rules/polish.md` unchanged: conversation Polish, artefacts English.
2. Every `skill_index.py` **task argument** is English, 5–12 words, nouns the catalog already uses (`Interchange`, `GAS`, `CommonUI`, `package`, `Niagara`). The agent (or orchestrator) translates the owner’s Polish request into that query. It does not write the Polish sentence into `PROJECT_TRUTH.md`.
3. If the task string contains Polish letters (`ąćęłńóśźż` and uppercase), `skill_index.py` still ranks, prints a one-line stderr warning `INDEX_QUERY_NOT_ENGLISH`, and exits as today. No auto-translation table. No second Polish catalog.
4. `PROJECT_TRUTH.md` stays English. A Polish owner answer is summarised in English before truth approve (`--by user` remains user-only).

**Do not.** Ship a Polish copy of skills. Machine-translate catalog keywords. Reject Polish chat.

## Implementation order (when the owner says deploy)

1. Option 1 — tests first, then strip Owner/Also uses from 39 agents (generated block, one template).
2. Option 5 — stderr warning + one test; Load rule already says use the index.
3. Option 4 — `agent-startup.md` + hook wording + `test_agent_startup` expectation of the new stop rule.
4. Option 2 — one paragraph in `coordination-rules.md` only if a `team-*` file still contradicts the cap (audit; most already match).
5. Option 3 — JSON + `algorithm_seat.py` + GUI consume the same list; orchestrator note in `team-*` spawn cap: “if id is an algorithm seat, run the CLI”.

## Out of scope

Rewriting collaboration protocol, asking before Write, local-only Git, plugin allowlist, script SHA-256 pins, MCP fail-closed, KEEP / PROTEUSZ, Godot/Unity agents.

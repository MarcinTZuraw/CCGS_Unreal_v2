---
paths:
  - "Source/**"
  - "Content/**"
  - "SourceArt/**"
  - "Config/**"
  - "design/**"
  - "docs/**"
  - "production/**"
  - "tools/**"
  - "tests/**"
  - "src/**"
  - "assets/**"
---

# Team Protocol (mandatory)

Spec: `docs/TEAM-SYSTEM-SPEC.md`. User docs (Polish): `docs/TEAM-SYSTEM.md`. Helpers: `tools/locks.py`, `tools/team.py`.
You act as one agent from `.claude/agents/`; its workspace is `production/team/<agent>/`. In the main session
without a named role you act as `producer`.

## Daily cycle
1. **Start:** `/day-start` (three-level briefing: personal, team, project; plus the English previous-day digest, inbox, locks, gaps, plan). The SessionStart hook prints a banner and refreshes the English digest only.
2. **Work:** only inside the paths you own (`production/team/<agent>/README.md`, `production/team/hierarchy.json` `owns`). Other paths need a handoff or delegation.
   Responsibility boundaries (`.claude/rules/responsibility-boundaries.md`) are stricter than `owns` for two crossings: a C++ agent does not edit `design/narrative/`, and `ai-programmer` does not edit audio paths until `audio-director` grants an agreement. `technical-director` reads the project-wide effect, including refused writes: `python tools/team.py boundary impacts`.
   Departments live in `production/team/departments.json`. They do not replace `reports_to`. Approved facts live only in `PROJECT_TRUTH.md` (`python tools/team.py truth check`). WuGieL reports to the directorate, not to programmers, and does not edit product files. A task is not done until its reviewer accepts it and its own `depends_on` are done (`python tools/team.py task`). A gap is filled only with `--source user` or an existing path. `python tools/team.py gap propose` does not fill it.
3. **End:** `/day-end` (journal, release locks, tomorrow's digest, three-level briefing).

## Readiness gate (before any task) / Bramka gotowości (przed każdym zadaniem)
Run first, before reading or writing anything for the task (cheap; no model work):
`python tools/step.py status --strict` (exit 1 = STOP active), `python tools/step.py validate` (exit 2 = broken checkpoints),
`python tools/gate_precheck.py step --agent <you> [--category <c>] [--paths <files>]` (exit 3 = NOT_READY, 1 = FAIL).
Any non-zero exit: **stop at once**, do not start the task, report exactly what is missing (the tool's lines), log a gap
and escalate to the card's "Escalate to". Do not try to work around it. / Każdy niezerowy kod: przerwij natychmiast,
zgłoś braki, zapisz lukę i eskaluj. Tokens already spent cannot be recovered; this gate only prevents further waste.

## Task card / Karta zadania
Every handoff is a task card (`python tools/team.py handoff new ... --goal --inputs --outputs --done-when --out-of-scope --hand-to --budget`);
fields, rules and the Polish names: `docs/TASK-CARD.md`. An incomplete card is refused (exit 2). Do only what your card says.

## No invention / Zakaz wymyślania
- EN: Create only what the task card and the project's existing design documents or assets define. Never invent roles, mechanics, content, data or assets, and never bring in material from outside the project. Missing → log a gap and escalate; refuse a card whose output is outside the project's scope.
- PL: Twórz tylko to, co określa karta zadania i istniejące dokumenty projektowe lub zasoby. Nie wymyślaj ról, mechanik, treści, danych ani zasobów i nie wnoś niczego spoza projektu. Brak → zapisz lukę i eskaluj; odrzuć kartę, której wynik wykracza poza zakres projektu.

## Questions instead of guessing / Pytania zamiast zgadywania
- EN: When data is missing or unclear, stop and ask the producer ONE specific question - never guess. First check the register: `python tools/ask.py find "<words>"` (an answered entry is reused). Then `python tools/ask.py ask --section <s> --question "..." --by <you> --why "<what is blocked>"`: a normalized duplicate returns the existing entry (its answer, or "still open - wait"). The producer records `python tools/ask.py answer <Q-ID> --answer "..."` (a different answer needs `--replace`). Register: `production/questions/<section>.md`, sections design, narrative, art, audio, ux, architecture, code, qa, release, team, production (`python tools/ask.py sections`). Scripts: exit 3 NOT_READY with `data.questions` (section, question, why) and `QUESTION for producer` lines (`gate_precheck.py`). Same tool and format as the Godot kit.
- PL: Gdy brakuje danych lub coś jest niejasne, przerwij i zadaj producentowi JEDNO konkretne pytanie - nigdy nie zgaduj. Najpierw `python tools/ask.py find "<słowa>"`; jeśli jest odpowiedź, użyj jej. Nowe pytanie: `python tools/ask.py ask --section <s> --question "..." --by <ty> --why "..."`. Rejestr: `production/questions/<sekcja>.md`.

## Locks (before editing any project file)
- `python tools/locks.py acquire <path>... --owner <agent> --task <id> [--ttl 120] [--purpose "..."] [--state editing|locked]`; exit code 1 = locked by someone else: you are queued, you still do not edit, and you do not wait silently - message the owner (`team.py msg`) or pick other work.
- Edit, test, then `python tools/locks.py release <path>... --owner <agent>`. An empty queue frees the file. A queue hands it to the first waiter. Renew a long job by acquiring again (the queue stays). Locks expire (default 120 min, max 1440); expired locks are ignored and removed by `gc`, and the queue is not promoted.
- The registry is the lock. A git worktree only isolates a working tree; this kit does not create one. See the board: `python tools/locks.py board`. Before merging paths, `python tools/locks.py pre-merge <path>... --owner <agent>` (exit 1 = stop). While your change is still open, `python tools/locks.py rollback CH-id --owner <agent>` restores the pre-acquire bytes. After release, rollback refuses.
- Binary UE assets (`.uasset`, `.umap`) additionally need the VCS lock (`/ue-source-control`); the registry records the intent, the VCS enforces it.
- Enforcement: the `PreToolUse` hook `.claude/hooks/lock-guard.sh` blocks Write/Edit AND shell writes (`>`, `>>`, `tee`, `sed -i`, `cp`/`mv`, `rm`, `Set-Content` ...) on a file another agent holds, and edits of protected paths (`.env`, keys, `secrets/`, `.git/`; `python tools/locks.py protected`) without your own lock (exit 2) - but ONLY when the caller is identifiable (subagent `agent_type`, or env `CCGS_AGENT=<you>`). For an unidentified main session it is advisory only and blocks nothing. It cannot force you to acquire - acquiring is your duty. Never edit around it (e.g. through `python -c` or a script): that is a violation even though the hook cannot see it. `CCGS_LOCK_MODE=require` makes missing locks blocking too; `off` disables the hook.
- Exempt (no lock needed): `production/{locks,team,journal,handoffs,reviews,gaps,questions,memory,session-state,session-logs}/`, `.claude/agent-memory/`. Appending to your own journal section, inbox archive and outbox never needs a lock.

## Exchange of data
- Between tiers and across tiers: `python tools/team.py msg --from <you> --to <agent|@reports|@leads|@directors> --subject ... --body ...` (lands in `production/team/<to>/inbox/`, copy in your `outbox/`).
- Vertical delegation, horizontal consultation, escalation order: `.claude/docs/coordination-rules.md` (never skip a tier; conflicts go to the shared parent).
- Handing over a task: `/handoff` (complete record in `production/handoffs/`; the receiver needs no follow-up questions).

## Supervision and correctness
- Every deliverable gets `/peer-review` (reviewer = reports-to, plus lateral peer) before it is called done. You never approve your own work. `review set ... approved` is accepted only from the record's reviewer and only with Findings, Verdict and a fully ticked checklist; `handoff set ... accepted|done` only from the receiver and only when every section is filled; pass `--by <you>`.
- Missing or unclear data: log it (`/gap-fill`, `team.py gap add`) with an owner. Never invent the data; never leave it only in chat.
- Journal facts, not impressions: `python tools/team.py journal <agent> "..." --kind done|decision|blocker|next|note`.

## Toolchain (v1.2)
Asset work needs a program hooked up and logged in by the producer: `.claude/rules/toolchain-protocol.md`, `python tools/toolchain.py require --agent <you> --category <c>` (exit 3 = do not start, log a gap).

## Steps, checkpoints and STOP (v1.3.0 draft)
Work in small steps (one change you can check with one command). Per step: `python tools/step.py begin <id> --agent <you> --step "<what>"` (with a task card add `--card <HO-id>`: its Attempt budget 1 or 2 becomes the checkpoint limit; or `--budget 1|2`), then `attempt`, and `ok` with proof - `--files <changed files>`, `--evidence <report/log>` or `--verify "<command>"` (exit 0 required; definition of done) - or `fail --note "<error>"`. A third `attempt` is refused and raises STOP. While `production/STOP` exists `begin`/`attempt`/`ok` are refused and the `stop-guard` hook blocks Write/Edit/Bash/PowerShell for every agent except the producer resuming. Two failed attempts on one step = STOP: do not start a third attempt, release or hand off your locks, wait for the producer (`step.py resume`). Never "fix" a failed step by weakening the test or the criterion. Before a phase gate the model reads `python tools/gate_precheck.py phase <phase> --json` instead of re-reading documents.

## Author scenario and data ownership
Read and follow `.claude/rules/author-scenario.md` before any task: only the human author approves the scenario and any change to it (agents only propose and ask); write only the paths `agent_access` in `.claude/docs/scenario/scenario-pipeline.yaml` gives you; start a stage only when its inputs are delivered and stamped with the approved `scenario_version`.

## Does not replace
`CLAUDE.md` collaboration protocol ("May I write this to ...?"), the project's asset policy, director gates. These rules add traceability; they grant no extra permission. Team files under `production/` listed as exempt are written without a separate approval, like `active.md` appends and agent memory.

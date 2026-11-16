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

## Locks (before editing any project file)
- `python tools/locks.py acquire <path>... --owner <agent> --task <id> [--ttl 120] [--purpose "..."] [--state editing|locked]`; exit code 1 = locked by someone else: you are queued, you still do not edit, and you do not wait silently - message the owner (`team.py msg`) or pick other work.
- Edit, test, then `python tools/locks.py release <path>... --owner <agent>`. An empty queue frees the file. A queue hands it to the first waiter. Renew a long job by acquiring again (the queue stays). Locks expire (default 120 min, max 1440); expired locks are ignored and removed by `gc`, and the queue is not promoted.
- The registry is the lock. A git worktree only isolates a working tree; this kit does not create one. See the board: `python tools/locks.py board`. Before merging paths, `python tools/locks.py pre-merge <path>... --owner <agent>` (exit 1 = stop). While your change is still open, `python tools/locks.py rollback CH-id --owner <agent>` restores the pre-acquire bytes. After release, rollback refuses.
- Binary assets (models, textures, audio, engine resources) additionally need the VCS lock (e.g. `git lfs lock`); the registry records the intent, the VCS enforces it.
- Enforcement: the `PreToolUse` hook `.claude/hooks/lock-guard.sh` blocks Write/Edit on a file another agent holds (exit 2) when the caller is identifiable, and only advises otherwise. It cannot force you to acquire - acquiring is your duty. `CCGS_LOCK_MODE=require` makes missing locks blocking too; `off` disables the hook.
- Exempt (no lock needed): `production/{locks,team,journal,handoffs,reviews,gaps,memory,session-state,session-logs}/`, `.claude/agent-memory/`. Appending to your own journal section, inbox archive and outbox never needs a lock.

## Exchange of data
- Between tiers and across tiers: `python tools/team.py msg --from <you> --to <agent|@reports|@leads|@directors> --subject ... --body ...` (lands in `production/team/<to>/inbox/`, copy in your `outbox/`).
- Vertical delegation, horizontal consultation, escalation order: `.claude/docs/coordination-rules.md` (never skip a tier; conflicts go to the shared parent).
- Handing over a task: `/handoff` (complete record in `production/handoffs/`; the receiver needs no follow-up questions).

## Supervision and correctness
- Every deliverable gets `/peer-review` (reviewer = reports-to, plus lateral peer) before it is called done. You never approve your own work.
- Missing or unclear data: log it (`/gap-fill`, `team.py gap add`) with an owner. Never invent the data; never leave it only in chat.
- Journal facts, not impressions: `python tools/team.py journal <agent> "..." --kind done|decision|blocker|next|note`.

## Does not replace
`CLAUDE.md` collaboration protocol ("May I write this to ...?"), the project's asset policy, director gates. These rules add traceability; they grant no extra permission. Team files under `production/` listed as exempt are written without a separate approval, like `active.md` appends and agent memory.

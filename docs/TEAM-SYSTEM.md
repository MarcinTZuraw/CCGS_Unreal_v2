# Agent team management system (work journal, file locks, hierarchy)

> **Owner decision (2026-12-05):** the kit may be published to GitHub. Agents still must not `git remote add`, `git push`, or `gh` unless the owner asks in that session. Tests stay local: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

Document for the product owner. Full technical specification: `docs/TEAM-SYSTEM-SPEC.md`. Rules for agents: `.claude/rules/team-protocol.md`.
The same system (identical paths and formats) is in the Godot variant and in the Unreal variant (`CCGS_Unreal_v2`).

## Quick start
1. Open Claude Code in the project folder. The startup hook prints a short banner and refreshes the previous day's memory.
2. Type `/day-start` — the agent reads yesterday's memory, the inbox, locks, and gaps, and writes the day's plan in the journal.
3. Work. Before editing a file: `python tools/locks.py acquire <file> --owner <agent> --task <id>`; after the edit, `release`.
4. At the end, `/day-end` — journal, release locks, new "previous day" memory.
5. You add the whole system to a new project with one command: `python tools/team-init.py --target <folder> --patch-agents`.

## Map: your 7 requirements -> mechanism

| # | Requirement | What implements it (files / skills) |
|---|-----------|----------------------------------|
| 1 | An agent has its own workplace matching the hierarchy | `production/team/<agent>/` (README: role, authority, who they report to, escalation; `inbox/`, `outbox/`, `notes.md`) for **every** file in `.claude/agents/`. Hierarchy in `production/team/hierarchy.json` (directors -> leads -> specialists) and the view `production/team/_HIERARCHY.md`. The `owns` field = paths the agent may edit without a handoff. |
| 2 | Previous day's memory | Journal `production/journal/YYYY-MM-DD.md` (section `## <agent>`, entries `done/decision/blocker/next`) -> `tools/team.py memory` generates an English summary `production/memory/previous-day.md`. The report for the next day has three levels: `python tools/team.py briefing <agent>` writes `production/memory/briefing/<agent>.md`. `/day-start` and `/day-end` run it. The startup hook refreshes only the English summary, because it does not know the session's agent. |
| 3 | Teamwork and detailed data exchange at every tier and between tiers | Messages `team.py msg --from A --to B` (addressees: a name, `@reports`, `@leads`, `@directors`, `@all`) to `inbox/` + a copy in `outbox/`; a shared journal with a section for each agent; a visible lock register; rules for vertical delegation and horizontal consultation (`.claude/docs/coordination-rules.md`). |
| 4 | Handing each other complete tasks | `/handoff` -> `production/handoffs/HO-*.md` with required sections: goal, context, files, locks held, acceptance criteria, open questions, next owner. The receiver gets a message and accepts (`accepted/done/rejected`); locks move through `release` + `acquire`. |
| 5 | Mutual supervision of the work | `/peer-review` -> `production/reviews/RV-*.md`: a reviewer from the hierarchy (who the agent reports to) **plus** a side reviewer (`peer_reviewer`) with an evidence checklist; no self-acceptance. `/team-status` shows overdue reviews, quiet agents, and old handoffs. |
| 6 | Shared care for project correctness | Locks protect against overwrites; reviews + a checklist (criteria, authority, locks, engine conventions, test evidence, the project's asset policy); `/gap-fill` + `/ue-automation-tests`; verdict `NOT ASSESSED` instead of a quiet "OK"; the rule `team-protocol.md` applies to everyone. |
| 7 | Filling missing data at every level | `/gap-fill` scans levels (directors: concept/ADR/engine version; leads: their `owns` directories; specialists: empty workspaces; system: agents without a workspace, an "inferred" hierarchy) and writes gaps to `production/gaps/GAP-*.md` with an owner and a status (`open/assigned/filled/wontfill`). Rule: gaps are filled from sources, never by invention. |

## Folder structure
```
production/team/<agent>/{README.md,notes.md,inbox/,outbox/}    hierarchy.json  _HIERARCHY.md
production/journal/YYYY-MM-DD.md   _INDEX.md   _TEMPLATE.md
production/locks/<path>~<hash>.lock          (JSON: owner, task, purpose, started, expires, state, queue, change_id)
production/locks/changes/CH-NNNN.json          (change register, gitignore)
production/handoffs/   production/reviews/   production/gaps/
production/memory/previous-day.md   production/memory/briefing/<agent>.md   production/memory/notes/
tools/locks.py  tools/boundaries.py  tools/memory_levels.py  tools/governance.py  tools/team.py  tools/team-init.py
tools/test_locks.py  tools/test_boundaries.py  tools/test_memory_levels.py  tools/test_governance.py  tools/test_team.py
```

## Responsibility boundaries

`owns` says what the agent leads. It does not stop a C++ agent from fixing narrative "while passing" or an NPC AI agent from touching audio. `production/team/boundaries.json` does that.

| Who | What they do not touch alone | What instead |
|---|---|---|
| A C++ agent (discipline `cpp`: `unreal-specialist`, `lead-programmer`, `gameplay-programmer`, `engine-programmer`, `network-programmer`, `tools-programmer`, `ui-programmer`, `ue-gas-specialist`, `ue-replication-specialist`) | `design/narrative/` | A gap for `narrative-director`. The narrative document stays with narrative. |
| The NPC AI agent (`ai-programmer`) | `design/audio/`, `assets/audio/`, `Content/Audio/`, `Source/Audio/`, `src/audio/` | Agreement with `audio-director` (valid 72 h, only for the named path). |

`ue-blueprint-specialist` is not in the `cpp` discipline. Narrative documentation is outside their `owns` anyway.

The technical director (`technical-director`) does not rewrite those files for others. They see the effect on the whole project — including attempts that did not pass — in `production/impacts/_BOARD.md` and through `python tools/team.py boundary impacts`. A row on the board is not consent to write again.

```bash
python tools/team.py boundary check gameplay-programmer design/narrative/akt.md
python tools/team.py boundary request --from ai-programmer --with audio-director --path design/audio/sfx/bark.md --task STORY-4 --summary "NPC needs a cue"
python tools/team.py boundary grant AG-0001 --by audio-director
python tools/locks.py acquire design/audio/sfx/bark.md --owner ai-programmer --task STORY-4
```

`locks.py acquire` on a forbidden path ends with code 1 and does not create a lock. The edit hook blocks a known caller (also when `CCGS_LOCK_MODE=off`). An unknown caller is not stopped by this brake — the same as with file locks. Turning off this brake alone: `CCGS_BOUNDARY_MODE=off`.

## Departments and five systems

`reports_to` stays one. A department is a second map: who is responsible for what. File: `production/team/departments.json`.

| Department | Scope |
|---|---|
| Project direction | Supervision, priorities, decisions, alignment with the vision. `creative-director`, `technical-director`, `producer`. |
| Technical | C++, architecture, performance. The engine pin comes from `PROJECT_TRUTH.md`. |
| World | Blender, map, locations. The location list is a scope, not an approved list. |
| Gameplay | Crafting, NPC, AI, economy. The gameplay programmer stays in this department, and still reports to `lead-programmer`. |
| Narrative | Story, dialogue, lore (canon `design/narrative/canon.md`). `world-builder` stays here. |
| Audio | Sound and music. It stays from the previous hierarchy, beside departments the split did not name. |
| Production | Tasks, schedule, operational documentation. |
| Quality | Tests, bugs, regression, stability. |

The five systems are a check in `tools/governance.py`, not only a sentence in the instructions.

1. **Knowledge register.** The only approved version is `PROJECT_TRUTH.md`. The digest is in `production/truth/approval.json`. `python tools/team.py truth check` ends with code 1 when the file and the digest diverge. A member of direction or `user` approves.
2. **Dependencies.** `python tools/team.py task finish` refuses when its own `depends_on` are not `done`. Closing unlocks tasks that were waiting on exactly this. There is no need to wait until those finish too.
3. **Responsibility.** `task new` requires an owner, a reviewer other than the owner, and at least one acceptance criterion. Closing requires a prior `task accept` by the reviewer.
4. **Missing information.** `python tools/team.py gap propose` appends a proposal and does not change the status. `gap set filled` requires `--source user` or an existing path. A sentence with no source does not close a gap.
5. **Compliance.** `locks.py acquire` and the edit hook refuse a write of `PROJECT_TRUTH.md` and `production/truth/` to anyone outside direction. A missing `departments.json` means consent, the same as a missing boundaries file. This brake alone is turned off by `CCGS_TRUTH_MODE=off`.

UE 5.7.4 is not a fact. The approved pin is Unreal Engine 5.8. The difference is the open gap `production/gaps/GAP-001-pin-silnika.md`.

## Catalogs checked for the 5.8 line

Records from the later documents sit in one place: [KATALOGI.md](KATALOGI.md). Each row says what stays, what is left out, and who the owner is. The sentence that follows from this is in `PROJECT_TRUTH.md`. The way of writing a prompt is in [PROMPTY.md](PROMPTY.md). The kit is neutral: the content of a specific game (story, canon, locations, assets) lives in that game's project, not in the kit.

## Three memory levels

An agent who sits down to work the next day does not reconstruct the chat. They get one report: their own, the team's, and the project's.

| Level | What it carries | Where from |
|---|---|---|
| 1. Personal | Competencies, tasks, decisions, mistakes, experience | Role and skills from the hierarchy, that agent's journal (last 7 days), `note personal` notes |
| 2. Team | Department knowledge, agreements, dependencies, handed-off tasks | Department: a specialist shares the supervisor's id (`reports_to`); a lead and a director use their own id. `note team` notes are visible to colleagues in that department |
| 3. Central | Project state, architecture, documentation, decisions, problems | `project.yaml` (engine, if present), the `docs/architecture` directory (file names only, if the directory exists), gaps, directors' decisions, `note project` notes |

An empty level stays empty. The report does not add architecture, files, or decisions that are not on disk. Every name has to be checked before an agent relies on it.

```bash
python tools/team.py note personal --agent ai-programmer --kind mistake --text "Bad hearing threshold on the NPC bark."
python tools/team.py note team --agent ai-programmer --kind agreement --text "NPC audio only after a grant from audio-director."
python tools/team.py note project --agent technical-director --kind problem --text "No sector-state entry in the journal."
python tools/team.py briefing ai-programmer
```

Report file: `production/memory/briefing/ai-programmer.md` (regenerated, not committed). Durable notes: `production/memory/notes/`. The English summary `production/memory/previous-day.md` stays separate.

## File locks

A git worktree isolates the working tree. That is not a file lock, and this kit does not create one. A lock is a record in `production/locks`, checked by `acquire` and the edit hook.

- A lock file is JSON: `path`, `owner` (agent id), `task`, `purpose`, `started`, `expires` (UTC), `state` (`editing` or `locked`), `queue` (who is waiting), `change_id`. Default TTL 120 min (max 1440). Expired locks are ignored and cleaned up by `gc`. `gc` does not pass the queue on — waiters take the file again through `acquire`.
- A conflict still prints `LOCKED` and ends with code 1. It also appends the agent to the queue (`QUEUED`). The same agent does not enter the queue a second time.
- `release` with an empty queue deletes the lock. With a non-empty queue it hands the lock to the first waiter (`PASSED`) and leaves the rest of the queue. `--force` by someone other than the owner drops the lock together with the queue.
- Commands: `acquire`, `release`, `status`, `list`, `board`, `pre-merge`, `changes`, `rollback`, `gc`, `protected` (plus `guard` and `guard-bash` for hooks). A directory lock: a path ending in `/`.
- **Board** (`python tools/locks.py board [paths]`): columns file, owner, state, queue. State: `Edycja` (someone is working, nobody is waiting), `Zablokowany` (`--state locked` or someone is waiting), `Wolny` (the given path has no live lock; the owner comes from the longest `owns` prefix). An example the tool does not create as game files:

  | File | Owner | State |
  |---|---|---|
  | NPC_Controller.cpp | AI Programmer | Edycja |
  | WorldManager.cpp | Lead Programmer | Zablokowany |
  | Sector_01.json | Level Designer | Edycja |
  | design/narrative/Proteus_Lore.md | Narrative Director | Wolny |

  The lore path sits under `design/narrative/`, because that is what `narrative-director` `owns`. `Proteus_Lore.md` alone at the root has no owner in the hierarchy.
- **Before a merge:** `python tools/locks.py pre-merge <paths> --owner <agent>`. Code 1 when a path overlaps a live lock or an open change record owned by someone else. One's own lock does not block.
- **Change register and rollback:** creating a lock writes `production/locks/changes/CH-NNNN.json` (gitignore). A text file up to 1 MiB gets a copy `CH-NNNN.before`. A missing file, a directory, a binary file, and a file larger than 1 MiB get no copy — rollback then refuses and touches nothing. `python tools/locks.py rollback CH-NNNN --owner <agent>` restores the copy while the record is `open`. If the file did not exist at `acquire`, rollback removes only that file. After `release` the record is closed and rollback refuses, so the next owner is not overwritten. This is a working-tree undo for the duration of the lock. Commit history stays in git.
- Lock creation is atomic (`O_EXCL`); taking over an expired lock is too. Tested with a parallel race of 12 processes — exactly one wins.
- **PreToolUse hook (`.claude/hooks/lock-guard.sh`)**: the existing hook framework in this repo already handles PreToolUse (Bash) and PostToolUse (Write|Edit), and the hook documentation describes exit 2 as a block — so a safe hook was added for `Write|Edit|MultiEdit`.
  From v1.3.0 (draft) it is *fail-closed*: no Python, no `tools/locks.py`, unreadable input, or an internal error = a block (exit 2), and in `settings.json` the hooks have `"onFailure": "block"`; a deliberate off switch: `CCGS_LOCK_MODE=off`. On Windows without Git Bash the hooks will not start and then they block everything — install Git for Windows. It blocks when the file has a **live** lock of another agent and the caller is recognized (`agent_type`/`CCGS_AGENT`); in the other cases it only reminds. It does not enforce `acquire` itself (the hook does not know which agent the session represents) — the `acquire` duty is recorded as a mandatory rule + skills. Modes: `CCGS_LOCK_MODE=block|warn|require|off`.
- UE binary files (`.uasset`, `.umap`) cannot be merged: besides the register, a VCS lock is needed (`git lfs lock` / Perforce `+l`); see `/ue-source-control`.

## Hooks: what was confirmed and what was not (sources: Claude Code documentation)
- `agent_type` is in the hook input **only** in subagents and when the session was started with `--agent <name>` (hooks docs, "Common input fields"). In an ordinary main session it is **absent** — then set `CCGS_AGENT=<agent>` or pass `--owner` to `locks.py acquire`. A guard with no recognized caller only warns (it does not block).
- By default the guard is **quiet** when the file has no lock (a message on every edit would flood the context). Turn reminders on: `CCGS_LOCK_MODE=warn`; enforcement: `require`.
- `guard-bash` (matcher `Bash|PowerShell`) blocks: (1) mass deletion (`find ... -delete`, `find ... -exec rm`, `xargs rm`) and (from v1.2.1) (2) **shell writes** to a file locked by another agent or protected: redirections `>` `>>`, `tee`, `sed -i`/`perl -i`, `cp`/`mv`/`install` onto that file, `rm`, `dd of=`, `truncate`, PowerShell `Set-Content`/`Add-Content`/`Out-File`/`Copy-Item`/`Move-Item`/`Remove-Item`, `git mv|rm|restore`, `git checkout --`, also inside `bash -c "..."`. A command that only *mentions* such a path (`cat`, `grep`, `git add`, commit content, quoted text, a comment) passes. It does not block `git branch -d` or `except ... as e:`.
  **What it does not see (known gaps):** `$(...)` substitutions, variables and aliases, scripts/interpreters that write files (`python -c`, `node`, build tools, editors), `xargs`/`find -exec` other than `rm`, archive extraction, `git apply`/`merge`/`stash pop`. This is a safety net against an accidental overwrite, not a sandbox.
- **Honest limit: the guard blocks only a recognized agent.** When the caller cannot be identified (an ordinary main session without `CCGS_AGENT`, no `agent_type`), the guard is **advisory only** — it blocks nothing, and the message and the startup banner say so. Identification is declarative (an agent can give someone else's name), so this is cooperative supervision, not a security control. For the guard to enforce the rules: start the session with `CCGS_AGENT=<agent>` or `claude --agent <agent>`; subagents are recognized automatically.
- **Protected paths (v1.2.1)** — the default, neutral list in `tools/locks.py` (`python tools/locks.py protected`): `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa*`/`id_ed25519*`, `credentials.json`, `secrets/`, `.git/`, `.ssh/`, and lock records (`production/locks/*.lock`) of other agents. Exceptions: `.env.example|sample|template`, `*.pub`. Editing such a path is blocked (for a recognized agent) unless the agent deliberately took a lock on it: `python tools/locks.py acquire .env --owner <agent> --task <id>`. Own additions and exceptions: the file `production/team/protected-paths.txt` (one rule per line; `!rule` removes a default or adds an exception). Mode: `CCGS_PROTECTED_MODE=block|warn|off`. This is not a secret scanner: it does not read contents and it does not block `git add`.
- Hooks have heartbeats: `team.py status` shows "Lock-guard hook last ran" (file `production/locks/.guard-heartbeat`). "never" = the hook is not hooked up or Claude Code does not run it — then locks work only cooperatively (known bug: anthropics/claude-code#88896 — PreToolUse does not fire on some Windows versions).
- Windows: hooks are bash scripts, so Git for Windows (Git Bash) or the variable `CLAUDE_CODE_GIT_BASH_PATH` is required; without Git Bash a failed shell hook can block the tool call. `python3` in Git Bash is sometimes a Store stub (exit 49, the hook skipped quietly; anthropics/claude-code#57946) — hook scripts try `python`, `py`, then `python3`. The variable `$CLAUDE_PROJECT_DIR` is sometimes empty (#33815), so hook commands use `"${CLAUDE_PROJECT_DIR:-.}"`. Paths in hook commands: slashes, not backslashes (#54640).
- `"onFailure": "block"` (Claude Code >= 2.1.295) exists in the documentation, but it is **not enabled** for lock-guard: a hook error would block every edit. Enable it only deliberately.

## Skill-list limits and permission rules
- The skill-description list has a budget (default 1% of the context window, `skillListingBudgetFraction`; each skill description max 1536 characters, `skillListingMaxDescChars`). We have 98 skills, descriptions together about 13,200 characters (average 134, max 198) — at the default 1% some descriptions would be cut, so `.claude/settings.json` sets `skillListingBudgetFraction: 0.03`. Check through `/doctor`.
- Permission-rule syntax on Windows: paths are normalized to POSIX form, so drive C: is `//c/**` (not `C:/**`); `permissions.blockReadsOutsideWorkingDirectories: true` blocks reads outside the project directory (optional). This project contains no rules and no paths to specific drives.

## Supervision pairs (hierarchy.json, checked by `python tools/team.py validate`)
Every agent: exactly one `reports_to`, `reviewer` ≠ themselves, `peer_reviewer` ≠ themselves, ≠ `reviewer`, ≠ a direct subordinate of the author. `consults` = extra horizontal consultations (not reporting).

| Agent | Tier | Reports to | Reviewer (hierarchy) | Side reviewer | Consults |
|---|---|---|---|---|---|
| creative-director | 1 | user | user | technical-director | - |
| producer | 1 | user | user | technical-director | - |
| technical-director | 1 | user | user | creative-director | - |
| art-director | 2 | creative-director | creative-director | lead-programmer | - |
| audio-director | 2 | creative-director | creative-director | art-director | - |
| game-designer | 2 | creative-director | creative-director | lead-programmer | - |
| lead-programmer | 2 | technical-director | technical-director | qa-lead | - |
| localization-lead | 2 | producer | producer | narrative-director | - |
| narrative-director | 2 | creative-director | creative-director | game-designer | - |
| qa-lead | 2 | producer | producer | lead-programmer | technical-director |
| release-manager | 2 | producer | producer | qa-lead | - |
| accessibility-specialist | 3 | ux-designer | ux-designer | ui-programmer | - |
| ai-programmer | 3 | lead-programmer | lead-programmer | gameplay-programmer | - |
| analytics-engineer | 3 | technical-director | technical-director | live-ops-designer | producer |
| community-manager | 3 | producer | producer | live-ops-designer | - |
| devops-engineer | 3 | technical-director | technical-director | release-manager | - |
| economy-designer | 3 | game-designer | game-designer | systems-designer | - |
| engine-programmer | 3 | lead-programmer | lead-programmer | performance-analyst | technical-director |
| gameplay-programmer | 3 | lead-programmer | lead-programmer | ai-programmer | - |
| level-designer | 3 | game-designer | game-designer | world-builder | - |
| live-ops-designer | 3 | game-designer | game-designer | economy-designer | - |
| network-programmer | 3 | lead-programmer | lead-programmer | security-engineer | - |
| performance-analyst | 3 | technical-director | technical-director | engine-programmer | - |
| prototyper | 3 | creative-director | creative-director | lead-programmer | technical-director, lead-programmer |
| qa-tester | 3 | qa-lead | qa-lead | gameplay-programmer | - |
| security-engineer | 3 | technical-director | technical-director | network-programmer | - |
| sound-designer | 3 | audio-director | audio-director | level-designer | - |
| systems-designer | 3 | game-designer | game-designer | economy-designer | - |
| technical-artist | 3 | art-director | art-director | engine-programmer | lead-programmer |
| tools-programmer | 3 | lead-programmer | lead-programmer | devops-engineer | - |
| ue-blueprint-specialist | 3 | unreal-specialist | unreal-specialist | technical-artist | - |
| ue-gas-specialist | 3 | unreal-specialist | unreal-specialist | gameplay-programmer | - |
| ue-replication-specialist | 3 | unreal-specialist | unreal-specialist | network-programmer | - |
| ue-umg-specialist | 3 | unreal-specialist | unreal-specialist | ui-programmer | - |
| ui-programmer | 3 | lead-programmer | lead-programmer | ux-designer | - |
| unreal-specialist | 3 | lead-programmer | lead-programmer | engine-programmer | technical-director |
| ux-designer | 3 | art-director | art-director | ui-programmer | game-designer |
| world-builder | 3 | narrative-director | narrative-director | writer | - |
| writer | 3 | narrative-director | narrative-director | world-builder | - |

## Tests
`python tools/test_locks.py` (locks, queue, rollback, board, guard, guard-bash, races), `python tools/test_boundaries.py` (narrative ban for C++, NPC audio only after agreement, impact board), `python tools/test_memory_levels.py` (three memory levels), `python tools/test_governance.py` (departments, tasks, gaps, PROJECT_TRUTH), `python tools/test_agent_skills.py` (procedure packages) `python tools/test_team.py` and `python tools/test_toolchain.py` (journal/GAP/handoff in parallel, name and date validation, team-init, hooks, hierarchy). All of them run in a temporary directory and delete it.

## System skills
`/day-start`, `/day-end`, `/handoff`, `/peer-review`, `/gap-fill`, `/lock-status`, `/team-status`, `/toolchain-setup`, `/toolchain-check`.
Unreal skills (17) and their owners: `docs/UNREAL-SKILLS.md`.

## Hooking programs up to assets
Agents create game assets (models, textures, animations, sound, music, VFX, UI art, concept art, video) only through a program that **you (the producer) hooked up and logged in to**. Registry: `production/toolchain.json`, tool: `python tools/toolchain.py`. The format is identical for Unreal and Godot.

**Product owner's order (recorded in the program):** "Godot is easier and simpler than UE, but both programs require the same standards. If data is missing, the program must direct the producer to carry out steps, for example in Blender or in other programs the producer did not settle at once (did not hook programs up for creating game elements). Each of the two programs must ask the producer to hook agents up to the right programs for creating game assets. Choosing a paid or a free program is not an obstacle or a limit for agents; an agent may at most remind about payments in that program. An agent requires a login in the right program in order to use it; otherwise the agent does not take up the work and does not complete the task."

### How it works
1. `python tools/toolchain.py init` creates a template (11 categories: `modeling`, `texturing`, `animation`, `audio`, `music`, `vfx`, `ui-art`, `concept-art`, `video`, `version-control`, `other`, all `unassigned`).
2. `/toolchain-setup` walks you through the categories: which program, paid or free, which agents use it, asks you to log in to the program, and only after your "I logged in" records `login-confirm`. When you do not know something, the skill gives the steps to carry out in Blender or another program.
3. Before a task that needs an asset, the agent runs `python tools/toolchain.py require --agent <agent> --category <category>`. Code **0** = ready. Code **3** = no hookup/login: the agent **does not take up the work**, logs a GAP, sends an entry to your inbox, and asks for a hookup. It does not generate a substitute and it does not bypass the block.
4. View: `/toolchain-check` or `python tools/toolchain.py report`; `/day-start` and `/team-status` show the gaps, and the startup hook prints one line (quiet when there are no gaps).

### Rules
- A **paid or free** program is not an obstacle — the agent may at most remind about the license/payment (for example Substance, Maya, FL Studio).
- **Passwords are never saved** (not in the registry, not in the chat). There is only the `login_confirmed` flag, set only by the producer with the `login-confirm` command. An expired login: `login-reset`.
- Only the producer runs `assign`, `login-confirm`, `login-reset`, `decline` (an agent gets code 2). A deliberate opt-out of a category: `decline` (agents stay blocked in that category).
- The `tools` field in `production/team/hierarchy.json` (optional) says which categories a given agent needs; `report` shows agents who cannot work.
- Exit codes: 0 ready, 1 `validate` errors, 2 usage/permission error, 3 not ready.

### Unreal variant note
UE is more demanding than Godot: usually Blender/Maya with FBX/glTF export, Substance for PBR materials, and Quixel/Fab (an Epic account) are needed — but **the standard is the same**. UE-specific hints are examples in `/toolchain-setup`, not part of the format. The format and the tool can be moved 1:1 to the Godot variant (spec: `docs/TEAM-SYSTEM-SPEC.md`, section 17).

### Tests
`python tools/test_toolchain.py` (require when unassigned/login-required/ready, parallel writes, validation, UTF-8, agent names, hook).

## Checkpoints, attempt limit, and STOP (v1.3.0, draft)
Two tools with the same interface in the Unreal and Godot variants (spec: `docs/TEAM-SYSTEM-SPEC.md`, section 21). They are **cooperative** (like locks): nothing forces an agent to call them, and a hook that checks this is only a proposal.
- `python tools/step.py begin <id> --agent <agent> --step "<step>" [--category <c>] [--paths a,b]` starts a small step (one change checkable by one command). It refuses when `production/STOP` exists, when the program category is not ready (code 3), or when the agent does not hold a lock on `--paths` (code 1).
- `attempt` / `fail --note "..."` / `ok --files a,b`: **2 attempts per step**. A second failure (or a request for a third attempt) = **STOP**: file `production/STOP`, one GAP for the producer, a `blocker` journal entry, and a message to the producer. The agent does not start a third attempt, releases or hands off the locks, and waits. Locks are not released automatically (`data.locks_held` lists them).
- `ok` records the SHA-256 of the step's files (checkpoint) and resets the counter for the next step; `verify <id>` shows whether the files changed. This variant has no git commits and no rollback.
- The producer unlocks: `python tools/step.py resume --id <id> --by producer` (STOP goes to `production/checkpoints/_stop-history/`, nothing is deleted; the step gets a new limit of 2 attempts; you close the GAP yourself: `team.py gap set <id> filled`).
- `python tools/gate_precheck.py phase <phase>` collects evidence for `/gate-check` without the model (files, GDD sections, ADRs, smoke/QA verdicts, STOP, the program registry); `step --agent <a> --category <c> --paths ...` checks before a step. Statuses: PASS, FAIL, NOT_READY, NOT_ASSESSED, INFO — what the script cannot decide is NOT_ASSESSED (never PASS), and the model assesses content and the level of rigor.
- Every command accepts `--json` (`{ok, code, message, data}`); exit codes: 0 ok, 1 refusal/limit/STOP/FAIL, 2 argument or data error, 3 not ready (program/login, or no way to assess).
- Tests: `python tools/test_step.py`, `python tools/test_gate_precheck.py`.

## Readiness gate, definition of done, task card (v1.3.0, draft)
- Before every task: `python tools/step.py status --strict`, `python tools/step.py validate`, `python tools/gate_precheck.py step --agent <you>`. A non-zero code = stop and report what is missing.
- `step.py ok` requires evidence: `--files`, `--evidence`, or `--verify "<command>"` (it must return 0).
- When `production/STOP` exists, the hook blocks agent work (except the producer) other than kit tools and team records.
- A handoff is a task card (`docs/TASK-CARD.md`). An incomplete card is rejected (exit 2).
- No invention: an agent creates only what the card and the project's existing documents or assets define; a gap = a logged gap + escalation.

## Question register (v1.3.0, draft; shared with the Godot kit)
Instead of guessing: `python tools/ask.py find "<words>"`, then `python tools/ask.py ask --section <s> --question "..." --by <you> --why "<what it blocks>"` (a duplicate returns the existing entry). Producer: `python tools/ask.py answer <Q-ID> --answer "..."` (to change an answer: `--replace`). Files: `production/questions/<section>.md`; sections: `python tools/ask.py sections`. Fields: id, section, question, asked_by, why, status, answer, date.

Seven procedure packages (Agent Skills): [AGENT-SKILLS.md](AGENT-SKILLS.md). Gates: `python tools/test_agent_skills.py`.

## Limits / for the record
- Skills and the hierarchy are instructions for the model: the system is only as good as compliance with `team-protocol.md`; the hook blocks only lock conflicts and protected paths, and only for a recognized caller.
- **Handoff and review (v1.2.1):** `handoff set <id> accepted|done` requires every section filled in (an empty section or a leftover template `( ... )` = code 2; check `handoff check <id>`), and only the receiver or `user` may decide (`--by <agent>` or `CCGS_AGENT`; no identity = code 2). `review new` rejects an author who is the reviewer/peer, a reviewer who is an (indirect) subordinate of the author, and a peer who is a direct subordinate; it warns when the reviewer is not in the author's `reports_to` chain. `review set approved` can be set only by the `reviewer` (or `user`), requires non-empty Findings and Verdict and no unticked items and no `NOT ASSESSED`; `changes-requested` also the `peer_reviewer`. The author never approves their own work.
- `team.py journal` rejects an unknown agent (code 2), like `handoff`.
- `team-init.py` merges a safe `permissions.deny` list into `.claude/settings.json` (`rm -rf`, `git push --force`/`-f`/`+ref`, `git reset --hard`, `git clean -f`, `Remove-Item -Recurse`; Bash and PowerShell) — idempotently, without removing your rules, with a copy `settings.json.bak-team-init`; `--no-deny` turns that off. `validate-push.sh` only warns on push — the force-push block comes from the deny list.
- The journal and memory are generated from agent entries (`team.py journal`); no entries = empty memory ("none recorded").
- The content of `previous-day.md` and of the three-level report is a hint, not evidence — the agent has to verify paths and states. A missing entry in the report means there is no record, not a fact about the project.

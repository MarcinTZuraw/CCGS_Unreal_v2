# TEAM-SYSTEM-SPEC (v1.2.1; sections 21-22 = v1.3.0 DRAFT) - engine-neutral team/agent management system

> **Owner decision - local only:** no GitHub, no cloud, no remote. Use local Git only (`git init`, `git add`, `git commit`, branches, tags); never `git remote add`, `git push`, `gh`, pull requests, the GitHub API or GitHub Actions. Run tests locally: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

Normative spec shared by the Unreal (`CCGS_Unreal_v2`) and Godot variants. Paths, file names and formats below are
exact: a conforming implementation may add engine-specific skills and `owns` paths but must not rename anything here.
Keywords MUST/SHOULD follow RFC 2119. All paths are repo-root relative, POSIX separators, UTF-8, LF line endings.

## 1. Directory layout

```
production/
  team/
    hierarchy.json                  # section 3 (source of truth for the org chart)
    protected-paths.txt             # OPTIONAL (v1.2.1): project additions/relaxations of the default protected paths (section 5.6)
    _HIERARCHY.md                   # generated tree view
    <agent-name>/                   # one per file in .claude/agents/<agent-name>.md  (section 4)
      README.md  notes.md  inbox/  outbox/
  journal/
    YYYY-MM-DD.md                   # daily work journal, one '## <agent>' section per agent (section 6)
    _INDEX.md                       # generated index (newest first)
    _TEMPLATE.md
  locks/
    <sanitized-path>~<hash8>.lock   # JSON, one per locked file/dir prefix (section 5)
  handoffs/   HO-*.md  _TEMPLATE.md # section 9
  reviews/    RV-*.md  _TEMPLATE.md # section 10
  gaps/       GAP-NNN-*.md _TEMPLATE.md   # section 11
  memory/
    previous-day.md                 # auto-generated summary of the previous journal day (section 7)
  toolchain.json                    # programs hooked to asset creation (section 17, v1.2)
tools/
  locks.py        # lock registry CLI + PreToolUse guard (Python >= 3.8, stdlib only)
  team.py         # journal / memory / messages / handoff / review / gap / status helper
  team-init.py    # idempotent bootstrap for any project (section 14)
  test_locks.py   # unit tests, run only in a temp sandbox
  toolchain.py    # program hook-up registry CLI (section 17, v1.2)
  test_toolchain.py  # its tests
.claude/skills/{day-start,day-end,handoff,peer-review,gap-fill,lock-status,team-status,toolchain-setup,toolchain-check}/SKILL.md
.claude/rules/{team-protocol,toolchain-protocol}.md
.claude/hooks/{lock-guard.sh,team-start.sh}
docs/TEAM-SYSTEM.md (Polish user doc)   docs/TEAM-SYSTEM-SPEC.md (this file)
```

Agent names are the file stems in `.claude/agents/`. Folders under `production/` created on demand contain a `.gitkeep`.
Git: `production/locks/*.lock`, `production/locks/*.tmp` and `production/memory/previous-day.md` are ignored (runtime state);
everything else is versioned.

## 2. Roles and identity
An agent identity is a string equal to an agent name. The main session without a named role acts as `producer`
(tier 1 coordinator). The special recipient `user` is the human; it has no workspace.
The environment variable `CCGS_AGENT` (or the hook payload field `agent_type`) identifies the caller when known.
**Honest limitation (v1.2.1):** every guard (hooks, `handoff set`, `review set`) can only enforce rules about *who* acts when it is told who the caller is. `agent_type` exists only inside subagents or `claude --agent`; a plain main session has neither, so unless `CCGS_AGENT` is set the lock guard is ADVISORY ONLY and blocks nothing. The identity is self-declared (an agent could name another agent): the system is cooperative supervision, not a security boundary. The SessionStart banner and `team.py status` state this explicitly. (v1.3.0 draft) "Advisory only" covers the *unidentified* caller of the lock guard and nothing else: a caller that *names* an agent that does not exist (no `.claude/agents/<name>.md`, not `user`) is refused with exit 2 by `team.py journal`/`handoff` and by `step.py begin|attempt|fail|ok` (`--agent` or `CCGS_AGENT`); nothing is written.

## 3. hierarchy.json
```json
{ "version": 1, "engine": "unreal|godot|...",
  "agents": { "<name>": {
      "tier": 1|2|3,                       // 1 director, 2 department lead, 3 specialist
      "reports_to": ["<name>|user"],       // EXACTLY one entry (v1.1; v1 allowed a list)
      "consults": ["<name>", ...],         // optional (v1.1): lateral consultation partners, not reporting lines
      "engine": "unreal|godot|...",        // optional (v1.1): engine-specific agent; no workspace is created in a project without that engine
      "reviewer": "<name>|user",           // hierarchy sign-off (default reports_to[0]); never the agent itself
      "peer_reviewer": "<name>",           // lateral partner: never the agent itself, never == reviewer, never a direct report of the author
      "domain": "one-line role",
      "owns": ["repo/path/or/prefix/", ...],   // authority: paths the agent may edit without a handoff
      "skills": ["skill-name", ...],           // skills assigned to this station
      "tools": ["modeling", ...],              // optional (v1.2): toolchain categories this agent needs (section 17); validated by team.py validate
      "inferred": true                          // only when team tooling guessed the entry
  } } }
```
Rules (checked by `team.py validate`: no cycles, existing agents, existing skills): every agent file has an entry; unknown agents are inferred (tier 3, parent chosen by name heuristics, else `producer`)
`team-init.py` writes a newly created `hierarchy.json` with `skills` reduced to skills present in `.claude/skills` (an existing file is never rewritten). `validate`: a missing kit skill is always an error; a missing engine skill is an error when any engine skill is installed, otherwise a warning (kit-only project). The file format itself is unchanged.
and each inference opens a gap (`level: hierarchy`). Coordination rules: vertical delegation (never skip a tier), horizontal consultation,
conflicts escalate to the shared parent (design -> `creative-director`, technical -> `technical-director`).

## 4. Agent workspace `production/team/<agent>/`
- `README.md` (generated, never overwritten unless `--refresh`): role, tier, reports-to, direct reports, reviewer, peer reviewer, escalation path,
  owned paths, workspace explanation, daily routine, assigned skills.
- `notes.md`: private working notes (methods, not temporary states).
- `inbox/`: incoming messages (section 8); read ones are moved to `inbox/read/`.
- `outbox/`: copies of sent messages.

## 5. File locks
### 5.1 Lock file
`production/locks/<name>.lock`, `<name>` = `<sanitized>~<hash8>.lock` where `sanitized` = repo-relative POSIX path with `/` -> `__`,
the whole string is lowercased (v1.1), every char outside `[a-z0-9._-]` -> `_`, truncated to 100 chars, directory locks get the suffix `__DIR`;
`hash8` = first 8 hex of SHA-1 of the lowercase NFC path (backslashes converted to `/`) without trailing `/` (case-insensitive FS safe, collision safe).
Content (JSON, UTF-8):
```json
{ "path": "Source/Game/Hero.cpp",  "owner": "gameplay-programmer", "task": "STORY-12",
  "purpose": "free text", "started": "2026-10-18T09:00:00Z", "expires": "2026-10-18T11:00:00Z" }
```
`path` ends with `/` for a directory-prefix lock (covers everything below). Times are UTC, `YYYY-MM-DDTHH:MM:SSZ`.

### 5.2 Semantics
- **Acquire** is atomic (`O_CREAT|O_EXCL`). Same owner re-acquiring renews `expires` (keeps `started`). A live lock of another owner => conflict (exit 1).
  Expired lock => atomic takeover under a guard file `<name>.takeover` (re-read inside the guard, then rename to tombstone, then create). A corrupt/half-written lock younger than 10 s counts as a live conflict (v1.1 grace); older corrupt locks are taken over. Guard/temp files `*.takeover`, `*.lck`, `*.tmp`, `*.dead-*` and `.guard-heartbeat` are runtime state and are gitignored. Multiple paths are all-or-nothing.
- **Overlap:** a directory lock conflicts with any lock below it and vice versa; after creating, an acquirer yields to an older overlapping foreign lock.
- **TTL:** default 120 min, maximum 1440 min. Expired locks are ignored everywhere and removed by `gc`.
- **Release** only by the owner (`--force` for a lead on dead/expired locks). Releasing a free path is a no-op success.
- Paths outside the project root and the root itself are rejected (exit 2).

### 5.3 CLI `tools/locks.py` (global option `--root DIR`; default: `CCGS_ROOT`/`CLAUDE_PROJECT_DIR`/walk up to a dir with `.claude` or `project.yaml`)
`acquire <path>... --owner A --task T [--ttl MIN] [--purpose TEXT]` | `release <path>...|--all --owner A [--force]` | `status [<path>] [--owner A]` |
`list [--all] [--json]` | `gc [--dry-run] [--quiet]` | `guard` (hook mode) | `guard-bash` (hook mode, v1.1) | `protected [<path>]` (v1.2.1: print the protected-paths list; with a path exit 1 when protected). Exit: 0 ok, 1 conflict/locked by other, 2 usage or I/O error.
Owner defaults to `CCGS_AGENT`, else `session`.

### 5.4 Enforcement hook `guard`
`PreToolUse` matcher `Write|Edit|MultiEdit` runs `.claude/hooks/lock-guard.sh` -> `locks.py guard` (JSON on stdin: `tool_input.file_path`, optional `agent_type`).
- File under an exempt prefix (`production/{locks,team,journal,handoffs,reviews,gaps,memory,session-state,session-logs}/`, `.claude/agent-memory/`, `.git/`): allow.
- Protected path (section 5.6) without an own lock on it: block when the caller is identifiable; evaluated BEFORE the exempt list (so `.git/` is protected although exempt otherwise).
- Live lock by another owner and caller identifiable: block, exit 2 with message. Caller unknown (or mode `warn`): allow with `additionalContext` advisory that says in words that the edit is NOT blocked because the caller is not identified (v1.2.1).
- No lock: allow silently (v1.1; v1 emitted an advisory). Mode `warn`: allow with advisory. Mode `require` + caller known: block.
- Every run writes `production/locks/.guard-heartbeat` (UTC time) so `team.py status` can show whether the hook runs at all (v1.1).
- Env `CCGS_LOCK_MODE` = `block` (default) | `warn` | `require` | `off`. (v1.3.0 draft) Fail-closed: an unreadable payload, a missing project root or any internal error => exit 2 with the reason on stderr; see 21.7.
`agent_type` is present in hook input only inside subagents or with `claude --agent` (Claude Code hooks docs); otherwise the caller is identified by env `CCGS_AGENT` (v1.1 clarification).
`guard-bash` (v1.1, extended v1.2.1): `PreToolUse` matcher `Bash|PowerShell`, JSON `tool_input.command` (+ optional `cwd`, used to resolve relative paths).
1. Always blocks (exit 2): `find ... -delete`, `find ... -exec rm|del...`, `xargs rm|del...`; quoted strings and heredoc bodies are ignored.
2. (v1.2.1) Shell writes: the command line is split quote-aware into segments (`; | || && &` newline, `( )`), and the paths a segment would modify are extracted: redirections `>`, `>>`, `>|`, `&>`, `N>` (not `/dev/null`, not `>&N`); `tee [-a] F`; `sed -i`/`--in-place`, `perl|ruby -i` (the file arguments); `cp|install|copy` and `mv|move` (the destination; a directory destination means `dir/<basename of each source>`; `-t DIR`; `mv` also its sources); `rm|unlink|rmdir|del|erase|Remove-Item` (arguments); `dd of=F`; `truncate F`; PowerShell `Set-Content|Add-Content|Out-File|Clear-Content|New-Item|Rename-Item|Copy-Item|Move-Item` (`-Path|-LiteralPath|-FilePath|-Destination` or the positional path); `git mv|rm|restore <paths>` and `git checkout -- <paths>`; `bash|sh -c "..."` and `powershell -Command "..."` are scanned recursively (depth 2). Relative paths resolve against `cwd` (else the root), globs expand against the file system, `/c/...` is mapped to `C:/...` on Windows. Each extracted path goes through exactly the same decision as `guard` (foreign live lock, protected path, `require` mode, exempt prefixes, directory locks), so a write is blocked only when its target is locked by ANOTHER agent or protected, and only when the caller is identified; otherwise one advisory is emitted. A command that merely mentions a locked path (`cat`, `grep`, `git add`, a commit message, a quoted string, a comment) is allowed.
3. Everything else (e.g. `git branch -d`, commit messages containing `del`, `except ... as e:`) is allowed. Fail-closed since v1.3.0 draft (21.7), off with `CCGS_LOCK_MODE=off`.
**Known blind spots (not detected):** (v1.3.0 draft: `$(...)`/backticks, inline `python -c`/`node -e` writes, `cmd /c` and recursive directory deletes are now scanned, see 21.7) variables and aliases, scripts and programs writing files (build tools, editors), `find -exec` writers other than rm, `xargs` writers, archive extraction, `git apply`/`git stash pop`/`git merge`, writes through other tools. Treat the shell guard as a safety net against accidental overwrites, not as a sandbox.
Hook commands use `bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/<script>"` (v1.1; handles an empty variable). Scripts resolve the root with `CLAUDE_PROJECT_DIR`, else `pwd -W` (Git Bash on Windows), else `pwd`, and try `python`, `py`, `python3` in this order. stdout/stderr of all tools are UTF-8.
The hook cannot make an agent acquire; the acquire-before-edit duty is stated in `.claude/rules/team-protocol.md`. If no Python >= 3.8 is found the script prints a stderr notice and exits 2 (v1.3.0 draft, fail-closed; before: exit 0).

### 5.6 Protected paths (v1.2.1)
A project-neutral default list is built into `tools/locks.py` (`PROTECTED_DEFAULT`): `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `id_rsa*`, `id_dsa*`, `id_ecdsa*`, `id_ed25519*`, `.netrc`, `.pypirc`, `credentials.json`, `service-account*.json`, `secrets/`, `.git/` (also nested), `.ssh/`. Never protected by the defaults: `.env.example|sample|template|dist`, `*.pub`. Additionally the lock records `production/locks/*.lock` of ANOTHER agent (live) are protected against hand edits/deletion.
Pattern syntax: matched case-insensitively on the repo-relative POSIX path; a pattern without `/` matches the file name at any depth; with `/` it is anchored at the root (`**/` prefix = any depth); a trailing `/` means everything below.
`production/team/protected-paths.txt` (optional, UTF-8): one pattern per line, `#` comments; `pattern` adds; `!pattern` removes an identical default or, when it is not a default, adds an exception.
Semantics: an edit (Write/Edit/MultiEdit or a shell write) to a protected path is blocked (exit 2) when the caller is identified and does NOT hold a live lock it acquired on that path - the lock is the explicit "I intend to change this". Unidentified caller: advisory only. `CCGS_PROTECTED_MODE` = `block` (default) | `warn` | `off`. A foreign lock still blocks as in 5.4. The list is a guard rail against accidental edits, not secret scanning: it does not read file contents and does not stop `git add`/commit of such files (use `.gitignore` and a secret scanner for that).

## 5.5 Validation and name rules (v1.1)
Agent names `^[a-z0-9][a-z0-9-]{0,63}$`; dates `YYYY-MM-DD` and real calendar dates; invalid input => exit 2 (no path traversal). `team.py validate` checks hierarchy rules and exits 1 on errors. New files created by `journal`/`gap add`/`handoff`/`review`/`msg` use exclusive create; a name clash gets a `-N` suffix instead of overwriting. `journal`, `_INDEX.md` updates and `gap add` (numbering + dedupe) run under a file mutex, so parallel writers lose no entries and never duplicate GAP numbers. Handoff to an unknown agent => exit 2. (v1.2.1) `journal` for an agent that has no `.claude/agents/<name>.md` (and is not `user`) => exit 2 and nothing is written; a handoff from an agent to itself => exit 2.

## 6. Journal `production/journal/YYYY-MM-DD.md` (local date)
```
# Work journal - YYYY-MM-DD
<!-- team-journal v1 ... -->

## <agent-name>
- [kind] HH:MM text
```
`kind` in `done decision blocker next note handoff review gap`. One section per agent; entries append inside the agent's section.
`_INDEX.md`: table `| Date | Agents | Entries | Agents active |`, newest first, regenerated by `team.py index`.

## 7. Previous-day memory `production/memory/previous-day.md`
Generated by `team.py memory [--date D]` (also by the SessionStart hook when `generated_for` != today and by `/day-end`).
Front matter: `generated_for`, `source_journal` (latest journal date < `generated_for`, or `none`), `days_since_source` (integer, v1.1; a NOTE line in the body when > 1), `generated_at`.
Body: sections Done, Decisions, Blockers, Carry-over (next), Handoffs/reviews/gaps raised (per agent), agents with no entry, and "Still open now"
(handoffs, gaps, reviews, live locks). Consumers MUST verify any path/state it names before relying on it.

## 8. Messages
File `production/team/<to>/inbox/YYYYMMDD-HHMMSS-<from>-<subject-slug>[-N].md`, copy in `<from>/outbox/`.
Front matter keys: `from`, `to` (comma list), `subject`, `kind` (`message|handoff|review|gap`), `ref`, `created`, `status` (`unread|read`); body free text.
Recipients: names, `@reports` (sender's direct reports), `@leads` (tier 2), `@directors` (tier 1), `@all`. Unknown recipient => gap.

## 9. Handoffs `production/handoffs/HO-<stamp>-<from>-to-<to>-<slug>.md`
Front matter: `id from to task status created locks_held`; `status` in `open|accepted|done|rejected`.
Body sections (all mandatory): Goal, Context, Files, Locks held, Acceptance criteria, Open questions, Next owner.
Creating a handoff messages the receiver. Locks transfer by release (sender) + acquire (receiver).
Validation (v1.2.1, `team.py`; exit 2 on violation): `handoff check <id>` reports empty sections (exit 2 when any). `handoff set <id> accepted|done` requires every section to hold real content; `rejected` requires a non-empty Open questions (the reason). Content = what is left after removing HTML comments, `>` quote lines, unticked `- [ ] (placeholder)` items and paragraphs that consist only of a `(...)` placeholder - so the unfilled template never passes; write `none - <why>` for an intentionally empty section. Who: `accepted|done|rejected` may be set only by the receiver (`to`) or `user`; `open` (re-open) also by the sender. The actor is `--by <agent>`, else env `CCGS_AGENT`; neither => exit 2 (identity is never guessed). Accepted/rejected records get `status_set_by: <agent>`.

## 10. Reviews `production/reviews/RV-<YYYYMMDD>-<author>-<slug>.md`
Front matter: `id subject author reviewer peer_reviewer status created`; `status` in `pending|approved|changes-requested`.
`reviewer` and `peer_reviewer` come from `hierarchy.json`; both are notified. Checklist (acceptance criteria, authority, locks, engine conventions, evidence,
journal, gaps), Findings, Verdict. Self-review is forbidden; an unassessable item is `NOT ASSESSED`, never approval.
Validation (v1.2.1, exit 2 on violation): `review new` fails when the author is unknown, when `reviewer` or `peer_reviewer` is the author, when the reviewer is a (transitive) subordinate of the author (it reports to the author through the `reports_to` chain), or when the peer reviewer is a direct report of the author; it warns (stderr, exit 0) when the reviewer is not in the author's `reports_to` chain (consistent with `validate`, section 3) or equals the peer reviewer. `review check <id>` reports empty Findings/Verdict. `review set <id> approved|changes-requested` needs non-empty Findings and Verdict; `approved` may be set only by the record's `reviewer` (or `user`), `changes-requested` by `reviewer`, `peer_reviewer` or `user`; the author never; a subordinate of the author never; `approved` also requires that no Checklist item is unticked and none contains `NOT ASSESSED`. Actor: `--by <agent>` else `CCGS_AGENT`, else exit 2. The record gets `status_set_by`.

## 11. Gaps `production/gaps/GAP-NNN-<slug>.md`
Front matter: `id title level owner reported_by status created`; `level` in `project|director|lead|specialist|team|hierarchy`; `status` in `open|assigned|filled|wontfill`.
Body: What is missing, Needed to fill it, Resolution. Owner is the agent whose `owns` covers the artifact (else its reports-to). Gaps are filled from sources, never invented.

## 12. Skills (user-invocable, `.claude/skills/<name>/SKILL.md`)
`/day-start` (read memory, README, inbox, locks, gaps/handoffs/reviews; write plan), `/day-end` (journal, release/hand over locks, route open items, memory),
`/handoff`, `/peer-review` (new|do|list), `/gap-fill` (scan by hierarchy level, log, assign, close), `/lock-status` (list, gc), `/team-status` (dashboard), `/toolchain-setup` and `/toolchain-check` (v1.2, section 17).
Engine skills are separate and mapped to agents through `hierarchy.json` `skills`.

## 13. Session start
Hook `team-start.sh` (SessionStart): runs `team.py brief --refresh` - removes expired locks, regenerates the memory if stale, prints a banner
that tells the agent to run `/day-start` and (v1.2.1) one line stating whether the lock guard can identify the caller (`CCGS_AGENT`) - without it the guard is ADVISORY ONLY; v1.2 adds one line with the number of unassigned toolchain categories (silent at 0). `CLAUDE.md` carries the same pointer. Fail-open, no stdin read.

## 14. Bootstrap `tools/team-init.py [--target DIR] [--patch-agents] [--no-hooks] [--force]`
Idempotent, never overwrites existing files (except with `--force`, which still skips `hierarchy.json`): copies the kit files from the repo it lives in,
creates the section 1 tree, runs `team.py workspaces`, merges the three hooks (SessionStart team-start; PreToolUse `Write|Edit|MultiEdit` guard; PreToolUse `Bash|PowerShell` guard-bash) into `.claude/settings.json` (adds only missing entries, upgrades v1 `$CLAUDE_PROJECT_DIR` commands, tolerates BOM/invalid JSON, preserves CRLF), adds every missing ignore line to `.gitignore` separately under the `# team system runtime state` marker (idempotent; upgrades older blocks with the v1.1 lines `*.lck`, `*.takeover`, `.guard-heartbeat`; the full list is `production/locks/*.lock`, `*.tmp`, `*.dead-*`, `*.takeover`, `*.lck`, `.guard-heartbeat`, `production/memory/previous-day.md`, `production/*.tmp`, `production/*.lck` (toolchain registry mutex lives in `production/`) and `*.bak-team-init`; `test_team.py` checks it against the repo `.gitignore`),
merges (v1.2.1) a safe `permissions.deny` list into `.claude/settings.json` (Bash and PowerShell: `rm -rf` variants, `git push --force`/`-f`/`+ref`, `git reset --hard`, `git clean -f` variants, `Remove-Item -Recurse`): only missing entries are appended, existing user entries are never removed/reordered, an entry the user explicitly lists in `allow` or `ask` is skipped, the first modification saves `settings.json.bak-team-init`, a second run changes nothing, `--no-deny` opts out (`validate-push.sh` only warns on pushes - denying a force push is the job of this list), adds a Team System block to `CLAUDE.md` (marker `<!-- team-system -->`), and with `--patch-agents` appends a marker-delimited block to each agent file.
Re-running reports "unchanged" for everything already present.

## 15. Requirement mapping (the seven product requirements)
1 own workspace in the hierarchy -> sections 3-4. 2 previous-day memory -> 6-7 + `/day-start`,`/day-end`. 3 team data exchange on and between tiers -> 8, `msg` recipients, shared journal.
4 full task handoff -> 9, `/handoff`. 5 mutual supervision -> 10, `/peer-review`, `/team-status`, locks visible to all. 6 shared project correctness -> reviews + locks + gaps + rules.
7 filling missing data on every level -> 11, `/gap-fill`, inferred-hierarchy gaps.

## 16. Engine-neutral notes for implementers
Only these are engine specific: `hierarchy.json` `owns` paths and engine agents (e.g. Unreal `Source/`, `Content/`; Godot `src/`, `assets/`), engine skills and their mapping,
exempt-path list additions, and binary-asset locking advice (Unreal `.uasset/.umap` need VCS locks; Godot `.tscn/.tres` are text and merge, `.import` caches are ignored).
Everything else (formats above, exit codes, skill names, `toolchain.json` and `toolchain.py`) MUST match so journals, locks and handoffs are interchangeable between variants.

## 17. Toolchain registry (v1.2) - programs hooked to asset creation
Purpose: every agent that produces game assets works only through a program the producer hooked up and logged into. Identical in the Unreal and Godot variants; engine hints belong in skill examples, never in this format.
Producer's standing order (Polish, verbatim): "Godot jest łatwiejszy i prostszy niż UE, ale oba programy wymagają tych samych standardów. Jeśli brakuje danych, program ma kierować producenta do wykonania kroków np. w Blenderze lub innych programach, których producent nie ustalił od razu (nie podpiął programów do tworzenia elementów gry). Każdy z dwóch programów musi wołać od producenta podpięcia agentów pod odpowiednie programy do tworzenia zasobów gry. Wybór płatnego czy darmowego programu nie jest dla agentów przeszkodą ani ograniczeniem; agent może co najwyżej przypomnieć o płatnościach w danym programie. Agent wymaga zalogowania się w odpowiednim programie, by móc z niego korzystać; inaczej nie podejmie pracy i nie wypełni zadania."
Variant note (Unreal): UE is more demanding (DCC such as Blender/Maya + FBX/glTF export, Substance, Quixel/Fab) - the standard is the same; such hints appear only as examples in `/toolchain-setup`.

### 17.1 `production/toolchain.json` (UTF-8, LF, no BOM on write; BOM tolerated on read)
```json
{ "version": 1, "spec": "1.2", "note": "free text",
  "entries": [ {
    "id": "modeling",                  // ^[a-z0-9][a-z0-9-]{0,63}$, unique
    "category": "modeling",            // modeling|texturing|animation|audio|music|vfx|ui-art|concept-art|video|version-control|other
    "program": "Blender",              // any program, free or paid; "" while unassigned/declined
    "license": "free",                 // free|paid|subscription|unknown
    "status": "unassigned",            // unassigned|assigned|login-required|ready|declined-by-producer
    "login_confirmed": false,          // bool, set ONLY by the producer (login-confirm); no passwords/tokens are ever stored
    "owner_agents": [],                // agent names ^[a-z0-9][a-z0-9-]{0,63}$ or "*" (every agent)
    "path_or_launcher": "",            // install path, launcher or command (free text, no secrets)
    "notes": "",
    "last_checked": ""                 // "" | YYYY-MM-DD | ISO date-time
  } ] }
```
The shipped template has one entry per category (`id` = category), all `unassigned`, `login_confirmed: false`. More entries per category are allowed (e.g. two programs); ids stay unique.
Consistency rules (`toolchain.py validate`, exit 1): all fields present; enums valid; `assigned|login-required|ready` need a non-empty `program`; `ready` needs `login_confirmed: true` and non-empty `owner_agents`; `login_confirmed: true` is invalid in any other status; any key that looks like a secret (`pass`, `secret`, `token`, `hasło`, `credential`, `api key`, `pwd`) is an error. Unknown keys and missing categories are warnings.

### 17.2 `tools/toolchain.py` (global `--root DIR`, same root resolution as locks.py)
`init` | `status` | `list [--category C] [--json]` | `assign --category C --program P [--license L] [--agents a,b | --add a,b] [--id ID] [--path X] [--notes N]` | `login-confirm --id ID | --category C [--program P]` | `login-reset ...` | `decline --category C|--id ID [--reason T]` | `require --agent A --category C [--notify] [--quiet]` | `report [--json] [--strict]` | `brief` | `validate`.
`assign`, `login-confirm`, `login-reset`, `decline` are producer-only: the caller is `--by`, else env `CCGS_AGENT`, else `producer`; any other caller => exit 2 (cooperative guard, like locks). `assign` sets status `assigned` and `login_confirmed: false` (adding agents to a `ready` entry keeps the login). `login-confirm` needs an assigned entry with owners and sets `ready`.
Read-modify-write runs under the same O_EXCL guard-file mutex as `team.py` (`mutex()`, `production/toolchain.json.lck`, stale after 30 s) and replaces the file atomically (`*.tmp` then `os.replace`), so parallel writers lose nothing and readers never see partial JSON. Agent names and ids are validated with `^[a-z0-9][a-z0-9-]{0,63}$`; all I/O is UTF-8.
`require` semantics: ready for agent A in category C iff an entry exists with `status: ready`, `login_confirmed: true` and A (or `*`) in `owner_agents`. Otherwise it prints a Polish explanation of what the producer must do and exits 3. `--notify` additionally logs a deduplicated GAP (`team.py gap add` semantics, owner `producer`) and sends the producer an inbox message. A paid/subscription program yields a payment reminder only - never a block.

### 17.3 Exit codes
`0` ok / ready | `1` `validate` errors | `2` usage, invalid name/category, producer-only violation, I/O error | `3` not ready (`require`: no file, no entry, unassigned, declined-by-producer, agent not in `owner_agents`, assigned/login-required without confirmed login; `report --strict`: anything missing).

### 17.4 Agent protocol and integration
- Rule `.claude/rules/toolchain-protocol.md`: before a task that needs an asset run `toolchain.py require`; on exit 3 the agent does NOT start, logs a GAP (`team.py gap add`), messages the producer, asks for hook-up/login, and never works around it. Related: `/gap-fill`, `/handoff`, `/day-start` (runs `report`), `/team-status`.
- Skills: `/toolchain-setup` (producer-guided; modes setup | check | category:<name>), `/toolchain-check` (read-only quick report).
- `hierarchy.json`: optional per-agent `tools: ["<category>", ...]` (categories needing a program); checked by `team.py validate` (must be a list of valid categories => else error). Absent = no requirement (backward compatible with v1.1). `toolchain.py report` lists agents whose `tools` are not ready for them.
- SessionStart hook `team-start.sh` also runs `toolchain.py brief`: one line with the number of unassigned categories and of categories waiting for login; silent when 0 or when the registry is absent. `team.py status` prints a summary line.
- `team-init.py` ships `tools/toolchain.py`, `tools/test_toolchain.py`, the rule, both skills and the template `production/toolchain.json`.

## 18. Changes v1.1 -> v1.2
1. New file `production/toolchain.json` (format 17.1) and CLI `tools/toolchain.py` with tests `tools/test_toolchain.py`.
2. New exit code 3 (not ready) for `toolchain.py require` / `report --strict`.
3. `hierarchy.json`: optional field `tools` (list of toolchain categories); `team.py validate` checks it; no `version` bump (still `1`).
4. New rule `.claude/rules/toolchain-protocol.md`; new skills `/toolchain-setup`, `/toolchain-check`; `/day-start`, `/team-status`, `/gap-fill`, `/handoff` mention the toolchain.
5. Hook `team-start.sh` prints the toolchain count (silent at 0); `team.py status` prints a toolchain line.
6. `team-init.py` kit lists extended; ignore line `production/*.tmp`.
7. Spec title and bootstrap sections updated; nothing in v1.1 was renamed or removed.

## 19. Release packaging and branding (v1.2.x)
1. `VERSION` (semver, one line) is the product version. `tools/build_release.py` builds `<out>/game-studio-ue-<VERSION>.zip` plus `SHA256SUMS` (`<hex>  <name>`); default out dir `dist/` is gitignored; deterministic; excludes `.git`, local files, `_wylaczone*`, runtime state; `--verify` unpacks, runs `team-init` twice on an empty directory (second run must change nothing) and `team.py validate` in the unpacked release.
2. `branding.json` is the single source of product name, sale name, disclaimers and the list of files touched by `tools/brand.py` (dry run unless `--write`). `LICENSE` and `THIRD_PARTY_NOTICES.md` are never modified.
3. `.gitignore` list written by `team-init` (section 15) is now identical to the repo's runtime-state block plus `*.bak-team-init`.

## 20. Changes v1.2 -> v1.2.1 (guard honesty, shell writes, protected paths, validation)
1. `guard-bash` additionally blocks shell writes onto paths locked by another agent or protected (5.4); `protected` CLI command and `production/team/protected-paths.txt` (5.6); default protected list; `CCGS_PROTECTED_MODE`.
2. Unidentified caller => guard is advisory only: now stated in the advisory text, the SessionStart banner, `team.py status`, `lock-guard.sh`, and section 2.
3. `team.py journal` rejects unknown agents (exit 2); `handoff`/`review` validation and `check` actions, `--by` and `status_set_by` (sections 9, 10); handoff to self rejected.
4. `team-init.py` merges a safe `permissions.deny` list, `--no-deny` (section 14).
5. No renamed or removed file/format; new optional file and optional front-matter key `status_set_by`; older records remain readable. Behaviour change to note: `handoff set` and `review set` now need an identified actor (`--by` or `CCGS_AGENT`).

## 21. Checkpoints, attempt limit, STOP and gate precheck (v1.3.0 DRAFT)
Status: draft. Implemented in the Unreal variant by `tools/step.py` and `tools/gate_precheck.py`; the same file names and the same interface (21.1) are proposed for the Godot variant. It becomes normative only when both variants agree. Nothing in 1.2.x is renamed or removed; everything here is additive. Motivation: failed attempts are the most expensive tokens; checkpoints, a hard limit of two attempts per step and scripted pre-checks keep the model on judgement, not on bookkeeping.

### 21.1 Interface shared by both tools
- `python tools/<tool>.py [--root DIR] [--json] <command> ...`; `--root` and `--json` are accepted before and after the command (root resolution as in 5.3).
- With `--json`, stdout is exactly one JSON object `{"ok": bool, "code": int, "message": str, "data": object}`; `code` equals the process exit code and `ok` is true iff `code` is 0. Argument and data errors use the same envelope. Without `--json` the message (plus detail lines) goes to stdout when ok and to stderr otherwise.
- Exit codes: `0` ok | `1` refused / attempt limit reached / STOP active / at least one FAIL | `2` bad argument or bad data (invalid name, path outside the root, unreadable or invalid JSON, producer-only command by someone else) | `3` not ready: toolchain or login not ready (as `toolchain.py require`) or something cannot be assessed by a script.
- Names (checkpoint ids, agents) match `^[a-z0-9][a-z0-9-]{0,63}$`; paths are normalised by `locks.py` (`norm_rel`: inside the root, NFC, POSIX separators). All I/O is UTF-8, LF, no BOM. Writes are atomic (temp file in the same directory, flush + fsync, `os.replace` retried on Windows `PermissionError`); read-modify-write runs under the `team.py` `mutex()` guard (`<file>.lck`).

### 21.2 Checkpoint file `production/checkpoints/<id>.json`
```json
{ "version": 1, "spec": "1.3", "id": "hero-jump", "agent": "gameplay-programmer", "title": "free text",
  "status": "open",                      // open | stopped | done
  "created": "2026-10-18T10:00:00Z", "updated": "...", "max_attempts": 2, "gap": null,
  "steps": [ { "n": 1, "title": "add jump input", "status": "ok",        // in-progress | ok | stopped
               "started": "...", "finished": "...", "category": null, "paths": ["Source/Game/Hero.cpp"],
               "attempts": [ { "n": 1, "started": "...", "finished": "...", "result": "ok", "note": "" } ],   // result: pending | fail | ok
               "files": { "Source/Game/Hero.cpp": "<sha-256 hex>" } } ] }
```
Rules: at most two attempts per step; only the last step may be unfinished; a stopped checkpoint additionally carries `stopped_at`, `stop_reason` and `gap`; `resume` moves the failed attempts to `previous_attempts` of the step and gives it a fresh budget.

### 21.3 `tools/step.py`
(v1.3.0 draft) `--agent A` / `CCGS_AGENT` must be `user` or have `.claude/agents/<name>.md` when `.claude/agents/` exists; otherwise exit 2 `bad_argument_or_data` ("unknown agent"), as in the Godot edition. Commands: `begin <id> --agent A --step TITLE [--category C] [--paths p1,p2] [--title T]` | `attempt <id>` | `fail <id> --note TEXT` | `ok <id> [--files f1,f2] [--note T] [--final]` | `status [<id>] [--strict]` | `stop --reason TEXT [--by A]` | `resume [--id ID] [--by producer|user]` | `verify <id> [--step N]` | `validate`.
- `begin` creates the checkpoint when missing and starts the next step; it refuses (1) while production/STOP exists, when the checkpoint is stopped/done, belongs to another agent, or the previous step is still in progress; with `--category` it requires `toolchain.py require` semantics (not ready = exit 3, nothing written); with `--paths` it requires a valid lock held by the agent (21.5 `step` checks).
- `attempt` registers attempt 1 or 2. An attempt left without a result counts as failed when the next `attempt`/`fail` arrives. A third attempt request after two failures is refused (1) and raises the STOP.
- `fail` records the failure; the first leaves one attempt (exit 0); the second raises the STOP (exit 1). `ok` closes the step, stores the SHA-256 of `--files` and thereby resets the budget for the next step; `--final` closes the whole task.
- STOP (raised by the second failure or by `stop`): creates `production/STOP` (JSON `{id, agent, by, step, step_title, reason, gap, at}`, exclusive create, first STOP wins), one deduplicated gap through `team.py` `gap_add` (level project, owner producer, title `STOP <id> step <n> failed 2 attempts`), a journal entry of kind `blocker` and a message to the producer inbox (the last two only for known agents; failures are reported in `data.warnings`, never hidden). Locks are NOT released automatically: `data.locks_held` lists them for the agent to release or hand off.
- While `production/STOP` exists, `begin`, `attempt` and `ok` are refused (1); `fail`, `status`, `verify`, `validate` and `stop` still work. An unreadable STOP file still blocks (fail closed).
- `resume` is producer-only (`--by`, else `CCGS_AGENT`, else `producer`; anyone else = 2). It never deletes: STOP is moved to `production/checkpoints/_stop-history/<stamp>-<rand>-STOP.json`. It re-opens the stopped step of `--id` (default: the id named in STOP) with a fresh two-attempt budget; the gap stays open until `team.py gap set <id> filled`.
- `verify` compares the files recorded by `ok` (default: the latest passed step) with the disk; drift = exit 1. There is no git commit or rollback in this variant (see 21.6).

### 21.4 Gate-precheck statuses
`PASS` | `FAIL` (artifact missing or refused) | `NOT_READY` (toolchain or login) | `NOT_ASSESSED` (cannot be decided by a script; never reported as PASS) | `INFO` (advisory, no effect on the exit code). Exit: any `FAIL` -> 1; else any `NOT_READY` or `NOT_ASSESSED` -> 3; else 0. The tool reads, counts and matches headings; it never judges quality or content.

### 21.5 `tools/gate_precheck.py`
`phase <phase> [--profile P]` | `step --agent A [--category C] [--paths ...] [--require-file ...] [--gdd ...] [--checkpoint ID] [--profile P]` | `gdd <file>[,<file>...] [--profile P]` | `list`.
- `phase` (target phase as in `/gate-check`: systems-design, technical-setup, pre-production, production, polish, release) evaluates the `full` baseline of `.claude/skills/gate-check/references/gate-*.md` where a script can: file/glob presence, headings, ADR sections, GDD sections, smoke/QA verdict lines, open S1-S3 bug reports, toolchain registry validity, open gaps, STOP. Workflow-tier reductions are applied by the model, not by the script. Unreal-specific items: `engine.name` is Unreal, `engine.version` appears in `docs/engine-reference/unreal/VERSION.md`, test root `Source/<Module>/Private/Tests/`, `*.uproject` (FAIL from `production` on), code under `Source/<Module>/`.
- `step` (also used by `step.py begin`): `stop` (no production/STOP), `toolchain` (category ready for the agent), `lock:<path>` (a non-expired lock of the agent covers the path; foreign lock or none = FAIL; team-state paths are lock-exempt), `file:<path>` (exists, not empty), `gdd:<file>` (sections), `checkpoint:<id>` (open and owned by the agent).
- GDD sections follow `.claude/scripts/gdd-structure-check.sh` (same eight sections, same heading rule, presence only). Profiles: `full` = all eight; `standard` = Overview, Detailed Rules, Edge Cases, Dependencies, Acceptance Criteria (Formulas only if the system has numeric rules: the model decides); `minimal` = existence only. Default profile: `modes.rigor` of `project.local.yaml`, then `project.yaml`, else `standard` (`data.profile_source` says which).
- Read-only and deterministic: the same files give byte-identical output.

### 21.6 Not enforced / open for the Godot comparison
- Cooperative, like the locks: nothing forces an agent to call the tools. A `Stop`/`SubagentStop` hook that checks for an open step is proposed, not implemented, not verified against a live Claude Code.
- The UE variant records SHA-256 of files instead of git commits; a git-based checkpoint (commit on `agent/<agent>/<task>` plus `git restore --source`) is a possible alternative that needs the user's decision, because `git commit` is not in `permissions.allow`.
- Whether `production/checkpoints/*.json` should be committed (shared progress) or ignored is open; the UE variant ignores only `*.tmp`, `*.lck` and `production/STOP`.
- The scripted gate items depend on file names used by the skills (for example `production/qa/smoke-*.md`, `qa-signoff-*.md`) and on a `Verdict:` line; a report written differently is `NOT_ASSESSED` or `FAIL`, never `PASS`.

### 21.7 Guards: fail-closed, closed gaps and known limits (v1.3.0 DRAFT)
- **Fail-closed.** `lock-guard.sh` exits 2 when `tools/locks.py` is missing, no Python >= 3.8 is found, or `locks.py` ends with any code other than 0/2; `locks.py guard|guard-bash` exit 2 on an unreadable (non-JSON) payload, a missing project root or any exception. A payload without a write target, and a target outside the project, are still allowed (nothing to guard). Every lock-guard entry in `settings.json` (and the ones `team-init.py` writes or upgrades) carries `"onFailure": "block"` (Claude Code hooks reference, "Block the action when a hook fails", v2.1.295+), so a hook that cannot start or times out blocks too. Older Claude Code versions ignore the key; the in-hook exit 2 still applies whenever bash runs. Deliberate bypass: `CCGS_LOCK_MODE=off` (checked with shell builtins only).
- **Windows without Git Bash.** Hook commands are shell form (`bash "..."`). Without Git Bash Claude Code runs them in PowerShell, where they fail to start; with `onFailure: block` every Write/Edit/Bash/PowerShell call is then blocked (fail-closed by design). Fix: install Git for Windows or set `CLAUDE_CODE_GIT_BASH_PATH`; `CCGS_LOCK_MODE=off` cannot help because the hook never starts.
- **Closed in guard-bash:** `git push --force|-f|--force-with-lease|--mirror|+refspec`, `git reset --hard`, `git clean -f` are always blocked (identity not needed; also after `cd x &&`, `env`, `git -C dir`, inside `bash -c`, `powershell -Command`, `cmd /c`, `$(...)` and backticks) - the same set as the `permissions.deny` list, which a prefix such as `cd x &&` does not reach. Bodies of `$(...)` and backticks (also inside double quotes) are scanned like top-level commands. `cmd /c` is scanned like `bash -c`. Inline interpreter code (`python|py|python3 -c`, `node -e`, `perl -e`, `ruby -e`, `php -r`) that contains a file-writing call (`open(..., 'w'|'a'|'x')`, `write_text`, `os.remove/unlink/rename/replace`, `shutil.rmtree/move/copy*`, `fs.writeFileSync` & co.) has every string literal treated as a candidate target. A recursive delete or move of a directory (`rm -r`, `Remove-Item -Recurse`, `rmdir /s`, `mv dir`, `shutil.rmtree`) is checked against every lock below that directory.
- **Closed in guard:** the matcher `mcp__.*__(write|edit|create|move|delete|remove|rename).*` (JS regex, hooks reference "Match MCP tools") sends MCP write tools to `locks.py guard`, which reads `path`, `file_path`, `destination`, `source`, `target`, `new_path`, `old_path`, `paths[]` for `mcp__*` tools (`file_path`/`notebook_path` otherwise). `NotebookEdit` was already covered (1.2.1).
- **Known limits (text-scan guard, advisory for the unidentified caller, not a sandbox):** variables and aliases (`rm $F`), paths built at run time, scripts and programs that write files (`python build.py`, editors, build tools, `git apply`/`stash pop`/`merge`, archive extraction), `powershell -EncodedCommand`, string literals split or concatenated in inline code, MCP tools whose names do not contain write/edit/create/move/delete/remove/rename or that name the path in another key, copying a protected file OUT of the project (a read, not a write; secrets are not scanned). `WebFetch` has no local write target, so there is nothing for the lock guard to check; its control is `permissions` (`WebFetch(domain:...)`). The deny list and `guard-bash` remain a safety net against accidents, not a security boundary; enforcement needs OS sandboxing (Claude Code `sandbox`) or the permission system.

### 21.8 Concurrency guarantees of step.py (v1.3.0 DRAFT)
- Every read-modify-write of `production/checkpoints/<id>.json` runs under `team.py` `mutex()` (`<file>.lck` with pid/host/token, stale only if the owner pid on this host is dead or the guard is older than `CCGS_MUTEX_STALE`, default 300 s; takeover by atomic rename; wait `CCGS_MUTEX_WAIT`, default 30 s). A wait that runs out returns exit 1 with `data.reason = "busy"` and writes nothing.
- Writes: temp file in the same directory, flush + fsync, `os.replace` retried 100 x 50 ms on Windows `PermissionError`; the temp file is removed on every failure path. Reads retry on `PermissionError` (100 x 50 ms) and treat a vanished file as missing.
- Tested by `tools/test_concurrency.py` (`StepConcurrency`, 40 processes by default, `CCGS_STRESS_PROCS`): parallel `begin` on one id creates exactly one step; parallel `attempt` on one id grants exactly attempts 1 and 2 and then exactly one `attempt_limit` STOP; `begin`/`attempt`/`ok --final` on 40 different ids all succeed; mixed commands return 0/1/2/3 as specified; no `.tmp`/`.lck` leftovers and `validate` passes.

### 21.8 Definition of done, readiness gate, STOP guard, task card (v1.3.0 draft)
- `step.py ok` requires `--files`, `--evidence <p1,p2>` (sha256 stored) or `--verify "<cmd>"` (run in the project root, timeout `CCGS_VERIFY_TIMEOUT`, default 900 s; non-zero = exit 1 `verify_failed`, timeout = exit 1 `verify_timeout`, nothing written). None = exit 2 `no_evidence`, nothing written. `CCGS_DOD=off` restores the old behaviour.
- Readiness gate before a task: `step.py status --strict`, `step.py validate`, `gate_precheck.py step --agent <a>`; any non-zero exit = stop and report.
- STOP guard: `locks.py guard|guard-bash` (`stop_check`) block an identified non-producer caller while `production/STOP` exists, except kit tools, `git status/diff/log/show` and writes under `production/{team,journal,gaps,handoffs,memory,session-state,locks}/`. Unidentified caller: advisory. `CCGS_STOP_GUARD=off` (or `CCGS_LOCK_MODE=off`) disables it.
- Task card: `docs/TASK-CARD.md`; `team.py handoff new|check|set` validate it (exit 2). Outputs must be files inside the project root.
- No invention: agents create only what the card and existing design docs/assets define; missing = gap + escalation.

### 21.10 Attempt budget and questions in step.py (v1.3.0 draft)
`step.py begin ... --card <HO-id>` (the card's Who must be the agent; Attempt budget 1..2) or `--budget 1|2` stores `max_attempts` in a NEW checkpoint (fixed afterwards: a different value = exit 2; `validate` rejects values outside 1..2). `attempt`/`fail` stop at that limit. Every step.py exit 3 carries `data.questions` = [{section, check, question, why}] (from the failed prechecks, else one question built from the message) and prints `QUESTION for producer` lines.

### 21.9 Question register (v1.3.0 draft, shared with the Godot kit)
`tools/ask.py ask --section S --question Q --by A --why W | answer ID --answer T [--replace] | list [--open] [--section S] | find TEXT [--section S] | sections`, `--json` -> `{ok, code, message, data}`. File `production/questions/<section>.md`; entry `## Q-<SECTION>-<NNN>` with single-line `- id/section/question/asked_by/why/status (open|answered)/answer/date (YYYY-MM-DD)`. Sections: design, narrative, art, audio, ux, architecture, code, qa, release, team, production (`SECTIONS` maps them to this kit's paths; longest pattern wins). Dedupe: lower case, Polish diacritics, punctuation stripped, single spaces; a duplicate returns exit 0 with the existing entry. Exit 1 = different answer without `--replace`; 2 = bad argument / damaged file (nothing changed); 3 = busy or I/O error. `gate_precheck.py` exit 3 adds `data.questions` = [{section, check, question, why}].

## 22. Changes v1.2.1 -> v1.3.0 (draft)
1. New `tools/step.py` and `tools/gate_precheck.py` with tests `tools/test_step.py` and `tools/test_gate_precheck.py`; new runtime state `production/checkpoints/` and `production/STOP`.
2. Common interface: `--json` envelope `{ok, code, message, data}`; exit codes 0/1/2/3 as in 21.1.
3. `team-init.py` ships the four files and the `permissions.allow` rules; `.gitignore` gains the runtime-state lines; `settings.json` allows `python|py tools/step.py *` and `tools/gate_precheck.py *`.
4. No existing file format was changed. `team.py` and `toolchain.py` are reused, not modified.
5. (2026-10-20) Guards fail-closed and gaps closed (21.7): `locks.py` `guard`/`guard-bash`, `lock-guard.sh`, `"onFailure": "block"` on the lock-guard hooks, MCP write-tool matcher; `team-init.py` writes/upgrades them and adds `PowerShell(...)` allow rules mirroring the `Bash(...)` ones; ships `tools/test_concurrency.py`.
6. (2026-10-20) `step.py`: mutex wait honours `CCGS_MUTEX_WAIT`, a busy checkpoint is exit 1 `busy`, `atomic_write` never leaves a temp file (21.8).
7. (2026-10-20) `step.py` refuses an agent name without `.claude/agents/<name>.md` (exit 2, nothing written); parity with the Godot edition (`test_interface_compat.py` `test_known_difference_unknown_agent_name`).
8. (2026-10-22) New `tools/agent_mech.py` (section 23) with `tools/test_agent_mech.py`; no existing tool or file format changed.
9. (2026-10-22) New `tools/wgl.py` (section 24) with `tools/test_wgl.py`; advisory `wgl-report` row in `gate_precheck.py`.

## 23. Mechanical agent duties: `tools/agent_mech.py` (v1.3.0 draft)
Goal: fewer tokens. The mechanical half of eight agents runs as a deterministic, read-only command; the agent (LLM) is called only for the judgment step. Each of the eight agent files ends with a bilingual block `<!-- mech-scripts:start -->` ... `<!-- mech-scripts:end -->` (PL/EN: which command first, what the agent still decides); the "Level and role" section and the no-invention rule are unchanged.
Interface as 21.1: `--root DIR`, `--json` -> one object `{"ok","code","message","data"}`; exit 0 ok | 1 refused or finding (OVER budget, missing changelog entry, CI gap, locale issue, licence/inventory violation, version reuse) | 2 bad argument or data | 3 data missing -> `data.questions` = [{section, check, question, why}] (sections of 21.9) - ask the producer via `tools/ask.py`, never guess. Stdlib only; never writes a file.

| Agent | Run first (existing scripts reused) | New `agent_mech.py` command | Stays with the agent |
|---|---|---|---|
| release-manager | `tools/build_release.py --verify`, `tools/gate_precheck.py phase release`, `.claude/scripts/bug-stats.sh` | `release-version [--bump] [--build N]` (Config/DefaultGame.ini `ProjectVersion`, else `VERSION`; a released version is refused), `release-changelog --version V`, `release-checklist --version V [--launch D --cert-days N]` (pipeline, release-day list, latest first submission = launch - 2 x cert lead time), `release-rollback --version V` (hotfix steps, rollback target = release before V in CHANGELOG.md) | change class, wording, go/no-go, cert items, rollback plan text |
| qa-lead | `.claude/scripts/story-facts.sh`, `bug-stats.sh`, `flaky-stats.sh` | `qa-gate [--type T] [--smoke]`: `qa.level` (else `modes.rigor`) and `testing.strict.<type>` (project.local.yaml, project.yaml, legacy bool, default map; `--smoke`: unset config = BLOCKING) -> required yes/no/advisory and WAIVED/ADVISORY/BLOCKING per type | story type, severity, testability, sign-off, verdicts |
| qa-tester | `.claude/scripts/test-run.sh`, `test-scaffold.sh`, `flaky-stats.sh`, `bug-stats.sh` | `bug-next-id`, `regression-checklist --bug BUG-NNNN` (label "Regression: [BUG-ID] - [system] - [date]" + item skeleton) | test case content, edge cases, downstream systems, report text |
| devops-engineer | `tools/toolchain.py require` | `ci-check` (local tests: test command and test files, no GitHub workflow, `ci.yml` unused; `commands.build`/`commands.test`) | failure diagnosis, fix and trade-off, branching |
| localization-lead | - | `loc-extract [--src]` (LOCTEXT/NSLOCTEXT, key conflicts, `FText::FromString`/`AsCultureInvariant` literals), `loc-check --dir D --base L` (JSON and .po tables: missing, extra, empty, value = key, dot-notation keys, ICU plural without `other`) | fallback chains, translator context, cultural review, fixes |
| performance-analyst | - | `perf-compare --metrics F [--previous F]` (fps, frame_ms, draw_calls, memory_mb vs `performance.*`; unset budget = NOT_ASSESSED, exit 3; `performance.enforce` reported, not applied) | capture choice, causes, recommendations, owners |
| security-engineer | `tools/third_party_check.py` (unchanged) | `third-party` (same check, JSON envelope) | severity, audit, remediation |
| producer | `.claude/scripts/project-state.sh`, `story-status.sh`, `content-count.sh`, `plan-math.sh`, `bug-stats.sh`, `tools/team.py status` | none (`route --agent producer` lists them) | scope, priorities, risks, options, verdicts |

`route --agent A` prints the list for any of the eight. Not scripted (needs the engine, a store or judgment): taking a profile capture (Unreal Insights), UE `GatherText` extraction, certification and store checks, git tags (the kit has no git dependency), severity and every verdict. `team-init.py` ships `tools/agent_mech.py` and its `permissions.allow` rules; tests: `tools/test_agent_mech.py` (also in CI).

## 24. local bridge bridge: `tools/wgl.py` (v1.3.0 draft)
Optional bridge to a local local bridge install (playtest bot and static scans). Location: `--wgl DIR`, else env `WGL_HOME`, else `` (local bridge 1.6.0). Interface as 21.1 (`--root`, `--json` -> `{ok, code, message, data}`; exit 0 ok | 1 refused or finding | 2 bad argument | 3 not ready with `data.questions`: local bridge missing, bridge not running, input missing). Built on the `step.py` helpers; stdlib only.

| Command | local bridge module (always with `--jsonl` where the module has it; WZORCE/CHECKLISTA print JSONL themselves) |
|---|---|
| `doctor` | `silnik/wgl_doctor.py --json`; `data.token_present` says whether `WGL_BOT_TOKEN` exists - its value is never printed or stored (secret-like keys and `-WGLBotToken=` values are redacted) |
| `wzorce`, `checklista` | `Tools/WZORCE.py`, `Tools/CHECKLISTA.py` with `--na-sucho` (read-only, nothing written into local bridge) |
| `pulapki`, `npc-braki`, `keep` | `silnik/pulapki_lite.py`, `silnik/npc_braki_lite.py`, `silnik/keep_pro.py --scan-invent` (static) |
| `playtest [--checklista F] [--dry]` | `WGL_Modules/Gracz_bot` (`python -m wgl_gracz.cli --jsonl ... graj --bez-bazy`) against a game ALREADY running with `-WGLBot` (bridge 127.0.0.1, port from `bot_port` of `WGLVP_Config.json`, default 37771); bridge down = exit 3; `--dry` probes and prints the command only |
| `scenario --file F` | `silnik/scenariusze.py` through the running bridge (exit 3 when it is down) |
| `bugs`, `flaky`, `load` | `silnik/baza_bledow_cli.py stan`, `silnik/aaaa_telemetria.py`, `silnik/wgl_load.py` (prints its budgets; advisory, NOT_ASSESSED when it prints none) |
| `gauntlet --emit` | `silnik/gauntlet_bridge.py --dry`: generates the RunUAT/Gauntlet scripts, never runs them |

Rules: no `--uruchom*`, `--uruchom-gre` or `--pozwol-uruchomic` is ever passed (refused before the call); paths on drive E: or naming the forbidden project are refused (exit 1 `forbidden_path`); excluded local bridge parts: the WGLVirtualPlayerProteusz player, `auto_naprawa`, `informator`, `porzadkowanie`. The WGLVP panel is a GUI for manual use only; the wrapper uses its engine modules. Reports: `production/qa/wgl/<kind>-<stamp>.json` (bugs also `.md`), never overwritten. Bugs are a report for qa-lead and are never written to `production/qa/bugs/`.
Gate policy (`data.gate_policy`, from the `.uproject` `EngineAssociation`, else `engine.version`): 5.7.x = `blocking-eligible` - playtest results may feed the blocking polish/release gates through the existing smoke/playtest records; 5.8.x = `advisory`. `gate_precheck.py` phases production, polish and release carry an advisory `wgl-report` row (INFO); it is FAIL only in polish when the newest pulapki report has a top-severity item (severity S1/critical). `pulapki_lite.py` items carry no severity (`unrated`), so they never block. Agents and skills with a local bridge note: see CHANGELOG. Tests: `tools/test_wgl.py` (fake local bridge tree).

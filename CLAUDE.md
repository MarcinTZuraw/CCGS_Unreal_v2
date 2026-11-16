# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through 39 coordinated Claude Code subagents.
Each agent owns a specific domain, enforcing separation of concerns and quality.

## Technology Stack

- **Engine**: [CHOOSE: Godot 4 / Unity / Unreal Engine 5]
- **Language**: [CHOOSE: GDScript / C# / C++ / Blueprint]
- **Version Control**: Git, local only (no remote, no push, no GitHub, no cloud - owner decision), trunk-based; tests run locally (`docs/standards/local-only-vcs.md`)
- **Build System**: [SPECIFY after choosing engine]
- **Asset Pipeline**: [SPECIFY after choosing engine]

> **Note**: This is the Unreal-only variant (CCGS_Unreal): Godot and Unity agents are in
> _wylaczone_agenci/. See README_WARIANT.md.

## Project Structure

@.claude/docs/directory-structure.md

## Engine Version Reference

<!-- ENGINE-REFERENCE-IMPORT: the line below is engine-specific. /setup-engine
     rewrites it to @docs/engine-reference/<engine>/VERSION.md for the chosen
     engine, so a Unity or Unreal project stops loading the Godot reference every
     session. It is set to Unreal in this variant; skills that
     need the pinned version read docs/engine-reference/<engine>/VERSION.md on
     demand regardless of this import. -->
@docs/engine-reference/unreal/VERSION.md


## Technical Preferences

`project.yaml` at the repo root is the primary config store — engine, specialists,
naming, platform, performance, modes. Skills resolve it via `resolve_config`
(see `.claude/docs/config-resolution.md`).

`.claude/docs/technical-preferences.md` is the **legacy fallback**, read on demand
when a key is absent from `project.yaml`. It is no longer imported here: before
`/setup-engine` runs it is almost entirely `[TO BE CONFIGURED]` placeholders, and
after it runs `project.yaml` holds the real values.

## Coordination Rules

@.claude/docs/coordination-rules.md

## Collaboration Protocol

**User-driven collaboration, not autonomous execution.**
Every task follows: **Question -> Options -> Decision -> Draft -> Approval**

- Agents MUST ask "May I write this to [filepath]?" before using Write/Edit tools
  (exempt: `active.md` appends, agent memory, team-system files under
  `production/{team,journal,handoffs,reviews,gaps,memory,locks}/` written through `tools/team.py`/`tools/locks.py`,
  a subagent's new file at the path its orchestrating skill named; see `.claude/rules/agent-memory.md`
  and `.claude/rules/team-protocol.md`)
- Agents MUST show drafts or summaries before requesting approval
- Multi-file changes require explicit approval for the full changeset
- No commits without user instruction
- A skipped or dismissed question is not an answer: act on nothing, re-ask in
  plain text and wait
- Started outside this file's folder? Warn first: hooks, deny rules and the
  ask-first mode load only when Claude Code starts here

See `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md` for full protocol and examples.

> **First session?** If the project has no engine configured and no game concept,
> run `/start` to begin the guided onboarding flow.

## Coding Standards

@.claude/docs/coding-standards.md

## Context Management

Read `.claude/docs/context-management.md` on demand — it is a reference, not
session context. Two of its conventions are load-bearing and cited by name
elsewhere in the repo, so they are restated here rather than lost:

- **`production/session-state/active.md` is the session checkpoint.** The file is
  the memory, not the conversation. Read it first after any compaction, crash, or
  `/clear`.
- **Helpers in `.claude/scripts/` emit observations, never verdicts.** A script
  that scores or judges will eventually contradict a mode or override it cannot
  see. (Cited by `artifact-check.sh` and `adr-dep-graph.sh`.)

<!-- team-system -->
## Team System (work journal, file locks, handoffs, supervision)

Every agent has a workspace `production/team/<agent>/` (role, authority, reports-to, inbox/outbox, notes).
**Start each session with `/day-start`, end with `/day-end`.** Lock files before editing
(`python tools/locks.py acquire <path> --owner <agent> --task <id>`), hand over with `/handoff`, get reviewed with
`/peer-review`, log missing data with `/gap-fill`, see `/team-status` and `/lock-status`.
Rules: `.claude/rules/team-protocol.md`. Spec: `docs/TEAM-SYSTEM-SPEC.md`. User doc: `docs/TEAM-SYSTEM.md`.
Asset work (model, texture, animation, audio, music, VFX, UI art, video) needs a program the producer hooked up and logged into: run `python tools/toolchain.py require --agent <you> --category <c>` first; exit 3 = do not start, log a gap and ask the producer (`/toolchain-setup`). Rule: `.claude/rules/toolchain-protocol.md`.
Small steps with a 2-attempt limit: `python tools/step.py begin|attempt|fail|ok ...`; 2 failures = STOP (`production/STOP` + gap), the producer resumes with `step.py resume`. Gate evidence without the model: `python tools/gate_precheck.py phase <phase> --json` (draft v1.3.0, spec section 21).
**Before any task:** `python tools/step.py status --strict`, `python tools/step.py validate`, `python tools/gate_precheck.py step --agent <you>`; any non-zero exit = stop, report what is missing, log a gap. `step.py ok` needs proof (`--files`, `--evidence` or `--verify "<cmd>"`). Handoffs are task cards (`docs/TASK-CARD.md`).
**Questions, not guesses / Pytania zamiast zgadywania:** missing or unclear data = one specific question to the producer via `python tools/ask.py find|ask` (register `production/questions/<section>.md`; reuse an existing answer).
**No invention / Zakaz wymyślania:** create only what the task card and existing design docs/assets define; never invent roles, mechanics, content or assets or bring them from outside the project - log a gap and escalate; refuse a card whose output is outside the project. / Twórz tylko to, co określa karta zadania i istniejące dokumenty/zasoby projektu; brak = luka i eskalacja, nigdy zmyślanie.
Writes under `production/{team,journal,handoffs,reviews,gaps,memory,locks}/` made through these tools need no separate approval prompt.

# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through 39 coordinated Claude Code subagents
(**CCGS_Unreal_v2**). Each agent owns a specific domain, enforcing separation of concerns and quality.

## Technology Stack

- **Engine**: Unreal Engine 5, two fully supported lines: **UE 5.7.4** and **UE 5.8.4** (owner decision 2026-11-16). The project picks one with `engine.version` in `project.yaml` ("5.7" or "5.8"); details in `docs/engine-reference/unreal/VERSION.md` and `ENGINE-COMPATIBILITY.md`. Engine install paths are not stored in the repo (`UE_ROOT`, `UE_ROOT_5_7`/`UE_ROOT_5_8` or `engine.path_5_7`/`engine.path_5_8` in `project.local.yaml`; check with `python tools/ue_engine_path.py`). Allowlist currency: `python tools/ccgs_currency.py` (`docs/CCGS-CURRENCY.md`). Studio START waits for `technical-director` web research and `python tools/td_launch.py`. Host overload guard: `python tools/ccgs_load.py` (`docs/CCGS-LOAD.md`); extra agent steps wait, Unreal Editor is not killed. Local WGL training DB (Oko, licences, naming): `python tools/wgl_bridge.py sync` then query (`docs/WGL-BRIDGE.md`); bind `WGL_SZKOLENIE` or `wgl.szkolenie` in `project.local.yaml`; snapshot only the allowlisted overlap into `production/wgl-sync/`; do not copy the WGL tree.
- **Language**: C++ + Blueprints (boundary: skill `ue-bp-cpp-boundary`)
- **Version Control**: Git, trunk-based. The owner may publish this kit to GitHub (`docs/GITHUB-PUBLISH.md`). Agents do not add a remote, push, or commit unless asked. Tests run locally (`docs/standards/local-only-vcs.md`). Kit edits only in this `CCGS_Unreal_v2` folder; do not copy the kit to other drives.
- **Build System**: UBT / Live Coding; packaging via `ue-build-package` (RunUAT BuildCookRun; packaging and cook-iteration references inside it)
- **Asset Pipeline**: SourceArt / KEEP first (do not invent uassets); Blender/FBX → Content; textures/audio per project standards

> **Note**: This is the Unreal-only variant (CCGS_Unreal). It runs on Unreal Engine 5.7.4 and 5.8.4.
> See README_WARIANT.md and `README_UNREAL_EDITION.md`.
> UE specialists: `unreal-specialist`, `ue-blueprint-specialist`, `ue-gas-specialist`,
> `ue-replication-specialist`, `ue-umg-specialist`. Knowledge skills: `docs/UE_SKILLS_IMPORTED.md`.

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


## Security (hard rules)

- Hook `.claude/hooks/guard-paths.py` blocks destructive commands (`rm -r/-f`, `del`, `Remove-Item`, `rd/rmdir`, `robocopy /MIR`, `Clear-RecycleBin`, `git clean`, `git branch -D`, `git checkout -- .`, `git restore .`, `git reset --hard`). Blocks go to `production/session-state/security.log`.
- Instead of deleting: `/safe-delete` (moves into `_DO_USUNIECIA/`). The Recycle Bin and permanent deletion are done only by the user.
- Do not extend `permissions.allow` with broad patterns such as `Bash(git *)`; only `git status/diff/log/show` is allowed. Do not edit `.claude/security/protected-paths.txt` (optional list of protected locations; empty by default) or `deny` rules without a user instruction.

## Standardy PRO

Definitions of "done", performance budgets, CI, third-party licenses, handling of missing data, and onboarding: `docs/standards/` (summary: `.claude/rules/pro-standards.md`). Unreal audit: `docs/UE_SKILLS_IMPORTED.md` + `README_UNREAL_EDITION.md`.

## Asset tools

Registry: `production/toolchain.json` (SPEC v1.2 §17; CLI `python tools/toolchain.py`, codes 0/1/2, **3 = not ready**). Rule: `.claude/rules/toolchain-protocol.md` — an agent without status `ready` (program hooked up + login confirmed by the producer) **does not start the work**, logs a gap (`gap add`), writes to the producer, and does not bypass the block. A paid or free program does not block (payment reminder only). Passwords and tokens never go into the repo. Producer: `/toolchain-setup`; view: `/toolchain-check`. Description: `docs/TOOLCHAIN.md`.

## Language

Conversation with the owner stays Polish. CCGS itself is English only: documents, prompts, skills, agent text, and the skill index. Do not keep a Polish copy beside the English one. Code identifiers, file names, and technical comments are English. File names are ASCII (`.claude/rules/polish.md`).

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
**Start each session with `/day-start`, end with `/day-end`.** `/day-start` reads `production/memory/briefing/<agent>.md` (personal, team, project). Lock files before editing
(`python tools/locks.py acquire <path> --owner <agent> --task <id>`), hand over with `/handoff`, get reviewed with
`/peer-review`, log missing data with `/gap-fill`, see `/team-status` and `/lock-status`.
Rules: `.claude/rules/team-protocol.md`. Spec: `docs/TEAM-SYSTEM-SPEC.md`. User doc: `docs/TEAM-SYSTEM.md`.
Asset work (model, texture, animation, audio, music, VFX, UI art, video) needs a program the producer hooked up and logged into: run `python tools/toolchain.py require --agent <you> --category <c>` first; exit 3 = do not start, log a gap and ask the producer (`/toolchain-setup`). Rule: `.claude/rules/toolchain-protocol.md`.
Small steps with a 2-attempt limit: `python tools/step.py begin|attempt|fail|ok ...`; 2 failures = STOP (`production/STOP` + gap), the producer resumes with `step.py resume`. Gate evidence without the model: `python tools/gate_precheck.py phase <phase> --json` (draft v1.3.0, spec section 21).
**Before any task:** `python tools/step.py status --strict`, `python tools/step.py validate`, `python tools/gate_precheck.py step --agent <you>`; any non-zero exit = stop, report what is missing, log a gap. `step.py ok` needs proof (`--files`, `--evidence` or `--verify "<cmd>"`). Handoffs are task cards (`docs/TASK-CARD.md`).
**Questions, not guesses:** missing or unclear data = one specific question to the producer via `python tools/ask.py find|ask` (register `production/questions/<section>.md`; reuse an existing answer).
**No invention:** create only what the task card and existing design docs/assets define; never invent roles, mechanics, content or assets or bring them from outside the project - log a gap and escalate; refuse a card whose output is outside the project.
C++ agents do not edit `design/narrative/`. `ai-programmer` does not edit audio paths without a grant from `audio-director` (`python tools/team.py boundary`). `technical-director` reads the effect on the whole project: `python tools/team.py boundary impacts`.
Approved facts live in `PROJECT_TRUTH.md` (`python tools/team.py truth check`). Fill a gap only with `--source`. UnrealClaude source is on disk in `Plugins/UnrealClaude` (1.5.1, pin `Plugins/unrealclaude-pin.json`, restored 2026-11-17, not yet tracked by git, no binaries); its `.uplugin` says EngineVersion 5.7.0 and that is not the project pin; bridge dependencies: `python tools/install_unrealclaude.py`. On UE 5.8.4 the official Unreal MCP plugin is an alternative (`ue-unreal-mcp`). Five Agent Skill packages load when the task matches (`docs/AGENT-SKILLS.md`); they do not add project facts.
Writes under `production/{team,journal,handoffs,reviews,gaps,memory,locks}/` made through these tools need no separate approval prompt.

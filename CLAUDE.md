# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through coordinated Claude Code subagents
(**CCGS_Unreal_v2** overlay on upstream 1.1.3). Each agent owns a domain.

## Technology Stack

- **Engine**: Unreal Engine **5.8** (pinned — Unreal edition)
- **Language**: C++ + Blueprints (granica: skill `ue-bp-cpp-boundary`)
- **Version Control**: Git with trunk-based development
- **Build System**: UBT / Live Coding; packaging via `ue-packaging` (RunUAT BuildCookRun)
- **Asset Pipeline**: SourceArt / KEEP first (nie wymyślaj uassetów); Blender/FBX → Content; tekstury/audio wg standardów projektu

> **Note**: Edycja Unreal. Specjaliści: `unreal-specialist`, `ue-blueprint-specialist`,
> `ue-gas-specialist`, `ue-replication-specialist`, `ue-umg-specialist`. Agenci Godot
> w `_wylaczone_agenci/agents_godot/`. Skille wiedzy: `docs/UE_SKILLS_IMPORTED.md`.
> Zobacz `README_UNREAL_EDITION.md`.

## Project Structure

@.claude/docs/directory-structure.md

## Engine Version Reference

<!-- ENGINE-REFERENCE-IMPORT: the line below is engine-specific. /setup-engine
     keeps it on @docs/engine-reference/godot/VERSION.md; skills that
     need the pinned version read docs/engine-reference/<engine>/VERSION.md on
     demand regardless of this import. -->
@docs/engine-reference/unreal/VERSION.md


## Bezpieczeństwo (twarde reguły)

- Hook `.claude/hooks/guard-paths.py` blokuje polecenia kasujące (`rm -r/-f`, `del`, `Remove-Item`, `rd/rmdir`, `robocopy /MIR`, `Clear-RecycleBin`, `git clean`, `git branch -D`, `git checkout -- .`, `git restore .`, `git reset --hard`). Blokady → `production/session-state/security.log`.
- Zamiast kasować: `/safe-delete` (przenosi do `_DO_USUNIECIA/`). Kosz i trwałe usunięcie wykonuje wyłącznie użytkownik.
- Nie rozszerzaj `permissions.allow` o szerokie wzorce typu `Bash(git *)`; dozwolone jest tylko `git status/diff/log/show`. Nie edytuj `.claude/security/protected-paths.txt` (opcjonalna lista chronionych lokalizacji; domyślnie pusta) ani reguł `deny` bez polecenia użytkownika.

## Standardy PRO

Definicje „done”, budżety wydajności, CI, licencje zewnętrzne, kierowanie braków danych i onboarding: `docs/standards/` (skrót: `.claude/rules/pro-standards.md`). Audyt Unreal: `docs/UE_SKILLS_IMPORTED.md` + `README_UNREAL_EDITION.md`.

## Narzędzia do zasobów

Rejestr: `production/toolchain.json` (SPEC v1.2 §17; CLI `python tools/toolchain.py`, kody 0/1/2, **3 = niegotowe**). Reguła: `.claude/rules/toolchain-protocol.md` — agent bez statusu `ready` (program podpięty + logowanie potwierdzone przez producenta) **nie podejmuje pracy**, zapisuje lukę (`gap add`), pisze do producenta i nie obchodzi blokady. Płatny/darmowy program nie blokuje (tylko przypomnienie o płatności). Hasła i tokeny nigdy nie trafiają do repo. Producent: `/toolchain-setup`; podgląd: `/toolchain-check`. Opis: `docs/TOOLCHAIN.md`.

## Język

Rozmowa po polsku; kod, identyfikatory i komentarze techniczne po angielsku; nazwy plików ASCII (`.claude/rules/polish.md`).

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
  (exempt: `active.md` appends, agent memory, a subagent's new file at the path
  its orchestrating skill named; see `.claude/rules/agent-memory.md`)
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
C++ agents do not edit `design/narrative/`. `ai-programmer` does not edit audio paths without a grant from `audio-director` (`python tools/team.py boundary`). `technical-director` reads the effect on the whole project: `python tools/team.py boundary impacts`.
Approved facts live in `PROJECT_TRUTH.md` (`python tools/team.py truth check`). WuGieL reports to the directorate, not to programmers. Fill a gap only with `--source`. UnrealClaude source is vendored for the editor bridge; its `.uplugin` says EngineVersion 5.7.0 and that is not the project pin. Bridge dependencies: `python tools/install_unrealclaude.py`. Seven Agent Skill packages load when the task matches (`docs/AGENT-SKILLS.md`); they do not add project facts.
Writes under `production/{team,journal,handoffs,reviews,gaps,memory,locks}/` made through these tools need no separate approval prompt.

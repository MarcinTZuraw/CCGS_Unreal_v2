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

# Toolchain Protocol (mandatory)

Spec: `docs/TEAM-SYSTEM-SPEC.md` section 17. User doc: `docs/TEAM-SYSTEM.md`, section "Hooking programs up to assets".
Registry: `production/toolchain.json`. Helper: `python tools/toolchain.py` (exit codes: 0 ready, 1 validate errors, 2 usage, 3 not ready).

## Producer's standing order
> Godot is easier and simpler than UE, but both programs require the same standards. If data is missing, the program is to direct the producer to carry out steps, for example in Blender or other programs, that the producer did not settle at once (did not hook programs up to creating game elements). Each of the two programs must call on the producer for hook-ups of agents to the right programs for creating game assets. Choosing a paid or a free program is not an obstacle or a limit for agents; an agent may at most remind about payments in that program. An agent requires being logged in to the right program in order to use it; otherwise it will not start the work and will not complete the task.

## Before any task that needs an asset
Asset categories: `modeling`, `texturing`, `animation`, `audio`, `music`, `vfx`, `ui-art`, `concept-art`, `video`, `version-control`, `other`.
Before starting a task that creates or changes such an asset (3D model, texture, animation, sound effect, music, VFX, UI art, concept art, trailer/video, ...):

1. Run `python tools/toolchain.py require --agent <you> --category <category>`.
2. Exit code **0**: the producer attached a program for you and confirmed the login. Proceed. If the program is paid/subscription the output carries a payment *reminder* - mention it to the producer at most once; it never blocks work.
3. Exit code **3** (no entry, unassigned, declined, you are not in `owner_agents`, or login not confirmed): **do NOT start the work.**
   - Run `python tools/toolchain.py require --agent <you> --category <category> --notify` - this logs a GAP through `team.py gap add` (deduplicated) and puts a message in the producer's inbox. Manual equivalent: `python tools/team.py gap add --level project --owner producer --by <you> --title "Missing program hook-up: <category>" --need "..."` plus `python tools/team.py msg --from <you> --to producer --subject ... --body ...`.
   - Ask the producer (in your reply) to hook up the program and log in: `/toolchain-setup`. Name the exact category and what the output asked for.
   - Do not work around it: no placeholder, no substitute generation with another tool, no hand-built stand-in, no editing `toolchain.json` yourself, no marking `login_confirmed`. Report the task as `BLOCKED` (journal: `team.py journal <you> "blocked: <category> toolchain" --kind blocker`).
4. Passwords, tokens and licence keys are never written to the repository, the registry, a message or chat. Only the producer sets `login_confirmed` (`login-confirm`), after logging in himself.

## Related skills
- `/gap-fill` - treats a missing toolchain entry as a gap at project level; fill it by asking the producer, never by guessing a program.
- `/handoff` - a handoff that needs an asset category lists the category and the `require` result in its Context section; the receiver re-runs `require` before accepting.
- `/day-start` - runs `python tools/toolchain.py report` and shows missing hook-ups (the SessionStart hook also prints a one-line count).
- `/team-status` - shows the same report in the dashboard.
- `/toolchain-setup` (producer: guided setup, one category after another), `/toolchain-check` (quick report).

## Engine neutrality
Godot and Unreal use the identical registry format and the identical protocol. Unreal projects tend to need more categories to be ready (DCC + FBX/glTF export, texturing, Quixel/Fab content), Godot fewer; the standard is the same. Engine-specific hints live in the skill examples, not in the format.

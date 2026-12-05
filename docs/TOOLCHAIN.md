# Asset tool registry (SPEC v1.2, §17)

The same format and the same exit codes in the Godot and Unreal variants. Full specification: `docs/TEAM-SYSTEM-SPEC.md` §17–18. Rule for agents: `.claude/rules/toolchain-protocol.md`.

## Why
An agent that creates assets (models, textures, animations, sound, music, VFX, UI, concept art, video) works only through a program that **the producer (you) hooked up and in which you confirmed login**. A missing hookup is not guessed: the agent logs a gap, writes to the producer, and does not start the work. A paid or a free program does not matter (the agent may at most remind about payment).

## Quick start (producer)
1. `/toolchain-setup` — the skill walks the categories, asks for a program, saves the choice, and asks you to log in to the program (you never save passwords anywhere).
2. By hand: `python tools/toolchain.py init` → `assign --category modeling --program Blender --license free --agents technical-artist` → log in to the program → `login-confirm --id modeling`.
3. View: `/toolchain-check` or `python tools/toolchain.py report`.
Examples for Godot: 3D modeling — Blender, glTF 2.0 export (`.glb`/`.gltf`); 2D art — Krita/GIMP; pixel art — Aseprite; sound — Audacity/Reaper. These are examples only; you choose.

## Format `production/toolchain.json`
`{ "version": 1, "spec": "1.2", "note": "...", "entries": [ ... ] }`. Entry fields: `id` (`^[a-z0-9][a-z0-9-]{0,63}$`, unique), `category` (modeling, texturing, animation, audio, music, vfx, ui-art, concept-art, video, version-control, other), `program`, `license` (free|paid|subscription|unknown), `status` (unassigned|assigned|login-required|ready|declined-by-producer), `login_confirmed` (bool, set only by the producer), `owner_agents` (agent names or `"*"`), `path_or_launcher`, `notes`, `last_checked`.
Rules: `ready` requires `login_confirmed=true` and non-empty `owner_agents`; `login_confirmed=true` only when `ready`; keys that look like secrets (pass, secret, token, haslo with either form of the letter l, ...) are an error.

## Commands and exit codes
`init | status | list | assign | login-confirm | login-reset | decline | require --agent A --category C [--notify] | report [--strict] | brief | validate`.
Codes: **0** ready/ok, **1** `validate` errors, **2** usage/permissions/IO, **3** not ready (`require`; `report --strict`). `assign/login-confirm/login-reset/decline` are producer-only (`--by` or `CCGS_AGENT`, default `producer`). Writes use the same lock as `team.py` (`*.lck`) and an atomic file replace (`*.tmp`) — both are in `.gitignore`.

## Links
- `production/team/hierarchy.json`: optional `tools: [categories]` per agent; `team.py validate` checks the category list.
- `team.py status` and the startup hook `team-start.sh` show the count of unhooked categories (quiet at 0).
- `/day-start`, `/team-status`, `/gap-fill`, `/handoff` mention the registry.
- Tests: `python tools/test_toolchain.py`.

---
name: toolchain-setup
description: "Producer-guided hook-up of programs for asset creation — choose a program per category, assign agents, confirm login — registry production/toolchain.json (SPEC v1.2 §17)."
argument-hint: "[setup | check | category:<name>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, AskUserQuestion, Bash(python tools/toolchain.py *), Bash(python3 tools/toolchain.py *), Bash(py tools/toolchain.py *), Bash(python tools/team.py *), Bash(python3 tools/team.py *), Bash(py tools/team.py *)
model: sonnet
---

# Toolchain Setup

Guides the **producer** (the user) through hooking up programs used to create game assets and through confirming the login in each. Registry: `production/toolchain.json`. Protocol: `.claude/rules/toolchain-protocol.md`. Format: `docs/TEAM-SYSTEM-SPEC.md` §17.

Modes: `setup` (default, every unresolved category), `check` (same as `/toolchain-check`, read-only), `category:<name>` (one category).

## Steps
1. `python tools/toolchain.py init` (never overwrites), then `python tools/toolchain.py report`. Show what is unresolved: unassigned categories, programs awaiting login, agents blocked (from `hierarchy.json` `tools`).
2. For each unresolved category ask **one question at a time** (`AskUserQuestion`): which program, or "none for now" (→ `decline`). Offer examples for the Godot variant (the producer decides; free or paid does not matter):
   - modeling (3D): **Blender** → export **glTF 2.0** (`.glb`/`.gltf`), the format the Godot docs recommend
   - texturing / ui-art (2D): **Krita**, GIMP, Inkscape (SVG). concept-art is already free Blender 5.2. OpenRouter is not a kit program; do not offer it.
   - animation: Blender (armature/NLA → glTF), **Aseprite** (pixel-art sprite sheets)
   - audio: **Audacity**, **Reaper** (SFX, mixing; export WAV/OGG)
   - music: Reaper, LMMS, tracker of choice
   - vfx: Blender, Godot's own particle/shader editors
   - video (trailers, capture): OBS Studio, Kdenlive
   - version-control: Git (+ Git LFS for binary assets)
   - Godot export templates are not a creation program; they belong to `godot-build-export-engineer` (`/gd-export-pipeline` knowledge), not to this registry.
3. Record the answer (the skill acts on behalf of the producer; pass `--by producer`):
   `python tools/toolchain.py assign --category <C> --program "<Program>" --license free|paid|subscription --agents a,b --path "<install path or launcher>" --by producer`
   Agents default to those whose `tools` list contains the category (`hierarchy.json`); use `--agents "*"` for everyone. For a paid/subscription program remind the producer about the payment in one sentence — never block on it.
4. Ask the producer to **log in** to the program themselves (never ask for or record a password/token/key). Only after the producer says explicitly that the login works:
   `python tools/toolchain.py login-confirm --id <id> --by producer`. If the login expired: `login-reset --id <id> --by producer`.
5. Conscious "no program": `python tools/toolchain.py decline --category <C> --reason "<why>" --by producer`.
6. Finish with `python tools/toolchain.py validate` and `python tools/toolchain.py report`; journal the decision: `python tools/team.py journal producer "Toolchain: <summary>" --kind decision`.

## Rules
- Never write `production/toolchain.json` by hand; only through `tools/toolchain.py`.
- Never store secrets (password, token, API key) anywhere; only `login_confirmed` is kept.
- Never confirm a login on the producer's behalf without their explicit "yes" in this conversation.
- Do not choose programs for the producer; propose, then record their choice.

## Result
`COMPLETE` when every category is `ready` or `declined-by-producer`; `PARTIAL` when some stay open (list them); `BLOCKED` when the registry cannot be read or written.

## Next step
`/toolchain-check` for a quick read-only report, `/team-status` for the whole team.

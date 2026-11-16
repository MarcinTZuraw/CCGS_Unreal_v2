---
name: toolchain-setup
description: "Producer-guided setup of programs hooked to asset creation (modeling, texturing, audio, VFX...): asks which program, free or paid, which agents, login confirmation; modes setup and check. MUST use when the toolchain must be installed or configured."
owners: [devops-engineer, tools-programmer]
argument-hint: "[setup | check | category:<name>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python tools/toolchain.py *), Bash(python tools/team.py *), Bash(python3 tools/toolchain.py *), Bash(python3 tools/team.py *), Bash(py tools/toolchain.py *), Bash(py tools/team.py *)
model: sonnet
---

# Toolchain Setup

Fulfils the producer's standing order (`.claude/rules/toolchain-protocol.md`): every agent that makes game assets works only through a program the producer hooked up and logged into. Registry: `production/toolchain.json`; tool: `python tools/toolchain.py`. Same format and steps for Unreal and Godot.
Modes: `setup` (default, interactive), `check` (read-only quick report, same as `/toolchain-check`), `category:<name>` (one category only).

## Steps
1. `python tools/toolchain.py init` (no-op when the file exists), then `python tools/toolchain.py status` and `python tools/toolchain.py report`. In `check` mode stop here and print the report: unassigned categories, categories waiting for login, blocked agents; result `COMPLETE`.
2. Go through the categories one after another (`modeling`, `texturing`, `animation`, `audio`, `music`, `vfx`, `ui-art`, `concept-art`, `video`, `version-control`, `other`), skipping `ready` ones. For each one ask the producer, one question at a time:
   a. **Which program?** Free or paid does not matter and never blocks the choice. Offer examples, not mandates: modeling Blender/Maya/3ds Max/ZBrush; texturing Substance Painter/Krita/GIMP/Photoshop; animation Blender/Maya/Cascadeur; audio Audacity/Reaper/Audition; music FL Studio/Reaper/LMMS; vfx Blender/Houdini/engine editor; ui-art Krita/Figma/Photoshop/Inkscape; concept-art Krita/Photoshop/Procreate; video DaVinci Resolve/Blender VSE/OBS; version-control Git/Perforce/Plastic.
      Already assigned in this kit (2026-11-15, `production/toolchain.json`): `modeling` and `concept-art` = Blender 5.2 (login not confirmed). OpenRouter is not a kit program; do not offer it.
   b. **License:** `free`, `paid`, `subscription`, `unknown`. If paid or subscription, add one reminder sentence about the licence/payment in that program - a reminder only, never a reason to stop or to push for a free alternative.
   c. **Which agents use it?** Suggest from `production/team/hierarchy.json` (`tools` field of each agent), e.g. modeling -> `technical-artist`, `art-director`; audio -> `sound-designer`, `audio-director`; ui-art -> `ux-designer`, `ui-programmer`. `*` means every agent.
   d. **Launcher/path (optional)** and notes (no passwords, tokens or licence keys - refuse to record them).
   e. Record (producer's decision, so `--by producer`): `python tools/toolchain.py assign --category <c> --program "<P>" --license <l> --agents a,b --path "<path>" --notes "<n>" --by producer`.
   f. **Ask the producer to log in** to the program on this machine and to tell you when done. Only after the producer says yes: `python tools/toolchain.py login-confirm --id <id> --by producer`. Never confirm on your own and never ask for the password.
   g. If the producer does not want a program for the category: `python tools/toolchain.py decline --category <c> --reason "<why>" --by producer`. Agents then stay blocked for that category (`require` exits 3) - say so; assets must then arrive from outside.
3. **Missing data -> guided steps.** When the producer does not know the program, the install path, an export format or a setting, do not guess and do not skip: give a short numbered procedure to do in the program itself (see examples), then ask for the result. Example for Blender: 1) install from the vendor site, start it once; 2) Edit > Preferences > Add-ons: enable the glTF 2.0 exporter (and the FBX exporter for Unreal); 3) File > Export a test cube; 4) tell me the install path or the launcher you use. Log what is still unknown as a gap: `python tools/team.py gap add --level project --owner producer --by ME --title "Toolchain: <category> undecided" --need "<exact question>"`.
4. Finish: `python tools/toolchain.py validate`, then `python tools/toolchain.py report`; journal: `python tools/team.py journal producer "toolchain-setup: <n> categories ready" --kind decision`.

## Engine examples (hints only; the format and the standard are identical)
- **Unreal:** more demanding - a DCC (Blender/Maya) with FBX or glTF export to `Content/`, Substance Painter for PBR sets, Quixel Bridge/Fab for scanned content (Epic account login), Reaper/Audacity -> WAV for MetaSounds/Sound Cues, Niagara for VFX in-editor (`vfx` entry may be the engine editor itself).
- **Godot:** lighter - Blender with glTF 2.0 (`.glb`) export, Krita/GIMP for textures, Audacity/Reaper -> WAV/OGG, Godot's own particles for VFX. Same registry, same `require`.

## Rules
- Free vs. paid is never an obstacle and never a reason to refuse or to downgrade a choice; only remind.
- No passwords, tokens or keys anywhere (registry, chat, journal). Only the boolean `login_confirmed`, set by the producer through `login-confirm`.
- An agent without a ready, login-confirmed entry does not start asset work (`require` exit 3); this skill is how the producer unblocks it.
- A tool that could not be run -> `NOT ASSESSED`, not a pass.

## Result
`COMPLETE` when every category is ready or consciously declined; `BLOCKED` when the producer must still decide or log in; `NOT ASSESSED` for inputs that could not be read.

## Approval
`production/toolchain.json` is edited only through `tools/toolchain.py` with the producer's answer given in this conversation. Before writing any other file show the draft and ask "May I write this to [path]?".

## Next step
Recommended next: `/toolchain-check` to confirm, then `/gap-fill` for open toolchain gaps or `/day-start`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the toolchain must be installed or configured.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. `python tools/toolchain.py init` (no-op when the file exists), then `python tools/toolchain.py status` and `python tools/toolchain.py report`. In ...
3. Go through the categories one after another (`modeling`, `texturing`, `animation`, `audio`, `music`, `vfx`, `ui-art`, `concept-art`, `video`, ...
4. Missing data -> guided steps. When the producer does not know the program, the install path, an export format or a setting, do not guess and do not ...
5. Finish: `python tools/toolchain.py validate`, then `python tools/toolchain.py report`; journal: `python tools/team.py journal producer ...
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER install outside the documented paths or touch other drives.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `python tools/toolchain.py validate` exit 0 and `python tools/ue_engine_path.py` reporting CONSISTENT.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Installed versions match the registry
- [ ] Paths are machine-local (project.local.yaml)
- [ ] Validate passes after setup

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Applies when `engine.version` is 5.7: every build, log, test run or capture MUST come from the 5.7.4 install. |
| 5.8.4 | Applies when `engine.version` is 5.8: every build, log, test run or capture MUST come from the 5.8.4 install. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- Repository: `tools/toolchain.py`
<!-- skill-contract:end -->

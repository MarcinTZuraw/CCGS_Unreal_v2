# Handling missing data: routing through the producer — PRO standard

Rule: **missing data is never guessed.** An agent that hits a gap logs it (`/gap-fill` → `production/gaps/GAP-NNN-*`), and the `producer` routes it to the owner and names the next step. Mechanics: `docs/TEAM-SYSTEM-SPEC.md` (gaps, section 11; toolchain, section 17). The decision to fill it belongs to the user; do not generate anything "out of thin air".

## Missing program for creating an asset → toolchain
If a **program** is missing (Blender, Substance, Maya, Reaper, Krita...) or a login to it, the agent runs `python tools/toolchain.py require --agent <agent> --category <category> --notify`: code 3 = it does not take up the work, a GAP plus an entry in the producer's inbox. The producer runs `/toolchain-setup` (choice of program — paid or free does not matter — agent assignment, login, and `login-confirm`). Rule: `.claude/rules/toolchain-protocol.md`.

## Routing table
| What is missing | Owner | Next step (the producer points the user to it) |
|---|---|---|
| Program/login for creating assets | `producer` | `/toolchain-setup`, `toolchain.py report` |
| 3D model/animation, texture, icon | `art-director` → `technical-artist` | `toolchain.py require` → specification (`/asset-spec`) → the user supplies the source → export from DCC per the section below → `/ue-asset-pipeline` → `/asset-audit` |
| Sound / music | `audio-director` → `sound-designer` | `toolchain.py require` (audio/music); `/asset-spec` for audio; `/ue-metasounds`; source and license from the user |
| Text, dialogue, localization | `writer` / `localization-lead` | text source from the user; `/localize` |
| Balance values, economy | `economy-designer` / `systems-designer` | `/balance-check`; data from playtests (`/playtest-report`) |
| Performance budgets | `technical-director` | `/setup-engine` (setting `performance.*`), `docs/standards/performance-budgets.md` |
| System specification (GDD) | `game-designer` | `/design-system` or `/quick-design` |
| Unknown plugin/asset license | `security-engineer` | do not use; establish the license; an entry in `docs/THIRD_PARTY_INVENTORY.md` |
| Packaging configuration, certificates, platform keys | `release-manager` / `devops-engineer` | the user sets Project Settings → Packaging and platform accounts; we do not commit secrets; `/ue-build-package` |
| Telemetry / live-ops data | `analytics-engineer` | event definitions in `design/`; consent and privacy before deployment |

## Blender / Maya → Unreal (steps, when a correct 3D asset is missing)
Verification: check import options and formats in the UE 5.7 documentation and in the editor (Interchange / FBX import dialog); the list below is the order of steps, not numeric values. The producer passes it to the asset author.
1. Export from the DCC program to **FBX** (the most widespread format for UE) or **glTF 2.0** (import through Interchange — confirm the format is available in the 5.7 editor).
2. Settle units and scale with `technical-artist` (UE: centimetres), the up axis, and the naming convention (prefixes `SM_`, `SK_`, `T_`, `M_`, and so on, per `/asset-spec`).
3. Skeleton and animations: one skeleton per character family; animations as separate clips.
4. Textures: power-of-two resolution, PBR channels per the adopted convention (for example ORM) — from `/asset-spec`.
5. Import into `Content/` in the directory named in the specification (a working copy in `SourceArt/`, do not overwrite sources), check scale, collision, LOD/Nanite, materials; then `/asset-audit`.
6. Record provenance (source, tool, version, license) and a VCS lock for the `.uasset` (`/ue-source-control`).

Use DCC tools/generators/MCP only after explicit user consent and after `toolchain.py require` = 0.

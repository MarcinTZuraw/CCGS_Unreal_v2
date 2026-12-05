# Market position (research 2026-10-18)

Method: GitHub README skims via web search; counts are what each project states about itself, not verified quality. No sales figures are known or claimed. No ranking is promised.

## Landscape (stated inventories)
| Project | Stated contents | Notes |
|---|---|---|
| Claude Code Game Studios (our upstream) | 49 agents / 72+ skills (this edition: 39 agents / 557 skills) | MIT, Claude Code only |
| Euraika-Labs/Codex-Code-Game-Studios | 84 skills, 50 agents, 5 hook events, 35+ templates, Godot/Unity/Unreal refs, global installer | Codex-native, Steam publishing roles |
| onemanking/codex-game-studio | 131 skills, 54 agents, browser-game support (Phaser/Three.js), skill testing framework | Codex-native |
| YvesAlbuquerque/YJackGameStudio | 50 roles, 77 workflows, adapters for Codex/Copilot/Gemini/Antigravity/Claude | provider-neutral; says counts are inventory, not proof of quality |
| YenidoganKursat/Nova-Agent-Game-Studio | agents, skills, ADRs, validation scripts | Codex-native |
| MRCalderon3D/everything-game-dev-code | multi-engine, 7 harnesses, MCP configs, asset generation, `doctor` command | broadest harness support |
I did not find a dedicated "Technica Edition" in this search; unverified, so not assessed. Epic's own and third-party UE skill packs exist (see THIRD_PARTY_NOTICES.md) and are complementary.

## What distinguishes us
1. Studio hierarchy of agents with per-agent workspaces (also in Nova, Codex-CGS, but ours is enforced by hooks).
2. Daily journal + file locks with atomic takeover, guard hook and tests (no competitor seen with concurrency protection; unverified absence).
3. Toolchain gate: agents blocked until required programs are installed/logged in (exit code 3).
4. UE 5.7 specific skills (`ue-*`), CI template with pinned action SHAs, third-party licence checker, PRO standards docs.
5. Executable test suite for the kit itself (~130 tests) and a written spec (`docs/TEAM-SYSTEM-SPEC.md`).

## Gaps versus the top 5
- Claude Code only; competitors support Codex/Cursor/Gemini/Copilot (largest gap for market reach).
- No global installer / `doctor` command (Euraika, MRCalderon have them); `team-init` partly covers it.
- No browser/web-game and Godot/Unity breadth (we removed them on purpose; a Unreal-only focus is a niche, not a gap, if marketed as such).
- No Steam/store publishing roles/templates; fewer asset-generation/MCP integrations.
- Name is tied to Anthropic's trademark; no own brand, site, demo video, or screenshots.
- No public track record (stars, reviews, case studies).

## Recommended next steps
1. Pick a neutral name (`branding.json`), clean sponsor/security links.
2. Fix the empty-project `ue-*` skills gap (RELEASE-READINESS section 3).
3. Add `tools/doctor.py` (environment + toolchain + validate in one command).
4. Add Steam release skills/templates; a 3-minute demo video and a sample UE project walkthrough.
5. Consider a thin AGENTS.md adapter for Codex to widen the audience.
6. Publish pricing after asking 5-10 target users; collect testimonials before claiming a position.

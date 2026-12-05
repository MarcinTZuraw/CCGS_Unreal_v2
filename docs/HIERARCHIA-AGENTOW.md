# Agent hierarchy (directors → leads → specialists)

Data source: `production/team/hierarchy.json` (format: `docs/TEAM-SYSTEM-SPEC.md`). Every agent has a workspace `production/team/<agent>/` and a section `Stanowisko w hierarchii` in `.claude/agents/<agent>.md`. The file is generated from hierarchy.json — do not edit it by hand.

## Responsibility boundaries

Separate from the tree below. Source: `production/team/boundaries.json`.

- A C++ agent (discipline `cpp`) does not change narrative documentation (`design/narrative/`) on their own. The effect on narrative is reported by `narrative-director`.
- The NPC AI agent (`ai-programmer`) does not touch the audio system without agreement from `audio-director`.
- The technical director (`technical-director`) does not make those edits for them. They see the effect on the whole project — including an attempt that was stopped — through `python tools/team.py boundary impacts`.

Format: **agent** (tier) — scope · reviewer → · peer ↔ · `owns`.

- **`creative-director`** (director) — Creative vision, pillars, tone; resolves design/art/audio/narrative conflicts · reviewer → `user` · peer ↔ `technical-director` · owns: `design/gdd/`, `design/narrative/`, `design/art/`
  - **`art-director`** (lead) — Visual direction, art bible, asset standards · reviewer → `creative-director` · peer ↔ `game-designer` · owns: `design/art/`, `assets/art/`
    - **`technical-artist`** (specialist) — Shaders, VFX, asset optimization, art tools · reviewer → `art-director` · peer ↔ `ux-designer` · owns: `assets/shaders/`, `assets/vfx/`
    - **`ux-designer`** (specialist) — UX flows, wireframes, input, accessibility · reviewer → `art-director` · peer ↔ `technical-artist` · owns: `design/ux/`
      - **`accessibility-specialist`** (specialist) — Accessibility: color modes, remapping, text scaling · reviewer → `ux-designer` · peer ↔ `ui-programmer` · owns: `design/ux/accessibility/`
  - **`audio-director`** (lead) — Audio direction, sound palette, audio implementation strategy · reviewer → `creative-director` · peer ↔ `narrative-director` · owns: `design/audio/`, `assets/audio/`
    - **`sound-designer`** (specialist) — SFX design, audio event lists, mix notes · reviewer → `audio-director` · peer ↔ `writer` · owns: `design/audio/sfx/`, `assets/audio/sfx/`
  - **`game-designer`** (lead) — Mechanics, systems, progression, balance; GDD owner · reviewer → `creative-director` · peer ↔ `art-director` · owns: `design/gdd/`
    - **`economy-designer`** (specialist) — Resource economy, loot tables, progression curves · reviewer → `game-designer` · peer ↔ `systems-designer` · owns: `design/economy/`, `assets/data/economy/`
    - **`level-designer`** (specialist) — Level layout, pacing, encounters · reviewer → `game-designer` · peer ↔ `systems-designer` · owns: `design/levels/`, `src/levels/`
    - **`systems-designer`** (specialist) — Design of specific systems, formulas, loops · reviewer → `game-designer` · peer ↔ `economy-designer` · owns: `design/gdd/`
  - **`narrative-director`** (lead) — Story, world, characters, dialogue strategy · reviewer → `creative-director` · peer ↔ `audio-director` · owns: `design/narrative/`
    - **`world-builder`** (specialist) — World rules, factions, history, geography · reviewer → `narrative-director` · peer ↔ `writer` · owns: `design/narrative/world/`
    - **`writer`** (specialist) — Dialogue, lore, item descriptions · reviewer → `narrative-director` · peer ↔ `sound-designer` · owns: `design/narrative/dialogue/`
- **`producer`** (director) — Plan, sprints, milestones, risks, team and journal coordination · reviewer → `user` · peer ↔ `technical-director` · owns: `production/`
  - **`community-manager`** (specialist) — Patch notes, player feedback, crisis communication · reviewer → `producer` · peer ↔ `writer` · owns: `production/community/`
  - **`live-ops-designer`** (specialist) — Seasons, events, retention, live economy · reviewer → `producer` · peer ↔ `economy-designer` · owns: `design/live-ops/`
  - **`localization-lead`** (lead) — Internationalization, translations, localization tests · reviewer → `producer` · peer ↔ `narrative-director` · owns: `assets/data/localization/`
  - **`qa-lead`** (lead) — Test strategy, bug triage, release readiness · reviewer → `producer` · peer ↔ `lead-programmer` · owns: `tests/`, `production/qa/`
    - **`qa-tester`** (specialist) — Test execution, test cases, bug reports · reviewer → `qa-lead` · peer ↔ `gameplay-programmer` · owns: `tests/`, `production/qa/evidence/`
  - **`release-manager`** (lead) — Builds, versioning, changelog, deployment, rollback · reviewer → `producer` · peer ↔ `devops-engineer` · owns: `production/releases/`, `export_presets.cfg`
- **`technical-director`** (director) — Technical vision, architecture, technology stack, performance budgets · reviewer → `user` · peer ↔ `creative-director` · owns: `docs/architecture/`, `docs/engine-reference/`, `docs/standards/`
  - **`analytics-engineer`** (specialist) — Telemetry, dashboards, A/B tests · reviewer → `technical-director` · peer ↔ `performance-analyst` · owns: `design/analytics/`
  - **`devops-engineer`** (specialist) — CI/CD, build scripts, VCS workflow · reviewer → `technical-director` · peer ↔ `security-engineer` · owns: `.github/`, `tools/`
  - **`lead-programmer`** (lead) — Code architecture, reviews, standards, API · reviewer → `technical-director` · peer ↔ `qa-lead` · owns: `src/`, `tests/`
    - **`ai-programmer`** (specialist) — AI: behavior trees, navigation, NPC logic · reviewer → `lead-programmer` · peer ↔ `gameplay-programmer` · owns: `src/ai/`
    - **`engine-programmer`** (specialist) — Engine core, rendering, physics, memory · reviewer → `lead-programmer` · peer ↔ `network-programmer` · owns: `src/core/`
    - **`gameplay-programmer`** (specialist) — Gameplay feature implementation · reviewer → `lead-programmer` · peer ↔ `ai-programmer` · owns: `src/gameplay/`
    - **`unreal-specialist`** (specialist) — Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions · reviewer → `lead-programmer` · peer ↔ `engine-programmer` · owns: `Source/`, `Config/`, `docs/engine-reference/unreal/`
      - **`ue-blueprint-specialist`** (specialist) — Blueprint architecture and the BP/C++ boundary · reviewer → `unreal-specialist` · peer ↔ `technical-artist` · owns: `Content/Blueprints/`
      - **`ue-gas-specialist`** (specialist) — Gameplay Ability System · reviewer → `unreal-specialist` · peer ↔ `gameplay-programmer` · owns: `Source/*/GAS/`, `Content/GAS/`
      - **`ue-replication-specialist`** (specialist) — Property replication, RPCs, prediction, relevancy · reviewer → `unreal-specialist` · peer ↔ `network-programmer` · owns: `Source/*/Net/`
      - **`ue-umg-specialist`** (specialist) — UMG/CommonUI widgets, binding, input routing · reviewer → `unreal-specialist` · peer ↔ `ui-programmer` · owns: `Content/UI/`
    - **`network-programmer`** (specialist) — Netcode, replication, matchmaking · reviewer → `lead-programmer` · peer ↔ `engine-programmer` · owns: `src/networking/`
    - **`prototyper`** (specialist) — Fast prototypes, feasibility checks · reviewer → `lead-programmer` · peer ↔ `gameplay-programmer` · owns: `prototypes/`
    - **`tools-programmer`** (specialist) — Editor tools, pipeline, debug · reviewer → `lead-programmer` · peer ↔ `ui-programmer` · owns: `src/tools/`, `addons/`
    - **`ui-programmer`** (specialist) — UI implementation, screens, widgets, data binding · reviewer → `lead-programmer` · peer ↔ `tools-programmer` · owns: `src/ui/`
  - **`performance-analyst`** (specialist) — Profiling, memory analysis, optimization recommendations · reviewer → `technical-director` · peer ↔ `devops-engineer` · owns: `production/qa/perf/`
  - **`security-engineer`** (specialist) — Security: anti-cheat, saves, network · reviewer → `technical-director` · peer ↔ `devops-engineer` · owns: `production/security/`

## Scope of the ten engine-specialization roles

These roles do not have separate cards in `hierarchy.json`. Their scope is led by the Unreal set in `project.yaml` (`specialists`) and by the tree above. The fallback algorithm does not cover them.

| Scope | UE role |
| --- | --- |
| Engine authority | `unreal-specialist` |
| Code language (including the C# and script equivalent) | `unreal-specialist` — the project language is C++ |
| Shaders | `unreal-specialist` |
| UI | `ue-umg-specialist` |
| Multiplayer / replication | `ue-replication-specialist` |
| Native modules | `engine-programmer` |
| Asset import | `technical-artist` |
| Build and export | `devops-engineer` |
| Profiling | `performance-analyst` |

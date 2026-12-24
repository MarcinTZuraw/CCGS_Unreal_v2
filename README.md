# CCGS_Unreal_v2

**DCSTUDIOGAM3** edition of **CCGS** for Unreal Engine **5.7.4** and **5.8.4**.

A local AI game studio you run next to your `.uproject`: 39 agents, 557 skills, file locks, toolchain gates, and an allowlisted plugin/WGL snapshot. You still make every decision.

> Not affiliated with, endorsed by, or sponsored by Anthropic or Epic Games. Unreal and Unreal Engine are trademarks of Epic Games, Inc. Works with Claude Code and Unreal Engine, which you install and license separately.

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License"></a>
  <a href=".claude/agents"><img src="https://img.shields.io/badge/agents-39-blueviolet" alt="39 Agents"></a>
  <a href=".claude/skills"><img src="https://img.shields.io/badge/skills-557-green" alt="557 Skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/signed-DCSTUDIOGAM3-black.svg" alt="Signed DCSTUDIOGAM3"></a>
  <a href="docs/engine-reference/unreal/VERSION.md"><img src="https://img.shields.io/badge/UE-5.7.4%20%2F%205.8.4-313131.svg" alt="Unreal Engine 5.7.4 and 5.8.4"></a>
</p>

---

## One Slide

**CCGS** is the studio operating system. **DCS (DCSTUDIOGAM3)** is the signed Unreal edition that makes that studio shippable on a real engine pin. Together they are not a prompt dump and not a cooked game.

| | What it is | What it is not |
|---|---|---|
| **CCGS** | 39 named roles (directors → leads → specialists), 557 skills, path-scoped rules, hooks, and **Question → Options → Decision → Draft → Approval**. Agents do not overwrite each other: locks, handoffs, journals, `PROJECT_TRUTH.md`. | A single chat persona. A game you unzip and play. A copy of Unreal Engine or Claude Code. |
| **DCS** | This public tree: **CCGS_Unreal_v2**, copyright **DCSTUDIOGAM3**, dual MIT with upstream CCGS. Two engine lines in one kit (`engine.version` 5.7 or 5.8). 39 Epic plugins on an owner allowlist. Provenance tags (`wlasny_PP` vs adopted MIT copies). Gitignored `project.local.yaml` so machine paths never ship. | A Fab pack. Engine source. A full WGL dump. Invented C++/Blueprints/assets when KEEP already exists. A repo named after “Claude”. |

**Why this pair is unique**

1. **Studio, not autocomplete.** CCGS splits creative, technical, and production authority so one session cannot silently skip design, QA, or licence tags.
2. **Two Unreal pins, one kit.** DCS keeps UE 5.7.4 and 5.8.4 as first-class lines with an explicit compatibility map — not “whatever Unreal you have”.
3. **Signed edition.** Upstream CCGS stays MIT (`Copyright (c) 2026 CCGS`). Original work in this tree is MIT under **DCSTUDIOGAM3**. Adopted third-party skills keep their own notices.
4. **Provenance over invention.** Owner-original text is `wlasny_PP`. Epic/plugin copies stay attributed. PROTEUSZ KEEP: bind existing ItemIds and hooks; do not redraw ready assets.
5. **Host-safe local run.** Desk UI and load guard (CPU/RAM/GPU) throttle extra agent work; they do not kill Unreal Editor. WGL syncs only the allowlisted English overlap into `production/wgl-sync/`.
6. **Public-tree hygiene.** Engine installs, WGL bind, and secrets stay in gitignored local config. GitHub name: **CCGS_Unreal_v2**.

You clone the kit. You install Unreal and Claude Code yourself. You pick 5.7 or 5.8 in `project.yaml`. Then `/start`.

---

## Why This Exists

Building a game solo with AI is powerful — but a single chat session has no structure. No one stops you from hardcoding magic numbers, skipping design docs, or writing spaghetti code. There is no QA pass, no design review, no one asking whether a change fits the game.

**CCGS** gives that session a studio hierarchy. **DCS** is the Unreal-pinned, owner-signed kit that runs that hierarchy on 5.7.4 / 5.8.4 without putting Engine source or personal paths in the public repository.

---

## Table of Contents

- [One Slide](#one-slide)
- [What's Included](#whats-included)
- [Studio Hierarchy](#studio-hierarchy)
- [Slash Commands](#slash-commands)
- [Does it produce games, or documents?](#does-it-produce-games-or-documents)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Upgrading](#upgrading)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Design Philosophy](#design-philosophy)
- [Customization](#customization)
- [Platform Support](#platform-support)
- [Community](#community)
- [Supporting This Project](#supporting-this-project)
- [License](#license)

---

## What's Included

| Category | Count | Description |
|----------|-------|-------------|
| **Agents** | 39 | Specialized subagents across design, programming, art, audio, narrative, QA, and production |
| **Skills** | 557 | 109 slash commands for every workflow phase (`/start`, `/design-system`, `/create-epics`, `/create-stories`, `/dev-story`, `/story-done`, etc.) plus 448 knowledge skills |
| **Hooks** | 14 | Automated validation on commits, pushes, asset changes, session lifecycle, agent audit trail, and gap detection |
| **Rules** | 13 | Path-scoped coding standards enforced when editing gameplay, engine, AI, UI, network code, and more |
| **Templates** | 39 | Document templates for GDDs, UX specs, ADRs, sprint plans, HUD design, accessibility, and more |

## Studio Hierarchy

Agents are organized into three tiers, matching how real studios operate:

```
Tier 1 — Directors
  creative-director    technical-director    producer

Tier 2 — Department Leads
  game-designer        lead-programmer       art-director
  audio-director       narrative-director    qa-lead
  release-manager      localization-lead

Tier 3 — Specialists
  gameplay-programmer  engine-programmer     ai-programmer
  network-programmer   tools-programmer      ui-programmer
  systems-designer     level-designer        economy-designer
  technical-artist     sound-designer        writer
  world-builder        ux-designer           prototyper
  performance-analyst  devops-engineer       analytics-engineer
  security-engineer    qa-tester             accessibility-specialist
  live-ops-designer    community-manager
```

Each agent declares a model in its frontmatter: the three directors ask for
Opus, `lead-programmer` and fifteen specialists name Sonnet, and the remaining thirty
**inherit your session's model**. Treat the tiers as seniority of role, not as
a billing plan — most of the studio runs on whatever model you are already using.

### Engine Specialists

This public repository is the **Unreal-only** DCS edition. Lead agent `unreal-specialist`; sub-specialists: GAS, Blueprints, Replication, UMG/CommonUI. Engine line: `project.yaml` `engine.version` `"5.7"` or `"5.8"`.

## Slash Commands

Type `/` in Claude Code to access the 109 slash commands (the 34 knowledge skills load automatically):

**Onboarding & Navigation**
`/start` `/help` `/project-stage-detect` `/setup-engine` `/adopt` `/settings`

**Game Design**
`/brainstorm` `/map-systems` `/design-system` `/quick-design` `/review-all-gdds` `/propagate-design-change`

**Art & Assets**
`/art-bible` `/asset-spec` `/asset-audit`

**UX & Interface Design**
`/ux-design` `/ux-review`

**Architecture**
`/create-architecture` `/architecture-decision` `/architecture-review` `/create-control-manifest`

**Stories & Sprints**
`/create-epics` `/create-stories` `/dev-story` `/sprint-plan` `/sprint-status` `/story-readiness` `/story-done` `/estimate`

**Reviews & Analysis**
`/design-review` `/code-review` `/balance-check` `/content-audit` `/scope-check` `/perf-profile` `/tech-debt` `/gate-check` `/consistency-check` `/security-audit`

**QA & Testing**
`/qa-plan` `/smoke-check` `/soak-test` `/regression-suite` `/test-setup` `/test-helpers` `/test-evidence-review` `/test-flakiness` `/skill-test` `/skill-improve`

**Production**
`/milestone-review` `/retrospective` `/bug-report` `/bug-triage` `/reverse-document` `/playtest-report`

**Release**
`/release-checklist` `/launch-checklist` `/changelog` `/patch-notes` `/hotfix` `/day-one-patch`

**Creative & Content**
`/prototype` `/vertical-slice` `/onboard` `/localize`

**Team Orchestration** (coordinate multiple agents on a single feature)
`/team-combat` `/team-narrative` `/team-ui` `/team-release` `/team-polish` `/team-audio` `/team-level` `/team-live-ops` `/team-qa`

## Does it produce games, or documents?

A fair question, and the answer is a measurement rather than a sample project.
Four games were built from one brief at different `modes.rigor` levels and the
documents each wrote **before its first line of game code** were counted:

| `modes.rigor` | Docs before first line of game code | Time |
|---|---:|---:|
| `minimal` | **1** (the one-page brief) | 0 min |
| `standard` | 30 | 58 min |

All of them produced a running, tested game. Two blind reviewers and a human
playtest then ranked the `standard` build **last** — the extra 29 documents
bought traceability, not a better game.

### It runs the game and looks at it

The measurement above is about cost. The other half is whether the thing works,
and for a game that means someone has to *look* at it — a passing test says
nothing about a menu drawn off-screen. So a story that changes anything the
player sees is not closed until the game has been launched, observed, and a
screenshot retained in `production/qa/evidence/`. A parse check is not a run.
This holds at every rigor level, including `minimal`, where automated tests are
waived but the look is not.

The games themselves are deliberately **not** shipped here: this is a template
you clone to start your own project, and somebody else's game in your repo is
clutter, not evidence.

## Getting Started

### Prerequisites

- [Git](https://git-scm.com/)
- [Claude Code](https://code.claude.com/docs/en/setup) — the native installer is recommended (`npm install -g @anthropic-ai/claude-code` also works, on Node.js 22+)
- [Python 3](https://www.python.org/) — reads `project.yaml` for every skill and hook; without it every setting silently falls back to its default
- Bash — runs every hook; built into macOS and Linux, and on Windows it comes with [Git for Windows](https://git-scm.com/downloads/win)
- **Recommended**: [jq](https://jqlang.github.io/jq/) (for hook validation)

Hooks fail gracefully if optional tools are missing — you just lose validation — with one deliberate exception: a commit that stages data JSON is blocked when there is no Python to validate it.

**External plugins and programs are not bundled.** Every new user connects them personally, according to the programs and plugins they have on their own PC. `.mcp.json` is a template to adapt to your setup, and pinned third-party tools (for example UnrealClaude in `Plugins/unrealclaude-pin.json`) are installed by you, in the version you choose to run.

Thank you to everyone interested in this project. This edition is open source for people who want to create games — take it, build on it, and extend it as you wish and as you need. Good luck with your games!

— DCSTUDIOGAM3

### Setup

1. **Clone or use as template**:
   ```bash
   git clone https://github.com/MarcinTZuraw/CCGS_Unreal_v2.git my-studio
   cd my-game
   ```

2. **Open Claude Code in the project's root folder** (the one holding
   `CLAUDE.md` and `project.yaml`) and start a session:
   ```bash
   claude
   ```
   Starting it in a subfolder such as `src/` skips the project's hooks, deny
   rules and ask-first permission mode.

3. **Run `/start`** — the system asks where you are (no idea, vague concept,
   clear design, existing work) and guides you to the right workflow. No assumptions.

   Or jump directly to a specific skill if you already know what you need:
   - `/brainstorm` — explore game ideas from scratch
   - `/setup-engine unreal 5.7` (or `5.8`) — configure your engine if you already know
   - `/project-stage-detect` — analyze an existing project

### New game in 6 steps (Unreal)

The kit (this folder) and the game project (`.uproject`) sit side by side in separate folders, one project per
engine line. Engine and project paths go only into `project.local.yaml` (gitignored) or `UE_ROOT_5_7` / `UE_ROOT_5_8`.

1. `/start` in this folder (idea → `/brainstorm`, then `/setup-engine`).
2. `python tools/ue_run.py new --name MyGame --dir <folder next to the kit>/MyGame --engine 5.7` (or `5.8`), then set
   `engine.project_5_7` and `engine.path_5_7` in `project.local.yaml`; check with `python tools/ue_engine_path.py`.
3. `python tools/ue_run.py build`, then `python tools/ue_run.py python --script <folder>/MyGame/Scripts/ccgs_make_start_level.py`.
4. `/design-system` → `/create-stories` → `/dev-story`.
5. `python tools/ue_run.py test --filter MyGame` and `python tools/ue_run.py shot --map /Game/Maps/L_Start --copy-to production/qa/evidence/<story>/01-start.png`.
6. `python tools/ue_run.py package --out <folder>`, then `python tools/ue_run.py launch --archive <folder>`.

## Configuration

`project.yaml` at the repo root is the single source of truth for how the
studio behaves on your project — engine, naming conventions, and a `modes`
block that controls how much process every skill enforces. `/start` writes it
for you; you rarely need to hand-edit it.

The one question that matters most is **`modes.rigor`** — `minimal`, `standard`,
or `full`. It's a single front door over six separate knobs (`workflow` —
which GDD sections are required, `docs.density`, `qa.level`,
`story_granularity`, `review_mode` — how many director agents review your work,
and `team.size`), so `/start` asks it once instead of six times:

- **`minimal`** (default) — jam-game speed. No GDDs required, terse docs, minimal QA evidence, solo review. `/start` → `/setup-engine` → `/brainstorm` (a one-page brief) → `/create-stories` → `/dev-story` ↔ `/story-done`.
- **`standard`** — 5 required GDD sections, balanced doc depth, standard QA evidence, lean review.
- **`full`** — all 8 GDD sections, thorough docs, full QA evidence on every story type, full director review.

`minimal` is the default because the heavier tier costs more to reach working
code without producing a better result, and gives nothing back when someone new
picks the project up. Raise it in one `/settings` call when your project grows
— `/help` and `/gate-check` will suggest it when they see the signs.

Two escape hatches keep one setting from being a blunt instrument.
**`system_overrides`** holds a single system to a higher standard than the rest
of the project — your combat system gets the full treatment while everything
else stays light. **`testing.strict`** sets, per test type (logic, integration,
visual, UI, config), whether missing evidence blocks a story or merely warns.

Any of the six underlying knobs can still be set individually if you want a mix
(e.g. `workflow: full` with `docs.density: terse` — comprehensive but compact).
Two of them — `review_mode` (`full` / `lean` / `solo`) and `team.size` — are
also **personal**: rigor sets the team-wide default, but you can override them
per-developer in a gitignored `project.local.yaml` without touching the shared
config. `modes.automation` (how often the AI pauses to ask before it acts) sits
outside rigor and is likewise personally overridable.

View or change any setting with the `/settings` skill:

```
/settings                              # view effective config
/settings modes.review_mode            # view one setting
/settings modes.rigor=full             # write to project.yaml (team-wide)
/settings --local modes.review_mode=solo   # write to project.local.yaml (just you)
```

Full schema and per-setting behavior: `.claude/docs/effects-map.md`.

## Upgrading

Already using an older version of this template? See [UPGRADING.md](UPGRADING.md)
for step-by-step migration instructions, a breakdown of what changed between
versions, and which files are safe to overwrite vs. which need a manual merge.

## Project Structure

```
CLAUDE.md                           # Master configuration
.claude/
  settings.json                     # Hooks, permissions, safety rules
  agents/                           # 39 agent definitions (markdown + YAML frontmatter)
  skills/                           # 557 skills (109 slash commands + 448 knowledge skills; subdirectory per skill)
  hooks/                            # 18 scripts (bash) + guard-paths.py — 16 event hooks, yaml-helper.sh,
                                    #   and one opt-in diagnostic you wire yourself
  rules/                            # 13 path-scoped coding standards
  statusline.sh                     # Status line script (context%, model, stage, epic breadcrumb)
  docs/
    workflow-catalog.yaml           # 7-phase pipeline definition (read by /help)
    templates/                      # 39 document templates (+ per-section guidance)
src/                                # Game source code (Godot). The code root is
                                    #   ENGINE-SPECIFIC: Unity compiles only
                                    #   Assets/, Unreal builds from Source/<Module>/
assets/                             # Art, audio, VFX, shaders, data files
design/                             # GDDs, narrative docs, level designs
docs/                               # Technical documentation and ADRs
tests/                              # Test suites (unit, integration, performance, playtest)
tools/                              # Build and pipeline tools
prototypes/                         # Throwaway prototypes (isolated from src/)
production/                         # Sprint plans, milestones, release tracking
CCGS Skill Testing Framework/       # QA for the skills and agents themselves — see below
```

### Testing your customizations

CCGS is a template you are meant to edit. `CCGS Skill Testing Framework/` is how
you check that an edited or newly written skill still holds up — a catalog of all
557 skills and 39 agents (all catalogued with a spec since the 2026-11-16 merge), per-category quality rubrics, behavioral specs, and
templates for writing specs of your own.

```
/skill-test static [name]     # structural linter — 7 compliance checks
/skill-test category [name]   # category-specific quality rubric
/skill-test spec [name]       # behavioral spec assertions
/skill-test audit             # coverage report across skills and agents
/skill-improve [name]         # test-fix-retest loop; keeps or reverts on score change
```

It tests the *framework*, never your game — game tests live in `tests/`.

## How It Works

### Agent Coordination

Agents follow a structured delegation model:

1. **Vertical delegation** — directors delegate to leads, leads delegate to specialists
2. **Horizontal consultation** — same-tier agents can consult each other but can't make binding cross-domain decisions
3. **Conflict resolution** — disagreements escalate up to the shared parent (`creative-director` for design, `technical-director` for technical)
4. **Change propagation** — cross-department changes are coordinated by `producer`
5. **Domain boundaries** — agents don't modify files outside their domain without explicit delegation

### Collaborative, Not Autonomous

This is **not** an auto-pilot system. Every agent follows a strict collaboration protocol:

1. **Ask** — agents ask questions before proposing solutions
2. **Present options** — agents show 2-4 options with pros/cons
3. **You decide** — the user always makes the call
4. **Draft** — agents show work before finalizing
5. **Approve** — nothing gets written without your sign-off

You stay in control. The agents provide structure and expertise, not autonomy.

That is how a terminal session started at the project root behaves out of the
box. The `guided` and `autonomous` automation settings, and Claude Code's own
auto mode, trade some of these prompts for speed; see
[setup-requirements.md](.claude/docs/setup-requirements.md) for the routes into
auto mode.

### Automated Safety

**Hooks** run automatically on every session:

| Hook | Trigger | What It Does |
|------|---------|--------------|
| `validate-commit.sh` | PreToolUse (Bash, PowerShell) | Checks for hardcoded values, TODO format, JSON validity, design doc sections — exits early if the command is not `git commit` |
| `validate-push.sh` | PreToolUse (Bash, PowerShell) | Warns on pushes to protected branches — exits early if the command is not `git push` |
| `validate-assets.sh` | PostToolUse (Write/Edit) | Checks data-file JSON under `assets/`, `Assets/` or `Content/`, and asset naming in Godot's `assets/` only — exits early if the file is under none of them |
| `session-start.sh` | Session open | Shows current branch and recent commits for orientation |
| `detect-gaps.sh` | Session open | Detects fresh projects (suggests `/start`) and missing design docs when code or prototypes exist |
| `pre-compact.sh` | Before compaction | Logs the compaction (its output does not reach Claude — `session-start.sh` restores context afterwards) |
| `post-compact.sh` | After compaction | Debug-log reminder only (its output does not reach Claude) |
| `notify.sh` | Notification event | Shows Windows toast notification via PowerShell |
| `session-stop.sh` | Every response end | Archives `active.md` to session log and records git activity |
| `log-agent.sh` | Agent spawned | Audit trail start — logs subagent invocation |
| `log-agent-stop.sh` | Agent stops | Audit trail stop — completes subagent record |
| `validate-skill-change.sh` | PostToolUse (Write/Edit) | Advises running `/skill-test` after any `.claude/skills/` change |

> **Note**: `validate-commit.sh`, `validate-assets.sh`, and `validate-skill-change.sh` fire on every Bash, PowerShell or Write tool call and exit immediately (exit 0) when the command or file path is not relevant. This is normal hook behavior — not a performance concern.

**Permission rules** in `settings.json` auto-allow test runs and block dangerous operations (force push, `rm -rf`, reading `.env` files) in both the Bash and PowerShell tools. Read-only commands such as `git status`, `git log` and `ls` need no rule: Claude Code runs them without asking. The `git` rules match anywhere after `git`, so a git command whose text only mentions `push` followed later by ` +` or ` -f`, `clean` followed by ` -f`, or `reset` followed by `--hard` — a commit message such as `git commit -m "push + pull"` included — is denied too: reword the message.

### Path-Scoped Rules

Coding standards are automatically enforced based on file location. The paths
below are Godot's. Each rule also matches the Unity and Unreal layouts: the code
rules match C# under `Assets/**/Gameplay/` and C++ under `Source/**/Gameplay/` (and `Core`,
`AI`, `Networking`, `UI`), data matches JSON under `Assets/**/Data/` and
`Content/**/Data/`, shaders match by file type, and tests match
C# under `Assets/Tests/` and C++ under `Source/**/Tests/`.

| Path | Enforces |
|------|----------|
| `src/gameplay/**` | Data-driven values, delta time usage, no UI references |
| `src/core/**` | Zero allocations in hot paths, thread safety, API stability |
| `src/ai/**` | Performance budgets, debuggability, data-driven parameters |
| `src/networking/**` | Server-authoritative, versioned messages, security |
| `src/ui/**` | No game state ownership, localization-ready, accessibility |
| `design/gdd/**` | Required sections per `modes.workflow`, formula format, edge cases |
| `design/narrative/**` | Lore consistency, character voice, canon levels |
| `assets/data/**/*.json` | JSON validity, naming conventions, schema rules |
| `assets/shaders/**` | Naming conventions, performance targets, cross-platform rules |
| `tests/**` | Test naming, coverage requirements, fixture patterns |
| `prototypes/**` | Relaxed standards, README required, hypothesis documented |

## Design Philosophy

This template is grounded in professional game development practices:

- **MDA Framework** — Mechanics, Dynamics, Aesthetics analysis for game design
- **Self-Determination Theory** — Autonomy, Competence, Relatedness for player motivation
- **Flow State Design** — Challenge-skill balance for player engagement
- **Bartle Player Types** — Audience targeting and validation
- **Verification-Driven Development** — Tests first, then implementation

## Customization

This is a **template**, not a locked framework. Everything is meant to be customized:

- **Add/remove agents** — delete agent files you don't need, add new ones for your domains
- **Edit agent prompts** — tune agent behavior, add project-specific knowledge
- **Modify skills** — adjust workflows to match your team's process
- **Add rules** — create new path-scoped rules for your project's directory structure
- **Tune hooks** — adjust validation strictness, add new checks
- **Pick the Unreal line** — `engine.version` `"5.7"` or `"5.8"` in `project.yaml`
- **Tune process weight** — `modes.rigor` and its underlying knobs in `project.yaml` (see [Configuration](#configuration)). Override per-run with `--review solo` on any skill.

## Platform Support

Primary development on **Windows 10** with Git Bash. The hooks and scripts are also tested on **macOS** — its stock bash 3.2 and BSD tools, with and without `jq` — and on **Linux**. All hooks use POSIX-compatible patterns (`grep -E`, not `grep -P`) and include fallbacks for missing tools. The `notify.sh` hook uses PowerShell for Windows toast notifications and is a no-op elsewhere — desktop notifications on macOS/Linux are not yet wired. Please file issues for any platform-specific breakage.

## Community

- **Discussions** — Discussions: <set before sale> for questions, ideas, and showcasing what you've built
- **Issues** — Bug reports and feature requests: <set before sale>

---

## Supporting This Project

Support and funding: <set before sale>.

---

*CCGS_Unreal_v2 — DCSTUDIOGAM3 edition. Based on Claude Code Game Studios (MIT). Works with Claude Code; not an Anthropic or Epic product.*


## Team System and Unreal skills (CCGS_Unreal_v2)

- **Team system**: per-agent workspaces `production/team/<agent>/`, daily journal `production/journal/`, file locks `production/locks/` (`tools/locks.py`), handoffs, peer reviews, gap log, previous-day memory.
  Skills `/day-start`, `/day-end`, `/handoff`, `/peer-review`, `/gap-fill`, `/lock-status`, `/team-status`. Docs: `docs/TEAM-SYSTEM.md` (PL), `docs/TEAM-SYSTEM-SPEC.md` (EN). Add it to any project: `python tools/team-init.py --target <dir> --patch-agents`.
  v1.3.0 draft: checkpoints with a 2-attempt limit and STOP (`tools/step.py`) and scripted gate evidence (`tools/gate_precheck.py`), both with `--json`; see spec section 21.
- **18 Unreal procedure skills for both engine lines, UE 5.7.4 and UE 5.8.4** (`/ue-cpp-conventions`, `/ue-gas-setup`, `/ue-automation-tests`, `/ue-build-package`, ...) mapped to agents in `docs/UNREAL-SKILLS.md`. Sources and licences: `THIRD_PARTY_NOTICES.md`. The project picks its line in `project.yaml` (`engine.version` "5.7" or "5.8"); differences: `docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`.
- **Merged from the nested line (2026-11-16):** knowledge skills (`ue-*`, `disc-*`, `genre-*`, `wf-*`; map in `docs/UE_SKILLS_IMPORTED.md`), Agent Skill packages (`docs/AGENT-SKILLS.md`), responsibility boundaries and the impact board (`python tools/team.py boundary`), three memory levels (`python tools/team.py briefing <agent>`), departments, and the approved project state `PROJECT_TRUTH.md` (`python tools/team.py truth check`), and the lock queue, board, pre-merge and rollback (`python tools/locks.py board`). Spec sections 5.7 and 25-28.
- **Per-engine plugin lists**: `project.yaml` `engine_plugins` (`ue_5_7_4`, `ue_5_8_4`) and the same block in `production/toolchain.json`. 39 Epic engine plugins approved by the owner on 2026-11-28 (37 in `Q-ARCHITECTURE-001`, plus `PythonScriptPlugin` and `EditorScriptingUtilities` in `Q-ARCHITECTURE-002`); list, status and genre mapping in `docs/WYMAGANIA-CCGS-UE-AAA.md`.

## License

MIT License. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

Copyright (c) 2026 CCGS (Claude Code Game Studios framework).
Copyright (c) 2026 DCSTUDIOGAM3 (this edition; original work including files tagged `wlasny_PP`).

GitHub repository name: **CCGS_Unreal_v2** (do not use a name that contains "Claude"). See [docs/GITHUB-PUBLISH.md](docs/GITHUB-PUBLISH.md) and trademark notes in [docs/RELEASE-READINESS.md](docs/RELEASE-READINESS.md).

Third-party copies keep their own notices in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Unreal Engine and Claude Code are licensed separately.

# Third-party notices

The Unreal skills added in this repo (`.claude/skills/ue-*`) and the team system (`day-start`, `day-end`, `handoff`,
`peer-review`, `gap-fill`, `lock-status`, `team-status`, `tools/locks.py`, `tools/team.py`, `tools/team-init.py`)
are **original work written for this repository in the CCGS skill format**, except the rows below marked
**Adopted**, whose files are copied with their licence text and attribution. Nothing else was copied from the
sources below. They were surveyed (2026-10-18) to decide topic coverage; where a project uses a permissive licence
its notice is reproduced here as a courtesy, and if any passage is ever copied in the future the notice must be kept.

Base framework: Claude Code Game Studios (see `LICENSE` and `NOTICE`).
This edition also carries Copyright (c) 2026 DCSTUDIOGAM3 for original / `wlasny_PP` work.

| Source | Licence (GitHub API, 2026-10-18) | Use in this repo |
|---|---|---|
| EpicGames/unreal-engine-skills-for-claude-code-plugin (https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin), commit `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b` | MIT, Copyright (c) 2026 Epic Games, Inc. | **Adopted 2026-11-16:** `skills/unreal-mcp/SKILL.md` and its `references/setup.md`, `references/operations.md` copied unchanged to `.claude/skills/ue-unreal-mcp/references/epic-*.md`; `skills/create-toolset/SKILL.md` and `skills/unreal-skill/SKILL.md` to `.claude/skills/ue-mcp-toolsets/references/epic-*.md`. Licence: `docs/third-party-licenses/LICENSE-unreal-engine-skills-for-claude-code-plugin-MIT.txt`. Unreal MCP is UE 5.8-only. **Added 2026-11-17:** `ue-mcp-agent-skills` (from `skills/unreal-skill`) and `ue-mcp-live-operations` (operational parts of `skills/unreal-mcp`, `references/setup.md`, `references/operations.md`), provenance `pochodny_od_producenta`, frontmatter `license: MIT`; they link to the existing unchanged copies under `ue-mcp-toolsets/references/` and `ue-unreal-mcp/references/` instead of duplicating them. Same commit and licence file. |
| quodsoler/unreal-engine-skills (https://github.com/quodsoler/unreal-engine-skills), commit `f3742d7b688690810df369802b90430324e380b9` | MIT, Copyright (c) 2025 quodsoler | **Adopted 2026-11-16:** 16 skills copied with unchanged bodies: 13 as `.claude/skills/ue-cpp-*`, 3 as `references/quodsoler-*.md` inside `ue-mover`, `ue-physics-chaos` and `ue-pcg-framework` (list: `docs/UE_SKILLS_IMPORTED.md`), CCGS frontmatter and a per-pin identifier section added. Licence: `docs/third-party-licenses/LICENSE-quodsoler-unreal-engine-skills-MIT.txt`. **Added 2026-11-17:** 6 more (`ue-cpp-actor-components`, `ue-cpp-character-movement`, `ue-cpp-gameplay-framework`, `ue-cpp-level-streaming`, `ue-cpp-ai-navigation`, `ue-cpp-networking-replication`), bodies unchanged, licence frontmatter `license: MIT`. |
| UnrealXu/UnrealEngine5-Skills (https://github.com/UnrealXu/UnrealEngine5-Skills), commit `c21bb876a128a7c06e2782769bda524a3301aa99` | MIT, Copyright (c) 2026 UnrealXu | **Adopted 2026-11-17:** `ue5-pcg-building` -> `ue-pcg-building-shape-grammar`, `ue5-world-interaction` -> `ue-world-interaction-pickups`; SKILL.md bodies and `references/` unchanged, CCGS frontmatter (`license: MIT`, `copyright`), availability section and contract block added. Licence: `docs/third-party-licenses/LICENSE-UnrealXu-UnrealEngine5-Skills-MIT.txt`. |
| Claude Code Game Studios v1.3.0, tag `v1.3.0` (commit `abc0de7`) | MIT, Copyright (c) 2026 CCGS | **Adopted 2026-11-16:** 14 hook/script files this kit had not modified since v1.1.3 updated to v1.3.0 (list: `docs/UPSTREAM-SYNC-1.3.0.md`). Same licence as the base framework (`LICENSE`). |
| JetBrains/rider-skills (https://github.com/JetBrains/rider-skills), `ue-test-authoring` | Apache-2.0 | Topic survey for UE test types (Automation, CQTest, Functional, Gauntlet). Not copied. |
| tumourlove/monolith (https://github.com/tumourlove/monolith) | MIT | Surveyed (UE 5.7/5.8 MCP plugin). Not used. |
| Sophriel/Claude-Code-Skill-for-Unreal-Engine, ibrews/ue5-mcp, DSTN2000/claude-unreal-engine-skill | No licence detected | **Not reused** (no licence = all rights reserved). |
| uuuuzz/UEBridgeMCP | GPL-3.0 | **Not reused** (copyleft). |
| Epic Games Unreal Engine documentation and coding standard | Epic documentation terms | Facts (prefix conventions, build/UAT/Insights commands) restated in our own words; verify against the installed engine. |

## MIT licence text (applies to the MIT-licensed projects above; copyright holders as named in each repository)

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright
notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.

## Apache-2.0
JetBrains/rider-skills is Apache-2.0 (https://www.apache.org/licenses/LICENSE-2.0). Nothing from it is redistributed here.

## Topics only (no text or code taken)

gcampton/claude-skill-unreal-engine-full, chongdashu/unreal-mcp, tahooki/unreal-blender-mcp and kevinpbuckley/unreal-engine-skills (topic map: `docs/engine-reference/unreal/KEVINPBUCKLEY-TOPIC-MAP.md`) have no licence file: nothing is copied; they were only used as topic lists. Original CCGS skills written on such topics from Epic documentation are tagged provenance `wlasny_PP` (list: `CCGS Skill Testing Framework/skills/reference/ue-wlasny-pp-skills.md`). Merged 2026-11-16: the awesome-gamedev-agent-skills (Apache-2.0) texts of `unreal-blueprints`, `unreal-cpp-gameplay` and `unreal-packaging` now live as `references/*-guide.md` inside `ue5-blueprint-specialist`, `ue5-cpp-programmer` and `ue-build-package` (and `unreal-niagara` inside `ue-niagara-vfx`), each with its source, licence and copyright in the file header; contract Sources of the 34 adapted awesome-gamedev skills credit that project (they wrongly named quodsoler before). Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed) is named only as the topic list for six native sky/weather `wlasny_PP` skills; none of its documentation, code, assets or naming is included.

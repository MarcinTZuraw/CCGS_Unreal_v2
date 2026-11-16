# Third-party notices

The Unreal skills added in this repo (`.claude/skills/ue-*`) and the team system (`day-start`, `day-end`, `handoff`,
`peer-review`, `gap-fill`, `lock-status`, `team-status`, `tools/locks.py`, `tools/team.py`, `tools/team-init.py`)
are **original work written for this repository in the CCGS skill format**. No text or code was copied from the
sources below. They were surveyed (2026-10-18) to decide topic coverage; where a project uses a permissive licence
its notice is reproduced here as a courtesy, and if any passage is ever copied in the future the notice must be kept.

Base framework: Claude Code Game Studios by Donchitos (see `LICENSE`).

| Source | Licence (GitHub API, 2026-10-18) | Use in this repo |
|---|---|---|
| EpicGames/unreal-engine-skills-for-claude-code-plugin (https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) | MIT | Surveyed only. Recommended as an optional install, NOT bundled: it drives the editor over Unreal MCP, which the vendor documents for UE 5.8 (this project supports UE 5.7.4 and UE 5.8.4). |
| quodsoler/unreal-engine-skills (https://github.com/quodsoler/unreal-engine-skills) | MIT | Topic coverage survey (31 UE C++ skills, targets UE 5.8). Not copied; our skills target UE 5.7.4 and UE 5.8.4 and the CCGS format. |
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

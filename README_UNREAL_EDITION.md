# CCGS_Unreal_v2 — Unreal Engine edition

Overlay **2.0.0** on Claude Code Game Studios (MIT).  
CCGS_Unreal_v2 is a local studio on a PC: it builds games in Unreal Engine, it does not run in the browser, and it does not carry the computer's identity or private data.  
Pinned engines: **Unreal Engine 5.7.4** and **Unreal Engine 5.8.4**, both fully supported (owner decision 2026-11-16). The project picks the line in `project.yaml` (`engine.version` "5.7" or "5.8").
Active roster of this edition: 39 agents and 557 skills, including 109 slash commands.

## What is new in this Unreal Engine edition

1. **UE agents active:** `unreal-specialist`, `ue-blueprint-specialist`, `ue-gas-specialist`, `ue-replication-specialist`, `ue-umg-specialist`.
2. **+37 knowledge skills** for the agents:
   - 6 engine `ue-*` skills from [awesome-gamedev-agent-skills v2.0.0](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (Apache-2.0): blueprints, C++ gameplay, Enhanced Input, behavior trees, Niagara, packaging
   - 2 studio: `ue-bp-cpp-boundary`, `ue-cpp-conventions`
   - 15 `disc-*` (disciplines), 9 `genre-*`, 5 `wf-*` (publishing/prototype workflows)
3. This edition runs on Unreal Engine 5.7.4 and 5.8.4. It does not contain the Godot tree.
4. `project.yaml` → `engine.name: Unreal`, `version: "5.7"` (or `"5.8"`), `edition: Unreal_v2`.

Import map: [`docs/UE_SKILLS_IMPORTED.md`](docs/UE_SKILLS_IMPORTED.md).

## A new game in 6 steps

The kit (this folder) and the game project (`.uproject`) sit next to each other in separate folders; one project per engine line (content saved in 5.8 will not open in 5.7). Engine and project paths go only into `project.local.yaml` (gitignored) or the variables `UE_ROOT_5_7` / `UE_ROOT_5_8`.

1. **Session:** open this folder as the Claude Code session root and run `/start` (idea → `/brainstorm`, then `/setup-engine`).
2. **Unreal project:** `python tools/ue_run.py new --name MojaGra --dir <folder next to the kit>/MojaGra --engine 5.7` (or `5.8`), then write into `project.local.yaml`:
   ```yaml
   engine:
     project_5_7: <folder>/MojaGra/MojaGra.uproject
     path_5_7: <UE 5.7 install directory>
   ```
   Check: `python tools/ue_engine_path.py`.
3. **Compile and start map:** `python tools/ue_run.py build`, then `python tools/ue_run.py python --script <folder>/MojaGra/Scripts/ccgs_make_start_level.py`.
4. **Design and stories:** `/design-system` → `/create-stories` → `/dev-story` (agents load skills through `owners`; the index is in English: `python tools/skill_index.py "build the game"`).
5. **Tests and preview:** `python tools/ue_run.py test --filter MojaGra`, screenshot for evidence: `python tools/ue_run.py shot --map /Game/Maps/L_Start --copy-to production/qa/evidence/<story>/01-start.png`.
6. **Package:** `python tools/ue_run.py package --out <package folder>`, then `python tools/ue_run.py launch --archive <package folder>` (the game must load the map).

On 5.8.4 an agent can also drive the editor through the built-in MCP server: `python tools/ue_run.py mcp --port 8000 --write .mcp.json` and start the editor with `-ModelContextProtocolStartServer` (details: `docs/UNREAL-MCP-58.md`). Work journal and locks: `python tools/team.py …`, `python tools/locks.py …`, `python tools/toolchain.py …`.

## Source assets (KEEP)

Do not create C++/BP/uassets/meshes from scratch when they already exist in SourceArt or KEEP. Packed demos = KEEP source; do not mount cooked content as the core. Local-first rules — large packs stay on the user's disk.

## Third-party licenses

- License: MIT — `LICENSE`
- Imported awesome-gamedev skills: Apache-2.0 — `docs/third-party-licenses/LICENSE-awesome-gamedev-agent-skills-Apache-2.0.txt` + `NOTICE-…`
- This overlay is not "ready to sell" without its own brand/EULA (see the earlier Godot audit — the same "Claude" trademark risks).

## Tests

```bash
python3 -m unittest discover -s tools -p 'test_*.py' -q
```

The test catalog (`CCGS Skill Testing Framework/catalog.yaml`) counts the active roster: 39 agents and 557 skills.

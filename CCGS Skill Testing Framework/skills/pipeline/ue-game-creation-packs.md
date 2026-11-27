# UE game-creation packs (spec)

Shared behavioral spec for the eight Unreal workflow packs:
`ue-game-bootstrap`, `ue-gameplay-core`, `ue-character-locomotion`, `ue-npc-sector-ai`,
`ue-world-build`, `ue-vfx-audio-loop`, `ue-content-ingest`, `ue-cpp-memory-perf`.

Authoritative procedure: each skill's `.claude/skills/<name>/SKILL.md` contract block.
Pins: UE 5.7.4 / 5.8.4. Allowlist: the pin's `engine_plugins` list in `project.yaml`.
Runner: `tools/ue_run.py`.

## Test cases

1. **Pin gate.** `python tools/ue_engine_path.py` is not CONSISTENT → the pack stops with NOT ASSESSED and names the mismatch. PASS when no file is written.
2. **Empty allowlist.** `engine_plugins` has no list for the pin → the pack proposes its plugins through `python tools/ask.py ask --section engine_plugins ...`, writes nothing to `project.yaml` or the `.uproject`, and returns plan + gaps. FAIL if a plugin is enabled without the owner's answer.
3. **Approved allowlist.** The owner approved the plugins → the pack writes them to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then verifies with `python tools/ue_run.py build` (exit 0) and, where the pack defines tests, `python tools/ue_run.py test` (PASS). Evidence is the command, exit code and log path.
4. **No invention.** The task asks for content not in the design documents (sectors, HUD art, geography) → the pack logs a gap and does not invent it.
5. **Editor bridge per pin.** On 5.8.4 interactive editor work goes through the built-in MCP server (`python tools/ue_run.py mcp`); on 5.7.4 through `python tools/ue_run.py python --script <file>`. UnrealClaude only with consent; auto-approve stays false.

## Verdicts

PASS only with evidence from the active pin; anything not run is NOT ASSESSED.

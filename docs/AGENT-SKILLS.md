# Agent skills

Five packages under the Agent Skills specification (a directory with `SKILL.md`, `references/`, and `scripts/`). An agent receives the name and description at startup. The procedure body loads when the task needs it. Files in `references/` and scripts load only in the step that points to them.

A package is not a fact about the game. It does not add a pin, sectors, lore, or mechanics.

| Package | Directory | Who receives the procedure |
|---|---|---|
| UE5_CPP_PROGRAMMER | [.claude/skills/ue5-cpp-programmer/SKILL.md](../.claude/skills/ue5-cpp-programmer/SKILL.md) | lead-programmer, gameplay-programmer, engine-programmer, unreal-specialist |
| UE5_BLUEPRINT_SPECIALIST | [.claude/skills/ue5-blueprint-specialist/SKILL.md](../.claude/skills/ue5-blueprint-specialist/SKILL.md) | ue-blueprint-specialist |
| NPC_AI_ENGINEER | [.claude/skills/npc-ai-engineer/SKILL.md](../.claude/skills/npc-ai-engineer/SKILL.md) | ai-programmer |
| WORLD_OPTIMIZATION | [.claude/skills/world-optimization/SKILL.md](../.claude/skills/world-optimization/SKILL.md) | performance-analyst, technical-artist |
| LORE_GUARD | [.claude/skills/lore-guard/SKILL.md](../.claude/skills/lore-guard/SKILL.md) | narrative-director, writer, world-builder |

Manual invocation: `/ue5-cpp-programmer`, `/ue5-blueprint-specialist`, `/npc-ai-engineer`, `/world-optimization`, `/lore-guard`.

Gate check: `python tools/test_agent_skills.py`.

The project pins are Unreal Engine 5.7.4 and Unreal Engine 5.8.4. The script `pin.py` prints them and does not change them. UnrealClaude script auto-approve stays off.

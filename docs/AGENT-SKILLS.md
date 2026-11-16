# Skille agentów

Siedem pakietów według specyfikacji Agent Skills (katalog ze `SKILL.md`, `references/` i `scripts/`). Agent dostaje nazwę i opis przy starcie. Treść procedury ładuje się, gdy zadanie jej dotyczy. Pliki w `references/` i skrypty ładują się dopiero w kroku, który je wskazuje.

Pakiet nie jest faktem o grze. Nie dodaje pinu, sektorów, lore ani mechanik.

| Pakiet | Katalog | Kto dostaje procedurę |
|---|---|---|
| UE5_CPP_PROGRAMMER | [.claude/skills/ue5-cpp-programmer/SKILL.md](../.claude/skills/ue5-cpp-programmer/SKILL.md) | lead-programmer, gameplay-programmer, engine-programmer, unreal-specialist |
| UE5_BLUEPRINT_SPECIALIST | [.claude/skills/ue5-blueprint-specialist/SKILL.md](../.claude/skills/ue5-blueprint-specialist/SKILL.md) | ue-blueprint-specialist |
| BLENDER_CITY_BUILDER | [.claude/skills/blender-city-builder/SKILL.md](../.claude/skills/blender-city-builder/SKILL.md) | art-director, level-designer, technical-artist |
| NPC_AI_ENGINEER | [.claude/skills/npc-ai-engineer/SKILL.md](../.claude/skills/npc-ai-engineer/SKILL.md) | ai-programmer |
| WORLD_OPTIMIZATION | [.claude/skills/world-optimization/SKILL.md](../.claude/skills/world-optimization/SKILL.md) | performance-analyst, technical-artist |
| LORE_GUARD | [.claude/skills/lore-guard/SKILL.md](../.claude/skills/lore-guard/SKILL.md) | narrative-director, writer, world-builder |
| WU GIEL_TESTING_PROTOCOL | [.claude/skills/wugiel-testing-protocol/SKILL.md](../.claude/skills/wugiel-testing-protocol/SKILL.md) | wugiel |

Wywołanie ręczne: `/ue5-cpp-programmer`, `/ue5-blueprint-specialist`, `/blender-city-builder`, `/npc-ai-engineer`, `/world-optimization`, `/lore-guard`, `/wugiel-testing-protocol`.

Sprawdzenie bramek: `python tools/test_agent_skills.py`.

Piny projektu to Unreal Engine 5.7.4 i Unreal Engine 5.8.4. Skrypt `pin.py` wypisuje je i nie zmienia. Auto-approve skryptów UnrealClaude zostaje wyłączone.

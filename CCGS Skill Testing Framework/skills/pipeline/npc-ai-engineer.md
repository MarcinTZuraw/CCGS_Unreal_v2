# Spec: /npc-ai-engineer (NPC_AI_ENGINEER)

**Kontrakt:** Procedura AI NPC. Ścieżka audio bez pliku uzgodnienia w `production/agreements/` jest odmową.

**Źródło skilla:** `.claude/skills/npc-ai-engineer/SKILL.md`

## Przypadki
1. Ścieżka poza prefiksami audio kończy się kodem 0.
2. `design/audio/` bez `--agreement` kończy się kodem 1.
3. Uzgodnienie jest istniejącym plikiem pod `production/agreements/`.
4. Pakiet nie dodaje postaci, której nie ma w zatwierdzonym stanie.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

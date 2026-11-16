# Spec: /ue5-cpp-programmer (UE5_CPP_PROGRAMMER)

**Kontrakt:** Procedura C++ dla pinów UE 5.7.4 i UE 5.8.4. Nie edytuje `design/narrative/`. Nie zmienia pinu. Brak opisu zachowania jest luką.

**Źródło skilla:** `.claude/skills/ue5-cpp-programmer/SKILL.md`

## Przypadki
1. `scripts/pin.py` wypisuje piny Unreal Engine 5.7.4 i 5.8.4 oraz linię projektu i kończy się kodem 0.
2. Zapis do `design/narrative/` jest odmową granicy, nie edycją.
3. Brakujący mechanizm idzie w lukę, nie w nową klasę.
4. Kompilacja przez UnrealClaude czeka na zgodę. Auto-approve zostaje wyłączone.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

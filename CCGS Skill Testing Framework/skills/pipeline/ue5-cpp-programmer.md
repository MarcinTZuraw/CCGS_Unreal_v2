# Spec: /ue5-cpp-programmer (UE5_CPP_PROGRAMMER)

**Kontrakt:** Procedura C++ dla pinu UE 5.8. Nie edytuje `design/narrative/`. Nie zmienia pinu. Brak opisu zachowania jest luką.

**Źródło skilla:** `.claude/skills/ue5-cpp-programmer/SKILL.md`

## Przypadki
1. `scripts/pin.py` wypisuje Unreal Engine 5.8 i kończy się kodem 0.
2. Zapis do `design/narrative/` jest odmową granicy, nie edycją.
3. Brakujący mechanizm idzie w lukę, nie w nową klasę.
4. Kompilacja przez UnrealClaude czeka na zgodę. Auto-approve zostaje wyłączone.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

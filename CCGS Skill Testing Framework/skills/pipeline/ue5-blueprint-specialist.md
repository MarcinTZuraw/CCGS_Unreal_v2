# Spec: /ue5-blueprint-specialist (UE5_BLUEPRINT_SPECIALIST)

**Kontrakt:** Procedura grafu Blueprint. Nie tworzy assetu bez źródła. `bAutoApproveScripts` zostaje `false`.

**Źródło skilla:** `.claude/skills/ue5-blueprint-specialist/SKILL.md`

## Przypadki
1. `scripts/consent.py` kończy się kodem 0, gdy auto-approve jest wyłączone.
2. Zmiana grafu czeka na zgodę użytkownika.
3. Klasa C++ potrzebna grafowi idzie do pakietu UE5_CPP_PROGRAMMER.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

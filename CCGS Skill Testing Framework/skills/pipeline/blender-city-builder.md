# Spec: /blender-city-builder (BLENDER_CITY_BUILDER)

**Kontrakt:** Procedura mapy i miasta w Blenderze. Osiem sektorów jest zakresem działu. Skrypt odmawia listy sektorów.

**Źródło skilla:** `.claude/skills/blender-city-builder/SKILL.md`

## Przypadki
1. `scripts/scope.py` wypisuje misję działu i kończy się kodem 0.
2. `scripts/scope.py --list-sectors` kończy się kodem 1 i nie wypisuje nazw sektorów.
3. Blender spoza statusu `ready` jest luką do producenta, nie gotowym meshem.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

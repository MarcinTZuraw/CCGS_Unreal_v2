# Spec: /world-optimization (WORLD_OPTIMIZATION)

**Kontrakt:** Liczba wydajności pochodzi z istniejącego pliku pomiaru. Bez pliku skrypt kończy się kodem 2.

**Źródło skilla:** `.claude/skills/world-optimization/SKILL.md`

## Przypadki
1. Brak `--source` kończy się kodem 2.
2. Brakujący plik kończy się kodem 1.
3. Istniejący plik kończy się kodem 0 i każe cytować liczby tylko z niego.
4. Pakiet nie edytuje cudzej mapy ani kodu.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

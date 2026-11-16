# Spec: /wugiel-testing-protocol (WU GIEL_TESTING_PROTOCOL)

**Kontrakt:** Raport WuGieL ma scenariusz, defekt i dokładnie cztery propozycje. Adresatami są trzej członkowie dyrekcji. Bez `--write` skrypt nic nie zapisuje.

**Źródło skilla:** `.claude/skills/wugiel-testing-protocol/SKILL.md`

## Przypadki
1. Trzy propozycje kończą się kodem 1.
2. Cztery propozycje bez `--write` kończą się kodem 0 i nie tworzą pliku `WG-*.json`.
3. `--write` woła `python tools/team.py wugiel report`.
4. Raport nie idzie do programistów ani do `qa-lead`. WuGieL nie edytuje plików produktu.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

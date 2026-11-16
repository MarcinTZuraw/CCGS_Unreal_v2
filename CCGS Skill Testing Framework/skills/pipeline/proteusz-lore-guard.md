# Spec: /lore-guard (LORE_GUARD)

**Kontrakt:** Zapis lore albo `design/narrative/` bez źródła jest odmową. Pakiet nie zawiera tekstu kanonu.

**Źródło skilla:** `.claude/skills/lore-guard/SKILL.md`

## Przypadki
1. Ścieżka lore bez `--source` kończy się kodem 1.
2. `--source user` albo istniejący plik kończy się kodem 0.
3. Ścieżka spoza lore kończy się kodem 0.
4. Propozycja luki nie jest tekstem lore i nie zamyka luki.

## Testy automatyczne (bez LLM)
`python tools/test_agent_skills.py`

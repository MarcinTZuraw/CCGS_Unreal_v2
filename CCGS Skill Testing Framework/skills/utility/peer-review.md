# Spec: /peer-review (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Wzajemny nadzór: rekord RV-* kierowany wg hierarchii (reviewer w górę + peer boczny), z listą kontrolną i dowodami.

**Źródło skilla:** `.claude/skills/peer-review/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **new:** `team.py review new` bierze reviewera i peer_reviewera z `hierarchy.json`; oba dostają wiadomość.
2. **do:** pole listy zaznaczone tylko z dowodem (plik:linia, wynik testu); brak dowodu → niezaznaczone z powodem.
3. **Własna praca:** autor nie może recenzować siebie; peer nie jest bezpośrednim podwładnym autora.
4. **Brak możliwości oceny:** `NOT ASSESSED — <powód>` + luka, nie akceptacja.
5. **Spór:** eskalacja do wspólnego przełożonego.
6. **list:** pozycje starsze niż 1 dzień oznaczone jako zaległe.

## Kryteria statyczne
- frontmatter: `name: peer-review`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

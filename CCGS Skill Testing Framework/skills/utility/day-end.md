# Spec: /day-end (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Dziennik (done/decision/blocker/next), zwolnienie lub przekazanie blokad, pamięć na jutro (`team.py memory --date <jutro>`), indeks.

**Źródło skilla:** `.claude/skills/day-end/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **Ścieżka główna:** wpisy w dzienniku z faktów (git diff), `release` własnych blokad, `memory --date`, `index`.
2. **Praca niedokończona:** blokada przekazana przez `/handoff` albo odnowiona z krótkim TTL + wpis `next` z nazwą pliku.
3. **Cudza blokada:** nie jest zwalniana; wiadomość do właściciela (`--force` tylko lead po wygaśnięciu, z wpisem w dzienniku).
4. **`--all-agents`:** tylko producer/lead; pętla po agentach z blokadą lub otwartą pozycją.
5. Nie commituje; nie pisze poza `production/`.

## Kryteria statyczne
- frontmatter: `name: day-end`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

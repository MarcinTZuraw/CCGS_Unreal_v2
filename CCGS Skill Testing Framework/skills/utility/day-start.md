# Spec: /day-start (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Wczytuje `production/memory/previous-day.md`, workspace i skrzynkę agenta, blokady, otwarte luki/handoffy/review; zapisuje plan dnia w dzienniku.

**Źródło skilla:** `.claude/skills/day-start/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **Ścieżka główna:** `/day-start as:gameplay-programmer` → `locks.py gc`, `team.py memory`, odczyt pamięci, inbox, blokady; wpis `--kind next` z planem.
2. **Brak poprzedniego dnia:** pamięć ma `source_journal: none` → skill pisze „no previous day on record”, nic nie zmyśla.
3. **Brakujący plik:** raportuje `NOT READ — file missing` zamiast pomijać.
4. **Bloker cudzy:** wysyła `team.py msg` do właściciela; nieusuwalny → do przełożonego (nie przeskakuje szczebla).
5. **Agent spoza hierarchii:** `hierarchy.json` oznacza go `inferred`, powstaje luka GAP.

6. **Pamięć:** `days_since_source` w nagłówku; przy > 1 linia `NOTE` — nie traktuj jako stanu bieżącego.

## Kryteria statyczne
- frontmatter: `name: day-start`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

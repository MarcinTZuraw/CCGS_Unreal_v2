# Spec: /gap-fill (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Wykrywa brakujące dane na każdym szczeblu (dyrektorzy, leady, specjaliści, system zespołu), zapisuje luki z właścicielem i śledzi je; niczego nie zmyśla.

**Źródło skilla:** `.claude/skills/gap-fill/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **Ścieżka główna:** skan wg szczebli, `team.py gap add --level … --owner … --by … --title … --need …`; właściciel dostaje wiadomość.
2. **Duplikat:** najpierw `gap list`, nie dubluje.
3. **Wymaga decyzji człowieka:** zostaje otwarta i trafia do użytkownika jako pytanie.
4. **Niemożliwy odczyt:** `NOT ASSESSED — <input>` (nie „brak luk”).
5. **Zamknięcie:** `gap set <id> filled --source user|<istniejąca-ścieżka>` albo `wontfill` z powodem. Propozycja (`gap propose`) nie zamyka luki.
6. **Godot:** ścieżki silnikowe wg `.claude/rules/team-protocol-godot.md` (`docs/engine-reference/godot/VERSION.md`).

## Kryteria statyczne
- frontmatter: `name: gap-fill`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

# Spec: /handoff (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Pełne przekazanie zadania: cel, kontekst, pliki, blokady, kryteria akceptacji, pytania otwarte — odbiorca kontynuuje bez pytań.

**Źródło skilla:** `.claude/skills/handoff/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **Ścieżka główna:** `/handoff to:<agent> task:<id>` → `team.py handoff new` tworzy `production/handoffs/HO-*.md` z szablonu i wiadomość w inboxie odbiorcy.
2. **Odbiorca spoza ścieżki hierarchii:** wymaga nazwy leada w handoffie (reguła koordynacji 1).
3. **Pusta sekcja:** niedopuszczalna — „none” z powodem albo `/gap-fill`.
4. **Blokady:** zwolnione dopiero po akceptacji odbiorcy (`handoff set <id> accepted`).
5. **Strona odbiorcy:** `accepted`/`rejected` (powód) → praca → `done` + powiadomienie nadawcy.

6. **Odbiorca nieznany:** `handoff new` kończy się kodem 2; kolizja nazwy pliku → sufiks `-N`.

## Kryteria statyczne
- frontmatter: `name: handoff`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

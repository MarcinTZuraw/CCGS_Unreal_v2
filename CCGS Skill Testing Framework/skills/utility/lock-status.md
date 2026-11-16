# Spec: /lock-status (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Pokazuje blokady: kto, do kiedy, wygasłe, konflikty; sprząta tylko wygasłe.

**Źródło skilla:** `.claude/skills/lock-status/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **Bez argumentu:** `locks.py list` i `list --all` (z EXPIRED).
2. **`gc`:** najpierw `gc --dry-run`, potem `gc`; usuwa wyłącznie wygasłe.
3. **Flagi:** wygasa < 15 min, EXPIRED, właściciel bez wpisu dziś, CORRUPT.
4. **Cudza blokada:** nigdy nie zwalnia; sugeruje wiadomość/handoff/`--force` (lead, martwy właściciel).
5. Model: haiku, tylko odczyt (+gc).

6. **Hook `guard-bash` (v1.1):** `find -delete`, `find -exec rm`, `xargs rm` zablokowane; `git branch -d`, treść commita ze słowem `del`, `except … as e:` przepuszczone.
7. **Nazwa blokady:** wielkość liter i NFC nie tworzą duplikatów; półzapisana blokada młodsza niż 10 s = konflikt.

## Kryteria statyczne
- frontmatter: `name: lock-status`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

# Spec: /team-status (moduł dziennik-prac, TEAM-SYSTEM-SPEC v1)

**Kontrakt:** Pulpit zespołu: aktywność dziennika, blokady, handoffy, review, luki, nieprzeczytane skrzynki, milczący agenci.

**Źródło skilla:** `.claude/skills/team-status/SKILL.md` (1:1 z kitu referencyjnego). Narzędzia: `tools/team.py`, `tools/locks.py` (Python stdlib). Format danych: `docs/TEAM-SYSTEM-SPEC.md`.

## Przypadki
1. **Ścieżka główna:** `team.py status` + `locks.py list` + odczyt dziennika i pamięci (NOT READ gdy brak).
2. **`department:<lead>`:** zawęża do leada i jego podwładnych z `hierarchy.json`.
3. **Raport:** < 30 linii; handoffy > 2 dni, review > 1 dzień, luki wg szczebli, jedna najpilniejsza rzecz dla leada.
4. Tylko odczyt.

5. **`team.py validate`:** cykle, nieistniejący agent/skill, `reports_to` ≠ 1 wpis, `peer_reviewer` = `reviewer`/autor/bezpośredni podwładny → kod 1.
6. **`.guard-heartbeat`:** status pokazuje, kiedy działał lock-guard ("never" = hook niepodpięty).

## Kryteria statyczne
- frontmatter: `name: team-status`, `user-invocable: true`, `allowed-tools` zawiera tylko `python tools/{team,locks}.py` (+ python3/py) i narzędzia Read/Write; brak `Bash(*)`.
- Wymaga identyfikacji agenta (`as:<agent>` / `CCGS_AGENT` / domyślnie `producer`).
- Czyta/pisze wyłącznie w `production/` (wyjątek: skille `gap-fill`/`handoff` czytają ścieżki projektu).

## Testy automatyczne (bez LLM)
`python tools/test_locks.py` oraz `python tools/test_team_flow.py` (w module `dziennik-prac/`). Zachowanie skilla w sesji Claude Code **nie było testowane**.

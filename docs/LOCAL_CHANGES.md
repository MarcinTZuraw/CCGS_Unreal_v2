# LOCAL_CHANGES — lokalne zmiany względem upstream 1.1.3 (Godot)

Cel: po aktualizacji upstream (`UPGRADING.md`) odtworzyć nakładkę. Wszystko poniżej jest dodatkiem lub jawnie opisaną modyfikacją.

| Warstwa | Pliki | Jak odtworzyć |
|---|---|---|
| Godot-only | `_wylaczone_agenci/`, czyszczenie Unity/Unreal (lista w `README_GODOT_EDITION.md`) | po merge przenieś nowe pliki Unity/Unreal do `_wylaczone_agenci/` |
| Skille wiedzy | `.claude/skills/gd-*`, `docs/THIRD_PARTY_SKILLS.md`, `docs/third-party-licenses/` | skopiuj katalogi (nie kolidują z upstream) |
| Zespół | moduł `dziennik-prac` (`DZIENNIK_PRAC_modul.zip`): `tools/`, 7 skilli, 2 hooki, reguła; `production/team/hierarchy.json` (własna) | `bash install.sh <projekt>`; potem `python tools/team-init.py` ; scal wpisy hooków w `settings.json` |
| Sekcja stanowiska w agentach | blok `<!-- DZIENNIK-PRACY:BEGIN/END -->` w 44 plikach agentów | generowany z hierarchy.json — po merge odtwórz |
| Bezpieczeństwo | `.claude/hooks/guard-paths.*`, `.claude/security/protected-paths.txt`, skill `safe-delete`, `deny`/`allow` w `settings.json`, `tests/security/` | skopiuj + scal `settings.json` (wpis PreToolUse guard-paths jako pierwszy) |
| Język | `.claude/rules/polish.md`, sekcje w `CLAUDE.md` | skopiuj |
| Testy skilli | wpisy w `catalog.yaml` (gd-*, team, safe-delete), specyfikacje w `skills/utility/` i `skills/reference/` | scal katalog |

Testy nakładki: `python tools/test_locks.py && python tools/test_team_flow.py && python tests/security/test_guard_paths.py`.

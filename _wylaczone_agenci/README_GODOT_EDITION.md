# CCGS — edycja tylko dla Godota (README_GODOT_EDITION.md)

Baza: upstream Claude Code Game Studios **v1.1.3** (commit `be8993b`, licencja MIT,
https://github.com/Donchitos/Claude-Code-Game-Studios). Edycja do pracy wyłącznie w **Godot 4.6**
(wersja zgodna z `docs/engine-reference/godot/VERSION.md`).

## Co zmieniono
- Silnik przypięty do Godota: `project.yaml` (`engine.name: Godot`, `version: 4.6`), `CLAUDE.md`, `.claude/docs/technical-preferences.md`.
  Język (GDScript / C#), rendering i fizykę ustawia `/setup-engine`.
- 10 agentów Unreal/Unity przeniesiono z `.claude/agents/` do `_wylaczone_agenci/agents/` (nic nie skasowano).
  Razem z nimi: `docs/engine-reference/{unity,unreal}` -> `_wylaczone_agenci/engine-reference/`,
  specyfikacje testów -> `_wylaczone_agenci/skill-tests/` (w tym usunięte przypadki testowe Unity/Unreal).
- Odwołania do przeniesionych agentów usunięto z dokumentów, skilli i `catalog.yaml`; routing idzie do `godot-*` lub agentów neutralnych.
- `Bash(git *)` w `settings-local-template.md` zawężono do `git status/diff/log`. Poprawki bezpieczeństwa 1.1.3 (`settings.json` deny) bez zmian.
- Liczba agentów: 49 -> 39 (po wyłączeniu) -> **44** (v2: +5 agentów Godot, patrz niżej).

## v2: nowi agenci Godot (luki w cyklu życia; macierz: `docs/GODOT-COVERAGE-MATRIX.md`)
- `godot-build-export-engineer` — export_presets, szablony eksportu, headless CI (gdUnit4), platformy.
- `godot-performance-specialist` — profilowanie Godot (Monitors/Profiler), draw calls, fizyka, budżety.
- `godot-asset-pipeline-specialist` — import zasobów (.import, tekstury, audio, glTF), konwencje assets/.
- `godot-ui-specialist` — Control/Theme/kontenery, focus/nawigacja, UI i lokalizacja (`specialists.ui`).
- `godot-multiplayer-specialist` — High-level Multiplayer API, @rpc, Spawner/Synchronizer, autorytatywny serwer.
Wpięci w: skille (team-ui, team-release, team-polish, dev-story), roster, quick-start, catalog.yaml, coordination-rules, model-tiers, effects-map.

## v2: czyszczenie Unity/Unreal (edycja wyłącznie Godot)
Usunięto gałęzie Unity/Unreal z skilli ogólnych, hooków, reguł, szablonów, dokumentów i specyfikacji testów (usunięte przypadki testowe dopisano do `_wylaczone_agenci/skill-tests/usuniete_przypadki_testowe.md`). Zostawiono: historyczne `CHANGELOG.md`, `UPGRADING.md`, komentarz w `migrate-v1-config.sh`, wzmianka o odrzucaniu cudzych konceptów w `godot-specialist`, `_wylaczone_agenci/`.
Pliki zmienione (w tym czyszczenie i okablowanie):

- `.claude/agents/godot-specialist.md`
- `.claude/agents/qa-tester.md`
- `.claude/docs/agent-roster.md`
- `.claude/docs/code-root-resolution.md`
- `.claude/docs/coding-standards.md`
- `.claude/docs/coordination-rules.md`
- `.claude/docs/directory-structure.md`
- `.claude/docs/effects-map.md`
- `.claude/docs/hooks-reference/pre-commit-code-quality.md`
- `.claude/docs/model-tiers.md`
- `.claude/docs/quick-start.md`
- `.claude/docs/rules-reference.md`
- `.claude/docs/run-and-observe.md`
- `.claude/docs/settings-local-template.md`
- `.claude/docs/technical-preferences.md`
- `.claude/docs/templates/architecture-decision-record.md`
- `.claude/docs/templates/game-concept.md`
- `.claude/docs/templates/interaction-pattern-library.md`
- `.claude/docs/templates/pitch-document.md`
- `.claude/docs/templates/project-stage-report.md`
- `.claude/docs/templates/technical-design-document.md`
- `.claude/docs/workflow-catalog.yaml`
- `.claude/hooks/detect-gaps.sh`
- `.claude/hooks/session-start.sh`
- `.claude/hooks/validate-assets.sh`
- `.claude/hooks/validate-commit.sh`
- `.claude/hooks/yaml-helper.sh`
- `.claude/rules/ai-code.md`
- `.claude/rules/data-files.md`
- `.claude/rules/engine-code.md`
- `.claude/rules/gameplay-code.md`
- `.claude/rules/network-code.md`
- `.claude/rules/shader-code.md`
- `.claude/rules/test-standards.md`
- `.claude/rules/ui-code.md`
- `.claude/scripts/project-coherence.sh`
- `.claude/skills/architecture-decision/references/5-generate.md`
- `.claude/skills/architecture-review/references/3-traceability.md`
- `.claude/skills/architecture-review/references/5-engine.md`
- `.claude/skills/architecture-review/references/9-handoff.md`
- `.claude/skills/asset-audit/SKILL.md`
- `.claude/skills/brainstorm/SKILL.md`
- `.claude/skills/bug-report/SKILL.md`
- `.claude/skills/code-review/SKILL.md`
- `.claude/skills/content-audit/SKILL.md`
- `.claude/skills/create-epics/SKILL.md`
- `.claude/skills/day-one-patch/SKILL.md`
- `.claude/skills/design-review/SKILL.md`
- `.claude/skills/dev-story/CONTRACT.md`
- `.claude/skills/dev-story/SKILL.md`
- `.claude/skills/dev-story/references/3-route.md`
- `.claude/skills/dev-story/references/4-implement.md`
- `.claude/skills/dev-story/references/6-collect.md`
- `.claude/skills/gate-check/CONTRACT.md`
- `.claude/skills/gate-check/references/3-run-gate-check.md`
- `.claude/skills/gate-check/references/gate-polish.md`
- `.claude/skills/gate-check/references/gate-pre-production.md`
- `.claude/skills/localize/SKILL.md`
- `.claude/skills/project-stage-detect/SKILL.md`
- `.claude/skills/prototype/references/3-choose-path.md`
- `.claude/skills/reverse-document/SKILL.md`
- `.claude/skills/security-audit/SKILL.md`
- `.claude/skills/settings/SKILL.md`
- `.claude/skills/setup-engine/SKILL.md`
- `.claude/skills/setup-engine/references/12-output-summary.md`
- `.claude/skills/setup-engine/references/2-guided-mode.md`
- `.claude/skills/setup-engine/references/3-version.md`
- `.claude/skills/setup-engine/references/4-claude-md-stack.md`
- `.claude/skills/setup-engine/references/5-technical-preferences.md`
- `.claude/skills/setup-engine/references/5.5-project-yaml.md`
- `.claude/skills/setup-engine/references/6-knowledge-gap.md`
- `.claude/skills/setup-engine/references/7-reference-docs.md`
- `.claude/skills/setup-engine/references/7.5-scaffold.md`
- `.claude/skills/setup-engine/references/godot-language-config.md`
- `.claude/skills/smoke-check/references/1-detect-setup.md`
- `.claude/skills/smoke-check/references/2-run-tests.md`
- `.claude/skills/smoke-check/references/5-report.md`
- `.claude/skills/soak-test/SKILL.md`
- `.claude/skills/start/SKILL.md`
- `.claude/skills/team-audio/SKILL.md`
- `.claude/skills/team-combat/SKILL.md`
- `.claude/skills/team-polish/SKILL.md`
- `.claude/skills/team-release/SKILL.md`
- `.claude/skills/team-ui/SKILL.md`
- `.claude/skills/test-evidence-review/SKILL.md`
- `.claude/skills/test-flakiness/SKILL.md`
- `.claude/skills/test-helpers/SKILL.md`
- `.claude/skills/test-setup/SKILL.md`
- `.claude/skills/test-setup/references/1-detect.md`
- `.claude/skills/test-setup/references/2-plan.md`
- `.claude/skills/test-setup/references/3-directories.md`
- `.claude/skills/test-setup/references/4-ci.md`
- `.claude/skills/test-setup/references/6-summary.md`
- `.claude/statusline.sh`
- `.gitignore`
- `CCGS Skill Testing Framework/CLAUDE.md`
- `CCGS Skill Testing Framework/README.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-csharp-specialist.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-specialist.md`
- `CCGS Skill Testing Framework/agents/operations/localization-lead.md`
- `CCGS Skill Testing Framework/agents/specialists/technical-artist.md`
- `CCGS Skill Testing Framework/agents/specialists/tools-programmer.md`
- `CCGS Skill Testing Framework/agents/specialists/ui-programmer.md`
- `CCGS Skill Testing Framework/catalog.yaml`
- `CCGS Skill Testing Framework/quality-rubric.md`
- `CCGS Skill Testing Framework/skills/analysis/asset-audit.md`
- `CCGS Skill Testing Framework/skills/analysis/content-audit.md`
- `CCGS Skill Testing Framework/skills/analysis/security-audit.md`
- `CCGS Skill Testing Framework/skills/analysis/tech-debt.md`
- `CCGS Skill Testing Framework/skills/analysis/test-evidence-review.md`
- `CCGS Skill Testing Framework/skills/analysis/test-flakiness.md`
- `CCGS Skill Testing Framework/skills/pipeline/dev-story.md`
- `CCGS Skill Testing Framework/skills/team/team-ui.md`
- `CCGS Skill Testing Framework/skills/utility/setup-engine.md`
- `CCGS Skill Testing Framework/skills/utility/smoke-check.md`
- `CCGS Skill Testing Framework/skills/utility/soak-test.md`
- `CCGS Skill Testing Framework/skills/utility/start.md`
- `CCGS Skill Testing Framework/skills/utility/test-helpers.md`
- `CCGS Skill Testing Framework/skills/utility/test-setup.md`
- `CHANGELOG.md`
- `CLAUDE.md`
- `README.md`
- `UPGRADING.md`
- `docs/CLAUDE.md`
- `docs/WORKFLOW-GUIDE.md`
- `docs/engine-reference/README.md`
- `docs/skill-flow-diagrams.md`
- `project.yaml`

Pliki nowe:

- `.claude/agents/godot-asset-pipeline-specialist.md`
- `.claude/agents/godot-build-export-engineer.md`
- `.claude/agents/godot-multiplayer-specialist.md`
- `.claude/agents/godot-performance-specialist.md`
- `.claude/agents/godot-ui-specialist.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-asset-pipeline-specialist.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-build-export-engineer.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-multiplayer-specialist.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-performance-specialist.md`
- `CCGS Skill Testing Framework/agents/engine/godot/godot-ui-specialist.md`
- `README_GODOT_EDITION.md`
- `_wylaczone_agenci/skill-tests/usuniete_przypadki_testowe.md`
- `docs/GODOT-COVERAGE-MATRIX.md`

## v3: skille Godot, system zespołu „Dziennik prac”, twarde reguły bezpieczeństwa
**Wersja v3 = 44 agentów, 141 skilli (84 komendy slash + 57 skilli wiedzy `gd-*`).**

### 57 skilli wiedzy Godot 4.6 (`.claude/skills/gd-*`)
Tylko do odczytu (`user-invocable: false`), przypisane do agentów hierarchii (`owners` w frontmatterze). Źródła i licencje w pliku (`source`, `license`) oraz w `docs/THIRD_PARTY_SKILLS.md`; teksty licencji MIT i Apache-2.0 (z NOTICE) w `docs/third-party-licenses/`. Specyfikacja zbiorcza testów: `CCGS Skill Testing Framework/skills/reference/gd-knowledge-skills.md` (kategoria `reference`).

### System zespołu `dziennik-prac` (TEAM-SYSTEM-SPEC v1.1, `docs/TEAM-SYSTEM-SPEC.md`)
Ten sam moduł (pliki kitu referencyjnego) działa w wersji Godot i Unreal. Opis: `docs/TEAM-SYSTEM.md`, reguła `.claude/rules/team-protocol.md`, nakładka Godot `.claude/rules/team-protocol-godot.md`.
- Hierarchia: `production/team/hierarchy.json` (44 agentów: tier 1/2/3, reports_to, reviewer, peer_reviewer, owns); widok `docs/HIERARCHIA-AGENTOW.md`.
- Narzędzia (Python stdlib): `tools/locks.py` (blokady `production/locks/*.lock`, TTL), `tools/team.py` (dziennik, pamięć, wiadomości, handoff, review, luki), `tools/team-init.py` (bootstrap, idempotentny); launchery `tools/{team,locks}.{sh,ps1}`.
- Hooki: `lock-guard.sh` (PreToolUse Write/Edit/MultiEdit; `CCGS_LOCK_MODE=block|warn|require|off`), `team-start.sh` (SessionStart: banner + pamięć poprzedniego dnia).
- Skille: `/day-start /day-end /handoff /peer-review /gap-fill /lock-status /team-status`; każdy agent ma w pliku sekcję „Stanowisko w hierarchii” (zakres, wejścia, wyjścia, kogo nadzoruje, kto nadzoruje).
- Testy: `python tools/test_locks.py`, `python tools/test_team.py`, `python tools/test_team_flow.py`; walidacja hierarchii: `python tools/team.py validate`.
- Edycje tylko w repo Godot (moduł w paczce pozostaje bez zmian): 3 linie specyficzne dla Unreal w `production/reviews/_TEMPLATE.md` i `docs/TEAM-SYSTEM.md` zastąpiono odpowiednikami Godot; reszta (skille `peer-review`, `gap-fill`, reguła `team-protocol.md`) bajt w bajt, z nakładką `team-protocol-godot.md`.
- Jedyna zmiana w kicie: `NAME_RE` w `tools/team.py` zgodny z §5.5 specyfikacji (tylko `a-z0-9-`). Mutex dziennika/GAP jest już w kicie v1.1.

### Bezpieczeństwo
- `.claude/hooks/guard-paths.{sh,py}` (PreToolUse: Bash, PowerShell, Read, Write, Edit, MultiEdit, Glob, Grep): blokuje polecenia kasujące; log `production/session-state/security.log`. Test: `python tests/security/test_guard_paths.py`.
- `settings.json`: nowe reguły `deny` (Remove-Item, del, rd/rmdir, rimraf, Clear-RecycleBin, robocopy /MIR|/PURGE, git clean, git branch -D, git checkout -- ., git restore .), `allow` tylko odczytowe `git status/diff/log/show` (żadnego `Bash(git *)`).
- Skill `/safe-delete`: przenosi do `_DO_USUNIECIA/` zamiast kasować.
- `CLAUDE.md`: uzupełniony stack (GDScript domyślnie, build/test, pipeline assetów), sekcje Bezpieczeństwo i Język; `.claude/rules/polish.md`; `VERSION.md`: najnowszy patch 4.6.3 (sprawdzony 2026-10-18).
- Opcjonalnie: lista chronionych lokalizacji w `.claude/security/protected-paths.txt` (domyślnie pusta; litera dysku lub prefiks ścieżki, jedna pozycja na linię) — guard blokuje wtedy każde odwołanie do nich.
- Rejestr narzędzi v1.2 (SPEC §17, wspólny z wersją Unreal): `production/toolchain.json`, `tools/toolchain.py` (1:1), reguła `.claude/rules/toolchain-protocol.md` (zastąpiła roboczy `asset-tools.md`), skille `/toolchain-setup`, `/toolchain-check`, pole `tools` w `hierarchy.json`, linia w hooku startowym i `team.py status`. Opis: `docs/TOOLCHAIN.md`.
- Hooki PowerShell-native — pominięte (guard działa przez bash+python).

Pliki v3 (katalogi): `.claude/skills/gd-*/`, `.claude/skills/{day-start,day-end,handoff,peer-review,gap-fill,lock-status,team-status,safe-delete}/`, `.claude/hooks/{lock-guard,team-start,guard-paths}.*` (lock-guard także w trybie `guard-bash`: `find -delete`, `find -exec rm`, `xargs rm`), `.claude/rules/{team-protocol,team-protocol-godot,polish}.md`, `.claude/security/`, `tools/`, `tests/security/`, `production/{team,journal,handoffs,reviews,gaps,locks,memory}/`, `docs/{TEAM-SYSTEM,TEAM-SYSTEM-SPEC,THIRD_PARTY_SKILLS,HIERARCHIA-AGENTOW,LOCAL_CHANGES}.md`, `docs/third-party-licenses/`, wszystkie 44 `.claude/agents/*.md` (sekcja stanowiska), `.claude/settings.json`, `.gitignore`, `CLAUDE.md`, katalog testów skilli.

## Jak przywrócić agentów
`git mv _wylaczone_agenci/agents/<nazwa>.md .claude/agents/` (oraz `engine-reference/<silnik>` -> `docs/engine-reference/`,
`skill-tests/<silnik>` -> `CCGS Skill Testing Framework/agents/engine/`), potem dopisz wpisy do `catalog.yaml` i `agent-roster.md`.

## Jak aktualizować z upstreamu
`origin` wskazuje już upstream: `git fetch origin --tags`,
`git merge <tag>` (najlepiej na osobnej gałęzi) (konflikty głównie w plikach z listy powyżej). Po scaleniu ponownie przenieś nowe/przywrócone pliki Unreal/Unity do `_wylaczone_agenci/`.

## Uwaga
Skille, hooki i reguły są Godot-only; Unity/Unreal istnieje tylko w `_wylaczone_agenci/` oraz w historycznych CHANGELOG/UPGRADING. Zespół buduje osobną edycję Unreal.

## Standardy PRO (audyt)
`docs/PRO-AUDIT-GODOT.md` — audyt cyklu A–Z; `docs/standards/` — budżety wydajności, definicje done, CI/CD, licencje zewnętrzne, kierowanie braków danych, onboarding; `.github/workflows/ci.yml` — szablon CI (niezweryfikowany w działaniu); `tools/third_party_check.py` — kontrola licencji dodatków.

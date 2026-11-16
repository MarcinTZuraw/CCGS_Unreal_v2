# CCGS_Unreal – wariant tylko pod Unreal Engine

Samodzielna wersja CCGS 1.1.3 dla Unreal Engine 5.7 / 5.8 (5.7.4 i 5.8.3, patrz `docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`) z systemem zespolu (dziennik prac, blokady plikow, hierarchia). Bez powiazan z jakimkolwiek projektem na tym komputerze. Folder `.git` skopiowany razem z historią. Pominięto wygenerowane pliki `production/qa/evidence`.
`.claude/settings.local.json`: w tej kopii `Bash(git *)` zastąpiono przez `git status *`, `git diff *`, `git log *`.

## Co usunięto (przeniesione, nie skasowane, do `_wylaczone_agenci/`)
- 5 agentów `godot-*` i 5 agentów `unity-*` (`.claude/agents/`) -> `_wylaczone_agenci/.claude/agents/` (49 -> 39 agentów; 74 skille bez zmian).
- `docs/engine-reference/godot` i `unity` -> `_wylaczone_agenci/docs/engine-reference/`.
- Specyfikacje testowe agentów `CCGS Skill Testing Framework/agents/engine/godot` i `unity` -> `_wylaczone_agenci/CCGS Skill Testing Framework/agents/engine/` (wpisy usunięte z `catalog.yaml`).
- Poprawione odwołania (CLAUDE.md import wersji silnika -> unreal, agent-roster, quick-start, model-tiers, README, WORKFLOW-GUIDE, skille code-review/design-review/team-audio/team-combat/team-ui/dev-story/architecture-*, liczniki 49 -> 39).
- Nie ruszano skryptów hooków ani `/setup-engine` (zostają w nich wieloSilnikowe gałęzie – nieszkodliwe).

## Aktualizacje upstream
Folder ma `.git` i remote `origin` (Donchitos/Claude-Code-Game-Studios): `git fetch origin`, potem `git merge origin/main` (lub nowy tag). Konflikty spodziewane w plikach wymienionych wyżej (usunięte/zmienione) – dla przeniesionych agentów wybierz „usuń” (`git rm`) lub zostaw. Alternatywnie rozpakuj nową wersję do osobnego folderu i porównaj.

## Przywracanie
Przenieś zawartość `_wylaczone_agenci/` z powrotem na te same ścieżki (np. `Move-Item _wylaczone_agenci\.claude\agents\* .claude\agents\`), albo `git restore .` dla plików śledzonych (uwaga: cofnie też Twoje zmiany w śledzonych plikach, np. project.yaml – lepiej przywracaj wybiórczo). Edycje tekstowe cofniesz przez `git diff` / `git checkout -- <plik>`.

## CCGS_Unreal_v2 (2026-10-18)
Kopia `CCGS_Unreal` z dodanym: system zespołu (`docs/TEAM-SYSTEM.md`, spec `docs/TEAM-SYSTEM-SPEC.md`: workspace'y agentów, dziennik, blokady plików, handoffy, przeglądy, luki, pamięć dnia poprzedniego),
7 skilli systemowych i 17 skilli Unreal 5.7 (`docs/UNREAL-SKILLS.md`), 2 hooki (`team-start.sh`, `lock-guard.sh`), `tools/{locks,team,team-init}.py`, `THIRD_PARTY_NOTICES.md`.
Liczniki: 39 agentów, 98 skilli (po v1.2: 100), 14 hooków. Oryginalny `CCGS_Unreal` bez zmian. Dodanie systemu do innego projektu: `python tools/team-init.py --target <folder> --patch-agents`.

## Windows: Git Bash
Hooki (`.claude/hooks/*.sh`) wymagaja basha. Na Windows zainstaluj Git for Windows (Git Bash) albo ustaw zmienna srodowiskowa `CLAUDE_CODE_GIT_BASH_PATH` na pelna sciezke do `bash.exe` (np. `C:\Program Files\Git\bin\bash.exe`).

## Podpięcia programów do zasobów (v1.2, 2026-10-18)
Dodano `production/toolchain.json`, `tools/toolchain.py` (+ `test_toolchain.py`), regułę `.claude/rules/toolchain-protocol.md`, skille `/toolchain-setup` i `/toolchain-check` oraz pole `tools` w `hierarchy.json`. Agent nie podejmuje pracy nad zasobem, dopóki producent nie podepnie programu i nie potwierdzi zalogowania (`toolchain.py require` -> kod 3). Płatny/darmowy program nie jest przeszkodą (tylko przypomnienie). **Adnotacja UE:** Unreal jest bardziej wymagający (Blender/Maya + eksport FBX/glTF, Substance, Quixel/Fab) – ale standard jest ten sam co w Godocie. Opis: `docs/TEAM-SYSTEM.md`, format: `docs/TEAM-SYSTEM-SPEC.md` sekcja 17.
Liczniki po zmianie: 39 agentów, 100 skilli.

# CCGS_Unreal_v2 — edycja Unreal Engine

Overlay **2.0.0** na bazie Claude Code Game Studios upstream **1.1.3** (MIT).  
Silniki przypięte: **Unreal Engine 5.7.4** i **Unreal Engine 5.8.4**, oba w pełni wspierane (decyzja właściciela 2026-11-16). Projekt wybiera linię w `project.yaml` (`engine.version` "5.7" albo "5.8").
Aktywny skład tej edycji: 40 agentów i 195 skilli, w tym 109 komend slash.

## Co jest nowego względem Godot v3 / starego CCGS_for_UE

1. **Agenci UE aktywni:** `unreal-specialist`, `ue-blueprint-specialist`, `ue-gas-specialist`, `ue-replication-specialist`, `ue-umg-specialist`.
2. **+37 skilli wiedzy** dla agentów:
   - 6 silnikowych `ue-*` z [awesome-gamedev-agent-skills v2.0.0](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (Apache-2.0): blueprints, C++ gameplay, Enhanced Input, behavior trees, Niagara, packaging
   - 2 studio: `ue-bp-cpp-boundary`, `ue-cpp-conventions`
   - 15 `disc-*` (dyscypliny), 9 `genre-*`, 5 `wf-*` (workflowy publikacji/prototypu)
3. Agenci Godot i skille `gd-*` przeniesione do `_wylaczone_agenci/` (nie usunięte).
4. `project.yaml` → `engine.name: Unreal`, `version: "5.8"`, `edition: Unreal_v2`.

Mapa importu: [`docs/UE_SKILLS_IMPORTED.md`](docs/UE_SKILLS_IMPORTED.md).

## Uruchomienie

1. Skopiuj / otwórz ten folder jako root sesji Claude Code (albo Cursor z regułami `.claude/`).
2. `/start` → onboard projektu UE (`.uproject`).
3. Agenci ładują skille wiedzy przez `owners` (nie trzeba ich wywoływać ręcznie).
4. Dziennik pracy / locki: `python tools/team.py …`, `python tools/locks.py …`, `python tools/toolchain.py …`.

## kanon / KEEP

Nie twórz od nowa C++/BP/uassetów/meshy, gdy są w SourceArt lub KEEP. Spakowane dema = źródło KEEP; nie montuj cooked jako rdzenia. Reguły lokal-first — duże pakiety zostają na dysku użytkownika.

## Licencje third-party

- Upstream CCGS: MIT (Donchitos) — `LICENSE`
- Zaimportowane skille awesome-gamedev: Apache-2.0 — `docs/third-party-licenses/LICENSE-awesome-gamedev-agent-skills-Apache-2.0.txt` + `NOTICE-…`
- Ta nakładka nie jest „gotowa do sprzedaży” bez własnej marki/EULA (patrz wcześniejszy audyt Godot — te same ryzyka znaku „Claude”).

## Testy

```bash
python3 -m unittest discover -s tools -p 'test_*.py' -q
```

Katalog testów (`CCGS Skill Testing Framework/catalog.yaml`) liczy aktywny skład: 40 agentów i 195 skilli. Agenci Godot i skille `gd-*` zostają w `_wylaczone_agenci/` i nie wchodzą do tego katalogu.

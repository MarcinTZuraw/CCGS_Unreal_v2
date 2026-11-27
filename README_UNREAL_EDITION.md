# CCGS_Unreal_v2 — edycja Unreal Engine

Overlay **2.0.0** na bazie Claude Code Game Studios upstream **1.1.3** (MIT).  
Silniki przypięte: **Unreal Engine 5.7.4** i **Unreal Engine 5.8.4**, oba w pełni wspierane (decyzja właściciela 2026-11-16). Projekt wybiera linię w `project.yaml` (`engine.version` "5.7" albo "5.8").
Aktywny skład tej edycji: 40 agentów i 557 skilli, w tym 111 komend slash.

## Co jest nowego względem Godot v3 / starego CCGS_for_UE

1. **Agenci UE aktywni:** `unreal-specialist`, `ue-blueprint-specialist`, `ue-gas-specialist`, `ue-replication-specialist`, `ue-umg-specialist`.
2. **+37 skilli wiedzy** dla agentów:
   - 6 silnikowych `ue-*` z [awesome-gamedev-agent-skills v2.0.0](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (Apache-2.0): blueprints, C++ gameplay, Enhanced Input, behavior trees, Niagara, packaging
   - 2 studio: `ue-bp-cpp-boundary`, `ue-cpp-conventions`
   - 15 `disc-*` (dyscypliny), 9 `genre-*`, 5 `wf-*` (workflowy publikacji/prototypu)
3. Agenci Godot i skille `gd-*` przeniesione do `_wylaczone_agenci/` (nie usunięte).
4. `project.yaml` → `engine.name: Unreal`, `version: "5.7"` (albo `"5.8"`), `edition: Unreal_v2`.

Mapa importu: [`docs/UE_SKILLS_IMPORTED.md`](docs/UE_SKILLS_IMPORTED.md).

## Nowa gra w 6 krokach

Zestaw (ten folder) i projekt gry (`.uproject`) leżą obok siebie w osobnych folderach; jeden projekt na linię silnika (zawartość zapisana w 5.8 nie otworzy się w 5.7). Ścieżki do silnika i projektu trafiają tylko do `project.local.yaml` (gitignored) albo zmiennych `UE_ROOT_5_7` / `UE_ROOT_5_8`.

1. **Sesja:** otwórz ten folder jako root sesji Claude Code i uruchom `/start` (pomysł → `/brainstorm`, potem `/setup-engine`).
2. **Projekt Unreal:** `python tools/ue_run.py new --name MojaGra --dir <folder obok zestawu>/MojaGra --engine 5.7` (albo `5.8`), potem wpisz do `project.local.yaml`:
   ```yaml
   engine:
     project_5_7: <folder>/MojaGra/MojaGra.uproject
     path_5_7: <katalog instalacji UE 5.7>
   ```
   Sprawdzenie: `python tools/ue_engine_path.py`.
3. **Kompilacja i mapa startowa:** `python tools/ue_run.py build`, potem `python tools/ue_run.py python --script <folder>/MojaGra/Scripts/ccgs_make_start_level.py`.
4. **Projekt i historie:** `/design-system` → `/create-stories` → `/dev-story` (agenci ładują skille przez `owners`; po polsku też działa `python tools/skill_index.py "zbuduj grę"`).
5. **Testy i podgląd:** `python tools/ue_run.py test --filter MojaGra`, zrzut ekranu do dowodów: `python tools/ue_run.py shot --map /Game/Maps/L_Start --copy-to production/qa/evidence/<historia>/01-start.png`.
6. **Paczka:** `python tools/ue_run.py package --out <folder paczki>`, potem `python tools/ue_run.py launch --archive <folder paczki>` (gra musi wczytać mapę).

Na 5.8.4 agent może też sterować edytorem przez wbudowany serwer MCP: `python tools/ue_run.py mcp --port 8000 --write .mcp.json` i start edytora z `-ModelContextProtocolStartServer` (szczegóły: `docs/UNREAL-MCP-58.md`). Dziennik pracy i locki: `python tools/team.py …`, `python tools/locks.py …`, `python tools/toolchain.py …`.

## Zasoby źródłowe (KEEP)

Nie twórz od nowa C++/BP/uassetów/meshy, gdy są w SourceArt lub KEEP. Spakowane dema = źródło KEEP; nie montuj cooked jako rdzenia. Reguły lokal-first — duże pakiety zostają na dysku użytkownika.

## Licencje third-party

- Upstream CCGS: MIT (Donchitos) — `LICENSE`
- Zaimportowane skille awesome-gamedev: Apache-2.0 — `docs/third-party-licenses/LICENSE-awesome-gamedev-agent-skills-Apache-2.0.txt` + `NOTICE-…`
- Ta nakładka nie jest „gotowa do sprzedaży” bez własnej marki/EULA (patrz wcześniejszy audyt Godot — te same ryzyka znaku „Claude”).

## Testy

```bash
python3 -m unittest discover -s tools -p 'test_*.py' -q
```

Katalog testów (`CCGS Skill Testing Framework/catalog.yaml`) liczy aktywny skład: 40 agentów i 557 skilli. Agenci Godot i skille `gd-*` zostają w `_wylaczone_agenci/` i nie wchodzą do tego katalogu.

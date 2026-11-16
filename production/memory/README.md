# Pamięć zespołu

Trzy poziomy na kolejną sesję. Generuje je `python tools/team.py briefing <agent>` do `production/memory/briefing/<agent>.md` (katalog jest w `.gitignore`, plik powstaje od nowa).

| Poziom | Trwałe notatki | Co jeszcze czyta raport |
|---|---|---|
| 1. Osobista | `notes/personal/<agent>.jsonl` | rola i skille z `production/team/hierarchy.json`, dziennik tego agenta |
| 2. Zespołowa | `notes/team/<dział>.jsonl` | członkowie działu, otwarte handoffy wewnątrz działu |
| 3. Centralna | `notes/project.jsonl` | `project.yaml`, `docs/architecture` (jeśli jest), otwarte luki, decyzje dyrektorów |

Notatka: `python tools/team.py note personal|team|project --agent <agent> --kind <rodzaj> --text "..."`.

`previous-day.md` to osobny, angielski skrót dziennika. Zostaje.

Raport nie wymyśla architektury ani plików. Brak wpisu oznacza brak zapisu.

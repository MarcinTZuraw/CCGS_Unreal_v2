---
id: GAP-004
title: Blender 5.2 nie jest otwarty, więc logowanie MCP nie jest potwierdzone
level: project
status: open
kit: exclude
owner: producer
reported_by: user
created: 2026-11-15
---

# GAP-004 — Blender 5.2 nie jest otwarty, więc logowanie MCP nie jest potwierdzone

## Brak

Most MCP jest przypięty, a kategoria `modeling` ma program Blender 5.2. Na maszynie, na której pin powstał, nie było binarki `blender` ani `uv`. Dodatek nie był włączony w otwartym Blenderze. `login_confirmed` zostaje fałszem. Bez tego agenci nie tworzą meshu.

## Propozycja

Na komputerze, gdzie stoją Blender 4.10, 5.1 i 5.2, uruchomić `python tools/configure_blender_52.py`. Skrypt zostawia 4.10 i 5.1, a w 5.2 włącza dodatek MCP na `localhost:9876`. Potem, przy otwartym Blenderze 5.2, `python tools/toolchain.py login-confirm --id modeling --by producer`. Propozycja nie jest decyzją i nie zmienia pinu Unreal Engine.

## Źródło

[docs/BLENDER-MCP.md](../../docs/BLENDER-MCP.md).

## Rozstrzygnięcie

Puste, dopóki luka nie zostanie zamknięta z `--source`.

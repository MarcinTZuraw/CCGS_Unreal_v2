---
id: GAP-005
title: UnrealMCP jest opisane jako sprawdzone na UE 5.7, a pin projektu to 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-005 — UnrealMCP jest opisane jako sprawdzone na UE 5.7, a pin projektu to 5.8

## Brak

Repozytorium https://github.com/aadeshrao123/Unreal-MCP w wymaganiach podaje Unreal Engine 5.7. Zatwierdzony pin projektu to Unreal Engine 5.8. W zestawie nie ma `.uproject`. Python MCP `unrealmcp` i polecenie `execute_python` nie wchodzą do zestawu. Wtyczka nie została zainstalowana.

## Propozycja

Zostawić pin 5.8, UnrealClaude i Blendera 5.2. Nie kopiować `Plugins/UnrealMCP` i nie dodawać serwera `unrealmcp`. Propozycja nie jest decyzją.

## Źródło

[docs/UNREALMCP.md](../../docs/UNREALMCP.md).

## Rozstrzygnięcie

Puste, dopóki luka nie zostanie zamknięta z `--source`.

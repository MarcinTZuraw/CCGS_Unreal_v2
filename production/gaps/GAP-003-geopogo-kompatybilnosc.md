---
id: GAP-003
title: Geopogo OSMLoader jest deklarowane dla UE 5.3 albo 5.7 Win64, a pin projektu to 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-003 — Geopogo OSMLoader jest deklarowane dla UE 5.3 albo 5.7 Win64, a pin projektu to 5.8

## Brak

Dokumentacja producenta, [geopogo.ai/unreal/docs](https://geopogo.ai/unreal/docs), w tabeli wymagań podaje Unreal Engine 5.3 albo 5.7 (Windows, 64-bit). Ta sama strona mówi, że obecna wersja jest skompilowana tylko dla Win64. Zatwierdzony pin projektu to Unreal Engine 5.8. W zestawie nie ma `.uproject` ani zakupionego zipa `OSMLoader`. Wtyczka nie została zainstalowana.

## Propozycja

Zostawić pin 5.8 i nie kopiować wtyczki do `Plugins/`. Instalacja czeka, aż producent wpisze 5.8 do wymagań albo dyrekcja świadomie wskaże edytor Windows UE 5.7 bez zmiany pinu w `PROJECT_TRUTH.md`. Propozycja nie jest decyzją.

## Źródło

[docs/GEOPOGO.md](../../docs/GEOPOGO.md). Strony producenta: https://geopogo.ai/unreal i https://geopogo.ai/unreal/docs.

## Rozstrzygnięcie

Puste, dopóki luka nie zostanie zamknięta z `--source`.

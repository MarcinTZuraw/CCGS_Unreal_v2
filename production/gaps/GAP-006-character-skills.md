---
id: GAP-006
title: Character Skills jest podręcznikiem UE4, a pin projektu to 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-006 — Character Skills jest podręcznikiem UE4, a pin projektu to 5.8

## Brak

Podręcznik 1.0 pakietu Character Skills oznacza go jako zasób Unreal Engine 4 i prowadzi przez szkielet manekina UE4. Zatwierdzony pin projektu to Unreal Engine 5.8. Pakiet nie został zainstalowany. Nie ma migracji treści, komponentu umiejętności ani animacji z tego podręcznika. Konstruktor zostaje jako dane pod drzewko na pinie 5.8. Brakuje dostosowania, nie kopii zasobu z UE4.

## Propozycja

Zostawić pin 5.8. Konstruktor dostosować jako dane drzewka: nazwana umiejętność, włączanie i wyłączanie, kolejne kroki z opóźnieniem. Nie kopiować treści pakietu i nie dodawać `BP_CharacterSkills`. Propozycja nie jest decyzją.

## Źródło

[docs/CHARACTER-SKILLS.md](../../docs/CHARACTER-SKILLS.md).

## Rozstrzygnięcie

Puste, dopóki luka nie zostanie zamknięta z `--source`.

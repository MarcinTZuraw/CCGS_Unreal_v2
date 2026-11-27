---
id: GAP-002
title: UnrealClaude deklaruje EngineVersion 5.7.0, a pin projektu to 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-002 — UnrealClaude deklaruje EngineVersion 5.7.0, a pin projektu to 5.8

## Brak

`Plugins/UnrealClaude/UnrealClaude.uplugin` (Natfii/UnrealClaude, commit `1f978379f0ff9d3af2b3e4032131cc003fa04dcb`, VersionName 1.5.1) ma pole `EngineVersion` równe `5.7.0`. Zatwierdzony pin projektu to Unreal Engine 5.8. Źródło: [docs/engine-reference/unreal/VERSION.md](../../docs/engine-reference/unreal/VERSION.md) i [PROJECT_TRUTH.md](../../PROJECT_TRUTH.md).

## Propozycja

Nie wpisywać 5.7.0 do pinu. Nie zmieniać pola `EngineVersion` we wtyczce. Kompilować ją edytorem 5.7, dopóki upstream nie wyda portu, albo świadomie nie podnosić pinu. Propozycja nie jest decyzją.

## Źródło

`Plugins/UnrealClaude/UnrealClaude.uplugin` oraz [Plugins/unrealclaude-pin.json](../../Plugins/unrealclaude-pin.json).

## Rozstrzygnięcie

Puste, dopóki luka nie zostanie zamknięta z `--source`.

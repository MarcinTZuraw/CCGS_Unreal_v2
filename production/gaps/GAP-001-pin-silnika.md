---
id: GAP-001
title: Pin silnika UE 5.7.4 nie jest zatwierdzony
level: project
owner: technical-director
reported_by: user
status: filled
created: 2026-11-15
source: user
---

# GAP-001

## What is missing

Zakres działu technicznego wymieniony przy podziale odpowiedzialności mówi „UE 5.7.4”. Zatwierdzony pin w docs/engine-reference/unreal/VERSION.md i w project.yaml to Unreal Engine 5.8.

## Needed to fill it

Decyzja dyrekcji: zostawić pin 5.8 albo świadomie go zmienić. Samo powtórzenie numeru 5.7.4 nie jest źródłem.

## Propozycja

Nie wpisywać 5.7.4 do PROJECT_TRUTH.md. Propozycja nie zamyka luki.

## Resolution

Zamknięta 2026-11-16 decyzją użytkownika (`--source user`): „CCGS MA W PEŁNI OBSŁUGIWAĆ OBA SILNIKI”. Wspierane są oba silniki: Unreal Engine 5.7.4 i Unreal Engine 5.8.4 (druga linia dokładnie 5.8.4). Projekt wybiera linię w `project.yaml` (`engine.version`). Zapis: `PROJECT_TRUTH.md`, `docs/engine-reference/unreal/VERSION.md`.

---
id: GAP-001
title: Pin silnika UE 5.7.4 nie jest zatwierdzony
level: project
owner: technical-director
reported_by: user
status: open
created: 2026-11-15
---

# GAP-001

## What is missing

Zakres działu technicznego wymieniony przy podziale odpowiedzialności mówi „UE 5.7.4”. Zatwierdzony pin w docs/engine-reference/unreal/VERSION.md i w project.yaml to Unreal Engine 5.8.

## Needed to fill it

Decyzja dyrekcji: zostawić pin 5.8 albo świadomie go zmienić. Samo powtórzenie numeru 5.7.4 nie jest źródłem.

## Propozycja

Nie wpisywać 5.7.4 do PROJECT_TRUTH.md. Propozycja nie zamyka luki.

## Resolution

(Puste, dopóki `python tools/team.py gap set GAP-001 filled --source <ścieżka|user>` nie wskaże źródła.)

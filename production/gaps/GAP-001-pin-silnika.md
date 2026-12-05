---
id: GAP-001
title: The UE 5.7.4 engine pin is not approved
level: project
owner: technical-director
reported_by: user
status: filled
created: 2026-11-15
source: user
---

# GAP-001

## What is missing

The technical department scope named in the responsibility split says "UE 5.7.4". The approved pin in docs/engine-reference/unreal/VERSION.md and in project.yaml is Unreal Engine 5.8.

## Needed to fill it

A directorate decision: keep the 5.8 pin or change it knowingly. Repeating the number 5.7.4 by itself is not a source.

## Proposal

Do not write 5.7.4 into PROJECT_TRUTH.md. The proposal does not close the gap.

## Resolution

Closed 2026-11-16 by user decision (`--source user`): "CCGS SHALL FULLY SUPPORT BOTH ENGINES". Both engines are supported: Unreal Engine 5.7.4 and Unreal Engine 5.8.4 (the second line exactly 5.8.4). The project chooses the line in `project.yaml` (`engine.version`). Record: `PROJECT_TRUTH.md`, `docs/engine-reference/unreal/VERSION.md`.

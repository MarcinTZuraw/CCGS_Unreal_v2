---
name: ue-bp-cpp-boundary
description: "Decide Blueprint vs C++ boundary in Unreal Engine 5.8: what stays in BP, what must be C++, data-driven UDataAsset, and replication-safe patterns. Use when choosing where to implement a feature."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, unreal-specialist, lead-programmer]
source: CCGS_Unreal_v2
license: MIT
engine-pin: "Unreal Engine 5.8"
---

> **Owners:** ue-blueprint-specialist, unreal-specialist, lead-programmer
> Pin: **UE 5.8**. C++ API detail → `ue5-cpp-programmer`; BP graphs → `ue5-blueprint-specialist`.

# Blueprint ↔ C++ boundary (UE 5.8)

## When to use

- Splitting a feature between Blueprint and C++.
- Reviewing a PR that mixed event graphs with gameplay-critical logic.
- Designing a subsystem that designers must tune without recompiling.

## Rules of thumb

1. **C++ owns:** tick-heavy logic, replication, save serialization contracts, algorithms, interfaces (`UINTERFACE`), core Gameplay Ability / attribute definitions, anything that must be unit-tested headless.
2. **Blueprint owns:** presentation hooks, designer timing/curves, cosmetic notifies, level-specific glue, prototyping before a C++ promotion.
3. **Data owns:** balances and tables → `UDataAsset` / DataTable / primary assets; avoid hard-coded numbers in either graph or `.cpp`.
4. **Promote, don't duplicate:** when a BP graph stabilizes and is called often, move the hot path to C++ and keep a thin BP wrapper for tuning.

## Checklist before choosing BP

- [ ] Does it need to run on a dedicated server without cosmetic actors?
- [ ] Will designers change it weekly without an engineer?
- [ ] Is it in a hot tick or AI sense path?
- [ ] Does networking require deterministic authority?

If server-critical or hot → C++ (see `ue5-cpp-programmer`). If designer-facing and cosmetic → BP (see `ue5-blueprint-specialist`).

## Reuse note

Do not create meshes/Blueprints/uassets from scratch when they already exist in `SourceArt` / KEEP — fit the `ItemId` and the existing hooks. Do not mount cooked packs as the project core.

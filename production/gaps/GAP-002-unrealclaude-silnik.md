---
id: GAP-002
title: UnrealClaude declares EngineVersion 5.7.0, and the project pin is 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-002 — UnrealClaude declares EngineVersion 5.7.0, and the project pin is 5.8

## Missing

`Plugins/UnrealClaude/UnrealClaude.uplugin` (Natfii/UnrealClaude, commit `1f978379f0ff9d3af2b3e4032131cc003fa04dcb`, VersionName 1.5.1) has the field `EngineVersion` equal to `5.7.0`. The approved project pin is Unreal Engine 5.8. Source: [docs/engine-reference/unreal/VERSION.md](../../docs/engine-reference/unreal/VERSION.md) and [PROJECT_TRUTH.md](../../PROJECT_TRUTH.md).

## Proposal

Do not write 5.7.0 into the pin. Do not change the `EngineVersion` field in the plugin. Compile it with the 5.7 editor until upstream ships a port, or knowingly do not raise the pin. The proposal is not a decision.

## Source

`Plugins/UnrealClaude/UnrealClaude.uplugin` and [Plugins/unrealclaude-pin.json](../../Plugins/unrealclaude-pin.json).

## Resolution

Empty until the gap is closed with `--source`.

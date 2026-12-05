---
id: GAP-005
title: UnrealMCP is described as verified on UE 5.7, and the project pin is 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-005 — UnrealMCP is described as verified on UE 5.7, and the project pin is 5.8

## Missing

The repository https://github.com/aadeshrao123/Unreal-MCP lists Unreal Engine 5.7 in its requirements. The approved project pin is Unreal Engine 5.8. The kit has no `.uproject`. The Python MCP `unrealmcp` and the `execute_python` command are not part of the kit. The plugin was not installed.

## Proposal

Keep the 5.8 pin, UnrealClaude, and Blender 5.2. Do not copy `Plugins/UnrealMCP` and do not add the `unrealmcp` server. The proposal is not a decision.

## Source

[docs/UNREALMCP.md](../../docs/UNREALMCP.md).

## Resolution

Empty until the gap is closed with `--source`.

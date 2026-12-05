---
id: GAP-004
title: Blender 5.2 is not open, so MCP login is not confirmed
level: project
status: open
kit: exclude
owner: producer
reported_by: user
created: 2026-11-15
---

# GAP-004 — Blender 5.2 is not open, so MCP login is not confirmed

## Missing

The MCP bridge is pinned, and the `modeling` category has the program Blender 5.2. On the machine where the pin was made there was no `blender` or `uv` binary. The add-on was not enabled in an open Blender. `login_confirmed` stays false. Without that, agents do not create a mesh.

## Proposal

On the computer where Blender 4.10, 5.1, and 5.2 are installed, run `python tools/configure_blender_52.py`. The script leaves 4.10 and 5.1, and in 5.2 enables the MCP add-on on `localhost:9876`. Then, with Blender 5.2 open, `python tools/toolchain.py login-confirm --id modeling --by producer`. The proposal is not a decision and does not change the Unreal Engine pin.

## Source

[docs/BLENDER-MCP.md](../../docs/BLENDER-MCP.md).

## Resolution

Empty until the gap is closed with `--source`.

---
id: GAP-003
title: Geopogo OSMLoader is declared for UE 5.3 or 5.7 Win64, and the project pin is 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-003 — Geopogo OSMLoader is declared for UE 5.3 or 5.7 Win64, and the project pin is 5.8

## Missing

The vendor documentation, [geopogo.ai/unreal/docs](https://geopogo.ai/unreal/docs), lists Unreal Engine 5.3 or 5.7 (Windows, 64-bit) in the requirements table. The same page says the current version is compiled only for Win64. The approved project pin is Unreal Engine 5.8. The kit has no `.uproject` and no purchased `OSMLoader` zip. The plugin was not installed.

## Proposal

Keep the 5.8 pin and do not copy the plugin into `Plugins/`. Installation waits until the vendor writes 5.8 into the requirements, or the directorate knowingly points at the Windows UE 5.7 editor without changing the pin in `PROJECT_TRUTH.md`. The proposal is not a decision.

## Source

[docs/GEOPOGO.md](../../docs/GEOPOGO.md). Vendor pages: https://geopogo.ai/unreal and https://geopogo.ai/unreal/docs.

## Resolution

Empty until the gap is closed with `--source`.

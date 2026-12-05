---
id: GAP-006
title: Character Skills is a UE4 handbook, and the project pin is 5.8
level: project
status: open
kit: exclude
owner: technical-director
reported_by: user
created: 2026-11-15
---

# GAP-006 — Character Skills is a UE4 handbook, and the project pin is 5.8

## Missing

Handbook 1.0 of the Character Skills pack marks it as an Unreal Engine 4 asset and walks through the UE4 mannequin skeleton. The approved project pin is Unreal Engine 5.8. The pack was not installed. There is no content migration, skill component, or animation from that handbook. The constructor stays as data for the tree on the 5.8 pin. What is missing is the adaptation, not a copy of the UE4 asset.

## Proposal

Keep the 5.8 pin. Adapt the constructor as tree data: a named skill, enable and disable, successive steps with a delay. Do not copy the pack content and do not add `BP_CharacterSkills`. The proposal is not a decision.

## Source

[docs/CHARACTER-SKILLS.md](../../docs/CHARACTER-SKILLS.md).

## Resolution

Empty until the gap is closed with `--source`.

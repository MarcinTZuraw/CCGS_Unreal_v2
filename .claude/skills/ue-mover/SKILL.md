---
name: ue-mover
description: "Mover plugin (Experimental): modular movement modes with rollback via Network Prediction or Chaos networked physics; 5.8 NavWalking/Detour Crowd, based movement, scheduled layered moves, optional Iris in Network Prediction."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** gameplay-programmer, network-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Mover plugin (next-gen character movement)

Mover supports modular actor movement with rollback networking through the Network Prediction Plugin or Chaos networked physics. Epic intends it to eventually replace the Character Movement Component (CMC), but it is Experimental; a README lives in Engine/Plugins/Experimental/Mover/ and a Mover Examples plugin ships example content.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental. |
| UE 5.8.4 | Experimental (broad update; Epic is working toward moving it out of Experimental). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Mover` | Mover | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |
| `NetworkPrediction` | Network Prediction | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosMover` | Chaos Mover | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Prototyping new movement for a networked game where CMC limits you.
- Physics-driven movement with ChaosMover.

## When not to use

Shipping titles needing a stable movement stack now: stay on CMC (`/ue-cpp-gameplay`), document the decision.

## Workflow

1. ADR first (`/architecture-decision`): Mover vs CMC, with `technical-director` and `network-programmer`.
2. Enable Mover (and Network Prediction / ChaosMover as needed); start from Mover Examples.
3. 5.8: NavWalking with Detour Crowd, better based movement (moving platforms), root motion/montage handling, schedulable layered moves, expanded rollback, optional Iris replication in Network Prediction, adaptive time dilation; ChaosMover trajectory prediction for motion matching and Chaos Visual Debugger integration.

## Verify

- Network tests under latency/packet loss (`/ue-replication-audit`); rollback correctness; unmeasured = `NOT ASSESSED`.

## Gotchas

- Experimental: many features incomplete; APIs change between 5.7 and 5.8.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Mover (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.8)
- [Mover (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.7)
- [UE 5.8 release notes - Mover](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mover:improvedphysics,animation,andnetworking)

## Related skills

- `ue-iris-replication`
- `ue-motion-matching`
- `ue-replication-audit`

## Merged references (quodsoler, MIT)

The former `ue-cpp-mover` skill (quodsoler/unreal-engine-skills `ue-mover`, MIT, Copyright (c) 2025 quodsoler) was merged here so this topic has one canonical skill. Its C++ guidance and per-pin availability table are in [references/quodsoler-ue-mover.md](references/quodsoler-ue-mover.md); the files it pointed to are next to it:

- [references/mover-recipes.md](references/mover-recipes.md)
- [references/mover-reference.md](references/mover-reference.md)

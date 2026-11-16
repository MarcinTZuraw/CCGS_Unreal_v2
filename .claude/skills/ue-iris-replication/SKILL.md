---
name: ue-iris-replication
description: "Iris replication (Beta 5.7, production-ready for licensees per 5.8 notes): enable via .uproject plugin, SetupIrisSupport, bUseIris, net.Iris.UseIrisReplication; StartActorReplication/OnBeginReplication, seamless travel."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, ue-replication-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** network-programmer, ue-replication-specialist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Iris replication system

Iris is an opt-in replication system alongside the existing one, built from Fortnite experience; it keeps a full copy of replicated state to minimise gameplay/replication coupling. Existing replicated properties and RPCs are compatible with minor changes, but opting in requires new engine APIs.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Beta (API renames, actor factory overrides, seamless travel support). |
| UE 5.8.4 | Production-ready for licensees (5.8 release notes); note the 5.8 doc page still shows an Experimental banner - record both. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Iris` | Iris | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Large-scale multiplayer needing replication performance.
- Migrating from the generic replication system.

## When not to use

Single-player. Auditing existing replication -> `/ue-replication-audit`.

## Workflow

1. ADR (`/architecture-decision`) with `network-programmer`.
2. Enable the Iris plugin in the .uproject (lock + ask).
3. Module `.Build.cs`: `SetupIrisSupport(Target);`. Project `.Target.cs`: `bUseIris = true;`.
4. DefaultEngine.ini [SystemSettings]: `net.SubObjects.DefaultUseSubObjectReplicationList=1`, `net.Iris.UseIrisReplication=1` (and `net.IsPushModelEnabled=1` if `net.Iris.PushModelMode=1`).
5. Runtime toggle: `-UseIrisReplication=1/0`; net drivers use Iris when enabled in `IrisNetDriverConfigs`.
6. 5.7 API: entry point `StartActorReplication`, virtual callback `OnBeginReplication`; `UReplicationBridge` base removed (use `UObjectReplicationBridge`); custom NetActorFactory via `StartReplicationParams`.
7. Follow Epic's "Migrate to Iris" page for project migration.

## Verify

- Run multiplayer automation/PIE with Iris on and off; compare bandwidth; 5.8 adds clearer protocol-mismatch errors and lifecycle warnings.

## Gotchas

- Status differs between release notes and doc banner on 5.8 - quote both in reviews.
- On 5.7.4 it is Beta - sign-off required.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Iris Replication System (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine?application_version=5.8)
- [Introduction to Iris (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/introduction-to-iris-in-unreal-engine?application_version=5.8)
- [Migrate to Iris (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/migrate-to-iris-in-unreal-engine?application_version=5.8)
- [Iris Replication System (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - Iris (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#iris(beta))
- [UE 5.8 release notes - Iris](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#iris:production-readyreplicationsystem)

## Related skills

- `ue-replication-audit`
- `ue-mover`

---
name: ue-iris-replication
description: "Iris replication (Beta 5.7, production-ready for licensees per 5.8 notes): enable via .uproject plugin, SetupIrisSupport, bUseIris, net.Iris.UseIrisReplication. MUST use when replication uses the Iris replication system."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, ue-replication-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** network-programmer, ue-replication-specialist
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

## Execution pack: engine tests, project test, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Plugin module | `Iris` (one module) | same | `Engine/Plugins/Experimental/Iris/Iris.uplugin` |
| Engine tests for Iris | 1078 test macros, registered as automation tests `Net.<Suite>.<Case>` | 1229 | `Engine/Plugins/Runtime/ReplicationSystemTestPlugin` (`NetworkAutomationTest.h` builds the name `"Net." #TestSuite "." #TestCase`) |
| Test plugin descriptor | `ReplicationSystemTestPlugin`: `EnabledByDefault` false, module type `UncookedOnly` | same | `ReplicationSystemTestPlugin.uplugin` |

`ReplicationSystemTestPlugin` is not on the `engine_plugins` allowlist. Running the engine tests means enabling it in the `.uproject`, and that is an owner decision: ask it with `python tools/ask.py ask` (section `architecture`) and do not enable the plugin before the answer. Until then the engine tests are NOT ASSESSED and the proof is the project test below.

Project test (PIE, listen server and one client, or a Functional Test with two players): run the same map twice, once with `-UseIrisReplication=1` and once with `-UseIrisReplication=0`. The test reads one replicated property the design names on the server and on the client and logs:

`CCGS_IRIS_TEST pin=<5.7.4|5.8.4> iris=<0|1> property=<name> server=<value> client=<value>`

FAIL when `client` differs from `server` after the replication wait the test defines, or when the run with `iris=1` is missing. Compare bandwidth between the two runs as `Verify` above says.

Genre profiles (from `.claude/docs/genres/genres.json`): `moba`, system "Fog of war and vision"; modifier `multiplayer_online`, system "Replication of genre systems (server authoritative)".

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when replication uses the Iris replication system. Do NOT use it for: Single-player. Auditing existing replication -> `/ue-replication-audit`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. ADR (`/architecture-decision`) with `network-programmer`.
3. Enable the Iris plugin in the .uproject (lock + ask).
4. Module `.Build.cs`: `SetupIrisSupport(Target);`. Project `.Target.cs`: `bUseIris = true;`.
5. DefaultEngine.ini [SystemSettings]: `net.SubObjects.DefaultUseSubObjectReplicationList=1`, `net.Iris.UseIrisReplication=1` (and ...
6. Runtime toggle: `-UseIrisReplication=1/0`; net drivers use Iris when enabled in `IrisNetDriverConfigs`.
7. 5.7 API: entry point `StartActorReplication`, virtual callback `OnBeginReplication`; `UReplicationBridge` base removed (use ...
8. Follow Epic's "Migrate to Iris" page for project migration.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER switch a shipping project to Iris without a network test plan.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a two-client PIE session log with Iris enabled and the replicated values compared on both clients.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Bandwidth is measured
- [ ] Relevancy and priority are tested
- [ ] Feature status per pin is recorded
- [ ] Run multiplayer automation/PIE with Iris on and off; compare bandwidth; 5.8 adds clearer protocol-mismatch errors and lifecycle warnings.
- [ ] Status differs between release notes and doc banner on 5.8 - quote both in reviews.
- [ ] On 5.7.4 it is Beta - sign-off required.
- [ ] The project test logged `CCGS_IRIS_TEST` with `iris=1` and `iris=0`, and `client` equals `server` in both runs
- [ ] The `Net.` engine tests were run only after the owner approved enabling `ReplicationSystemTestPlugin`; otherwise they are recorded as NOT ASSESSED

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Beta (API renames, actor factory overrides, seamless travel support). |
| 5.8.4 | Production-ready for licensees (5.8 release notes); note the 5.8 doc page still shows an Experimental banner - record both. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Iris` (Iris): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Both pins: `ReplicationSystemTestPlugin` is not on the allowlist; enabling it to run `Net.*` tests without the owner's answer breaks the plugin rule.
- Both pins: a `Net.` filter without the test plugin enabled finds no Iris tests; an empty run is NOT ASSESSED, not PASS.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/introduction-to-iris-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/migrate-to-iris-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#iris(beta)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#iris:production-readyreplicationsystem
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Experimental/Iris/Iris.uplugin`, `Engine/Plugins/Runtime/ReplicationSystemTestPlugin/ReplicationSystemTestPlugin.uplugin`, `Source/Private/NetworkAutomationTest.h`; repository `.claude/docs/genres/genres.json`, `project.yaml` `engine_plugins`.
<!-- skill-contract:end -->

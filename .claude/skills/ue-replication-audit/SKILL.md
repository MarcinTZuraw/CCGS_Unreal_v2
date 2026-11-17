---
name: ue-replication-audit
description: "Audit Unreal multiplayer code - property replication, RPC rules, ownership/authority, relevancy and dormancy, push model/Iris readiness. MUST use when networked gameplay must be audited for replication correctness and bandwidth."
owners: [ue-replication-specialist, network-programmer]
argument-hint: "[class-or-system]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-replication-audit

**Responsible agents:** `ue-replication-specialist`, `network-programmer`, `security-engineer`, `ue-gas-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Replicate Actor Properties" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.7)). `Iris` plugin present, off by default. 3 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_SUPPORT_PARALLEL_IRIS` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Replicate Actor Properties" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.8)). `Iris` present, off by default. 3 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Read** `docs/engine-reference/unreal/modules/networking.md`. Determine the replication backend (classic vs Iris) and whether push model is enabled; unknown = `NOT SOURCEABLE - replication backend`.
2. **Properties.** Every `Replicated`/`ReplicatedUsing` property appears in `GetLifetimeReplicatedProps` (`DOREPLIFETIME*`), the class sets `bReplicates` (and `SetReplicateMovement` as needed), conditions (`COND_OwnerOnly`, `COND_SkipOwner`, `COND_InitialOnly`) used to cut bandwidth, `OnRep_` handlers are idempotent and null-safe, push model requires `MARK_PROPERTY_DIRTY_FROM_NAME` on every write (missing mark = silent desync). Anything the client can compute is not replicated.
3. **RPCs.** `Server` RPCs have `WithValidation` (or equivalent) and treat all arguments as untrusted; `Client` RPCs only on actors with an owning connection; `NetMulticast` is for cosmetic one-shots; `Reliable` only for rare state changes, never per tick; no RPC from a constructor or before `BeginPlay`.
4. **Authority and ownership.** Gameplay mutations guarded by `HasAuthority()`; local-only code by `IsLocallyControlled()`; ownership chain (Owner/Controller/PlayerState) valid for any actor that sends Server RPCs. Security review of each Server RPC goes to `security-engineer` via `/peer-review`.
5. **Relevancy and frequency.** `NetUpdateFrequency`/`MinNetUpdateFrequency`, `NetCullDistanceSquared`, `bAlwaysRelevant` only with reason, dormancy (`SetNetDormancy`) for static actors, `NetPriority`; subobject replication through the supported list API for the pinned version.
6. **Prediction.** Movement via Character Movement prediction; abilities via GAS prediction (`/ue-gas-setup`); custom prediction needs a documented correction path.
   - GAS check: the ASC already replicates granted specs, active effects, tags and attributes; a hand-written `DOREPLIFETIME` list for ASC internals is a finding. Replication mode is set with `SetReplicationMode` (`Full`, `Mixed`, `Minimal`); `Mixed` needs a correct owner chain (ASC owner on the PlayerState, avatar pawn, owning connection). Granting runs on authority only (`K2_GiveAbility` is `BlueprintAuthorityOnly`). Ability tasks with a client-server round trip (`WaitTargetData`, `WaitNetSync`) are tested under packet lag (`/ue-gas-ability-tasks`).
   - 5.8.4: `FActiveGameplayEffectHandle(int32)` is deprecated; code that rebuilds effect handles from integers (custom net serialisation, save data, debug tools) warns on 5.8.4 and must move to `GenerateNewHandle` / `GetInstantExecutedHandle`. Never send or save raw handle integers across the network or between sessions.
7. **Test.** PIE with 2+ clients and dedicated server, network emulation (`Net PktLag=100 PktLoss=2` style console settings - confirm in the reference), `stat net`, `-trace=net` traces for bandwidth (`/ue-insights-profile`), automation test for authoritative state transitions (`/ue-automation-tests`).

## Output
Per-class table (property/RPC, rule, status, `file:line`), bandwidth notes, security flags, verdict. Fixes go to the owning programmer via `/handoff`.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- Iris is Beta in 5.7; UE 5.8 release notes call Iris production-ready (`UE_SUPPORT_PARALLEL_IRIS=0` compiles out the parallel-tick primitives) - see docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md. The console variable `net.Iris` was NOT FOUND; `UseIrisReplication` was NOT FOUND - do not cite either. Determine the backend from `Config/DefaultEngine.ini` and the NetDriver definition; unknown = `NOT SOURCEABLE`.
- `PktLag` (NetConnection/NetDriver) exists and is usable for lag simulation tests.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-automation-tests`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when networked gameplay must be audited for replication correctness and bandwidth.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read `docs/engine-reference/unreal/modules/networking.md`. Determine the replication backend (classic vs Iris) and whether push model is enabled; ...
3. Properties. Every `Replicated`/`ReplicatedUsing` property appears in `GetLifetimeReplicatedProps` (`DOREPLIFETIME*`), the class sets `bReplicates` ...
4. RPCs. `Server` RPCs have `WithValidation` (or equivalent) and treat all arguments as untrusted; `Client` RPCs only on actors with an owning ...
5. Authority and ownership. Gameplay mutations guarded by `HasAuthority()`; local-only code by `IsLocallyControlled()`; ownership chain ...
6. Relevancy and frequency. `NetUpdateFrequency`/`MinNetUpdateFrequency`, `NetCullDistanceSquared`, `bAlwaysRelevant` only with reason, dormancy ...
7. Prediction. Movement via Character Movement prediction; abilities via GAS prediction (`/ue-gas-setup`); custom prediction needs a documented ...
8. Test. PIE with 2+ clients and dedicated server, network emulation (`Net PktLag=100 PktLoss=2` style console settings - confirm in the reference), ...
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER trust client input on the server without validation.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: a two-client PIE session log showing the replicated properties and RPCs agree, plus the property list with conditions.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Server authority is enforced
- [ ] Bandwidth is measured
- [ ] Tests run with simulated latency and loss

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Replicate Actor Properties" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.7)). `Iris` plugin present, off by default. 3 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_SUPPORT_PARALLEL_IRIS` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Replicate Actor Properties" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.8)). `Iris` present, off by default. 3 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `UE_SUPPORT_PARALLEL_IRIS` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-replication-audit` before relying on them.
- 5.8.4: GAS code that constructs `FActiveGameplayEffectHandle` from an `int32` compiles with a deprecation warning (`UE_DEPRECATED(5.8)` in `ActiveGameplayEffectHandle.h`); fix it before treating warnings as errors.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `docs/engine-reference/unreal/modules/networking.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->

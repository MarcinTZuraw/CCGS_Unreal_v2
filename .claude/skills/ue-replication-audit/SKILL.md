---
name: ue-replication-audit
description: "Audit Unreal multiplayer code - property replication, RPC rules, ownership/authority, relevancy and dormancy, push model/Iris readiness, bandwidth and prediction testing."
owners: [ue-replication-specialist, network-programmer]
argument-hint: "[class-or-system]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-replication-audit

**Responsible agents:** `ue-replication-specialist`, `network-programmer`, `security-engineer`, `ue-gas-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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

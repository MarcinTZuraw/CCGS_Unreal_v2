---
name: ue-sec-server-rpc-validation
description: "MUST use when a Server RPC is added or reviewed: server-side checks of every client argument (range, ownership, cooldown, rate), WithValidation only for hard kicks, HasAuthority gates, no client-trusted damage, currency or position."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [security-engineer, ue-replication-specialist, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [cpp, blueprint]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["server RPC", "WithValidation", "_Validate", "cheat", "authority", "client input validation"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Security: validating every Server RPC (WithValidation, authority, rate and range checks)

Every Server RPC is an input from an untrusted machine. This skill turns that rule into a concrete review: what each argument may be, who may call it, how often, and what happens on a bad call.

## Engine facts used (checked on both pins)

- `UFUNCTION(Server, Reliable|Unreliable, WithValidation)` generates a `_Validate` function; returning false disconnects the calling client (both pins).
- `AActor::HasAuthority()`, `GetLocalRole()`/`GetRemoteRole()`, owner checks through `GetOwner()` / `GetNetConnection()` (both pins).
- Existing CCGS skills: `security-audit` (whole-project audit), `ue-cpp-networking-replication` (RPC mechanics), `ue-replication-audit` (replication review).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A new Server RPC or server-side Blueprint event takes client data.
- A cheat report names damage, currency, inventory or teleport exploits.

## When not to use

RPC mechanics and reliability (`ue-cpp-networking-replication`), whole-project audit (`security-audit`), save tampering (`ue-sec-save-integrity`).

## Workflow

1. List every Server RPC in the scope (C++ `UFUNCTION(Server...)` and Blueprint events set to Run on Server) with its arguments.
2. For each argument write the allowed range or set, and check it on the server in the RPC body: clamp or reject, never trust client-computed results (damage, price, hit result, final position).
3. Check the caller: the actor must be owned by the calling connection, and state-changing calls need `HasAuthority()` on the server path.
4. Add rate and cooldown limits for spammable calls; log rejected calls with the player id and reason.
5. Use `WithValidation`/`_Validate` returning false only for impossible input (proof of cheating), because it kicks the player; soft errors are rejected in the body.
6. Write one negative test per RPC (out-of-range value, wrong owner, burst of calls) and run it in multiplayer PIE or a dedicated-server test.

## Verify

- Table of RPCs with bounds and the check location (file:line).
- Negative test log showing rejected calls and no state change.

## Gotchas

- Blueprint "Run on Server" events have no `_Validate`; checks must be in the graph.
- Client-side prediction must still be confirmed by the server.
- Reliable RPC spam can saturate the channel; rate limits protect bandwidth too.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `security-audit`
- `ue-cpp-networking-replication`
- `ue-replication-audit`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Server RPC or server-run Blueprint event takes client data. Do NOT use it for: RPC mechanics and reliability (`ue-cpp-networking-replication`), whole-project audit (`security-audit`), save tampering (`ue-sec-save-integrity`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Inventory Server RPCs and arguments.
3. Write and enforce server-side argument bounds.
4. Check ownership and authority.
5. Add rate limits and rejection logging.
6. Reserve _Validate=false for impossible input.
7. Run one negative test per RPC.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER accept client-computed damage, currency, item grants or final positions without a server check.
- NEVER kick through `_Validate` for values that can occur through lag or rounding.
- NEVER log personal data in rejection logs; use the player id only.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the RPC table with bounds and code locations, and the negative-test log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] All Server RPCs listed
- [ ] Bounds enforced server-side
- [ ] Ownership/authority checked
- [ ] Rate limits
- [ ] Negative tests run

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: multiplayer PIE runs client and server in one process; also test a dedicated server build before signing off.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

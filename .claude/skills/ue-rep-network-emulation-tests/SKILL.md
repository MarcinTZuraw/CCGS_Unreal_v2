---
name: ue-rep-network-emulation-tests
description: "MUST use when multiplayer features must be tested under latency and loss: PIE network emulation profiles (FPacketSimulationSettings PktLag/PktLoss/PktDup/PktOrder), dedicated server runs, and pass criteria per feature."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-replication-specialist, qa-lead, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [QA, programming]
  content_kinds: [config]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["network emulation", "PktLag", "PktLoss", "FPacketSimulationSettings", "multiplayer PIE", "dedicated server test"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Replication: testing under bad network conditions (packet lag/loss emulation)

Features that work on a LAN often break at 150 ms and 2% loss. Testing with emulation before every multiplayer sign-off catches desync and rubber-banding early.

## Engine facts used (checked on both pins)

- `FPacketSimulationSettings` fields `PktLag`, `PktLagVariance`, `PktLoss`, `PktDup`, `PktOrder`; editor network emulation profiles (`PktEmulationProfile`) (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A multiplayer feature is ready for review.

## When not to use

bandwidth profiling (`ue-nianet-network-profiler`), Iris setup (`ue-iris-replication`).

## Workflow

1. Define profiles: good (30 ms), average (100 ms, 1% loss), bad (200 ms, 5% loss, reorder).
2. Run multiplayer PIE with emulation enabled for the clients, then a dedicated server build.
3. Write pass criteria per feature (no duplicate pickups, hit registration within tolerance, no stuck states).
4. Record each run with profile, pin and result.

## Verify

- Run table: feature, profile, pin, pass/fail, log path.

## Gotchas

- Emulation only affects packets that go through the net driver; single-process PIE hides some issues.
- Settings left on in config affect other tests.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-replication-audit`
- `ue-cpp-networking-replication`
- `ue-headless-tests`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a multiplayer feature is tested before sign-off. Do NOT use it for: bandwidth profiling (`ue-nianet-network-profiler`), Iris setup (`ue-iris-replication`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define emulation profiles.
3. Run PIE and dedicated server.
4. Pass criteria per feature.
5. Record runs.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER sign off multiplayer features tested only without emulation.
- NEVER commit emulation enabled in default config.
- NEVER treat PIE results as dedicated-server results.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the run table with logs.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Profiles defined
- [ ] PIE + dedicated runs
- [ ] Criteria written
- [ ] Runs recorded

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no pin difference for packet simulation settings.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

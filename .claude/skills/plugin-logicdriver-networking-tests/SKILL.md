---
name: plugin-logicdriver-networking-tests
description: "Use when Logic Driver machines run in multiplayer or need tests: component network settings (SetCanInstanceNetworkTick, authority checks via ISMStateMachineInterface), server-driven transitions, and tests with a test context object."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, qa-lead, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin SMSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [SMSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, qa]
  content_kinds: [blueprint, cpp]
  engine_574: "plugin installed (1.7.3); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.7.4); workflow NOT ASSESSED until run"
  trigger_keywords: ["Logic Driver networking", "SetCanInstanceNetworkTick", "replicated state machine", "SMTestContext", "authority"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `SMSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Logic Driver Lite: replicated state machines and automated tests

In multiplayer, the server must own transitions and clients follow. Tests that drive a machine through its states catch broken transitions early.

## What the plugin contains (read-only analysis)

- `ISMStateMachineInterface`: `HasAuthority`, `IsConfiguredForNetworking`, `IsSimulatedProxy`; `USMStateMachineComponent::SetCanInstanceNetworkTick`, `CopySettingsFromOtherComponent`; `USMNodeInstance::GetNetworkInterface`.
- `SMTestContext.h` in the plugin shows the test-object pattern (counters for entry/update/end and transition evaluation).
- Modules `SMSystem` (runtime) and `SMSystemEditor`; depends on GameplayTagsEditor. Settings class `USMRuntimeSettings`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Logic Driver Lite (SMSystem) 1.7.3 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Logic Driver Lite (SMSystem) 1.7.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LogicDri3d9d6486f8d8V14/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A Logic Driver machine affects replicated gameplay.

## When not to use

basic machines (`plugin-logicdriver-state-machines`), general replication (`ue-cpp-networking-replication`).

## Workflow

1. Configure the component for networking and decide who evaluates transitions (server).
2. Gate side effects with authority checks.
3. Run a listen-server plus client test with network emulation and compare states.
4. Write an automation test that drives the machine through all states with a small context object.
5. Log state changes on both sides.

## Verify

- Two-player test log with matching states and automation test results.

## Gotchas found in the plugin

- Clients evaluating transitions locally desync.
- Late joiners need the current state, not history.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13/` (read-only; never copied into the project)

## Related skills

- `ue-cpp-networking-replication`
- `ue-rep-network-emulation-tests`
- `plugin-logicdriver-state-machines`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Logic Driver machines are replicated or tested. Do NOT use it for: basic machines (`plugin-logicdriver-state-machines`), general replication (`ue-cpp-networking-replication`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Configure the component for networking and decide who evaluates transitions (server).
3. Gate side effects with authority checks.
4. Run a listen-server plus client test with network emulation and compare states.
5. Write an automation test that drives the machine through all states with a small context object.
6. Log state changes on both sides.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Logic Driver Lite (SMSystem) is installed for both pins (1.7.3 on 5.7.4, 1.7.4 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER let clients drive authoritative transitions.
- NEVER ship networked machines without a lag test.
- NEVER skip automated state coverage.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: test logs on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Network config
- [ ] Authority gates
- [ ] Lag test
- [ ] Automation test
- [ ] Logs

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Logic Driver Lite (SMSystem) 1.7.3 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Logic Driver Lite (SMSystem) 1.7.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LogicDri3d9d6486f8d8V14/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) SMSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

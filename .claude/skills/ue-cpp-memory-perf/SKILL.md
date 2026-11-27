---
name: ue-cpp-memory-perf
description: "C++/UObject memory and hot-path performance discipline. Use when auditing NewObject/Tick ownership, Insights captures, or UPROPERTY/TObjectPtr rules on pins 5.7.4/5.8.4."
owners: [lead-programmer, performance-analyst, unreal-specialist]
argument-hint: "[plan|execute|audit]"
user-invocable: false
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Bash(python tools/ue_engine_path.py *), Bash(py tools/ue_engine_path.py *), Bash(python tools/ask.py *), Bash(py tools/ask.py *)
model: sonnet
---

# ue-cpp-memory-perf

**Responsible agents:** `lead-programmer`, `performance-analyst`, `unreal-specialist`.
Unreal-only AAA workflow pack. Pins: **5.7.4** and **5.8.4**. Runner: `python tools/ue_run.py` (new, build, python, test, package, launch, shot). Editor bridge: on 5.8.4 the built-in MCP server ([docs/UNREAL-MCP-58.md](../../../docs/UNREAL-MCP-58.md)); on 5.7.4 headless editor Python through `tools/ue_run.py python`; UnrealClaude is optional (auto-approve stays false).

## Availability per engine pin

| Pin | Status |
|---|---|
| 5.7.4 | Engine-agnostic C++ discipline + UE UObject/GC model. STL is a tool, not a perf guarantee. |
| 5.8.4 | Same; verify any new container/API against 5.8 headers before use. |

## Required plugins (allowlist gate)

The allowlist is the `engine_plugins` list for the active pin in `project.yaml` (`ue_5_7_4` / `ue_5_8_4`).

- None beyond the active engine pin. This is a C++/UE memory discipline pack.


If `project.yaml` `engine_plugins` has no list for the active pin, propose this pack's plugins to the owner: `python tools/ask.py ask --section engine_plugins --question "Enable <plugins> for <pin>?" --by <agent> --why "<pack> needs them"`. After the owner approves, write the list to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then continue. Until then produce the plan and gaps only; never enable a plugin or invent Content without that approval.

## Deep skills (consult, do not duplicate)

- `ue-cpp-conventions`
- `ue-cpp-async-threading`
- `ue-core-types-and-containers`
- `ue-debugging-techniques`
- `ue-insights-profile`
- `disc-performance-optimization`
- `ue5-cpp-programmer`

## Before you start

1. Read `docs/engine-reference/unreal/VERSION.md` and the `engine_plugins` list for the pin in `project.yaml`.
2. `python tools/ue_engine_path.py` → must be CONSISTENT.
3. Lock edit paths: `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
4. Missing design facts → `python tools/ask.py` / `/gap-fill`. Never invent.

## Steps

1. Pin resolve. Read performance budgets doc; missing approved budgets → NOT ASSESSED for PASS claims.
2. Ownership & lifetime: UPROPERTY/TObjectPtr for UObject; TSharedPtr/TUniquePtr/TWeakPtr for non-UObject; no raw owning pointers.
3. RAII: scope guards, FScopeLock, no naked new/delete on gameplay paths.
4. Hot paths: forbid per-frame heap alloc / logging / TArray reallocation without reserve; prefer frame allocators / object pools where evidenced.
5. Cache locality: contiguous arrays of POD/structs over pointer-chasing UObject graphs on tick-critical loops.
6. Threading: `/ue-cpp-async-threading` — game thread rules, AsyncTask, no UObject touch off-GT without documented API.
7. Profiling: CPU/GPU via `/ue-insights-profile` / Unreal Insights; no PASS without capture evidence.
8. Streaming: World Partition / asset async load budgets; align with `/ue-world-partition`.
9. UObject/GC/reflection: no GC storms; cluster/keep flags only with measured need.
10. BP↔C++: hot logic in C++; BP for data/wiring (`/ue-bp-cpp-boundary`).
11. AI/NPC/sectors: significance + time-slicing; hand to `ue-npc-sector-ai`.

## Output

Perf/memory audit with 10-point checklist + Insights evidence paths + verdict.

## Next step

Hand the verdict to the reviewer in `hierarchy.json`. For packaging claims use `/ue-build-package`.

## AAA quality gate (Unreal-only)

- Pins: Unreal Engine **5.7.4** and **5.8.4** only (`project.yaml` `engine.version`).
- No multi-engine fallbacks. Owners and reviewers come from `production/team/hierarchy.json`.
- UnrealClaude script auto-approve stays **false**; editor actions require consent.
- Evidence required for done: files, logs, or `python tools/step.py ok` proof.
- Performance: respect budgets in `docs/standards/performance-budgets.md` when claiming PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when C++/UObject memory or gameplay hot-path performance discipline is audited or enforced.

### 2. Mandatory steps (in order)

1. Resolve the pin; stop unless CONSISTENT.
2. Identify hot paths and UObject ownership (UPROPERTY/TObjectPtr) in the named modules.
3. Capture or cite Insights/stat evidence before claiming gains.
4. Link `/ue-insights-profile` and performance budgets doc.
5. Produce findings table with severity and evidence paths.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER hold raw UObject pointers without UPROPERTY or TObjectPtr on hot paths.
- NEVER claim PASS without Insights or stat evidence.
- NEVER invent frame-time numbers.

### 4. Definition of Done (evidence required)

- Required evidence: findings table, Insights/stat capture path or explicit NOT ASSESSED, and pin; FAIL if numbers lack capture.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Hot paths listed
- [ ] UObject ownership checked
- [ ] Capture or NOT ASSESSED
- [ ] Budgets cited

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Standard UObject rules; Insights available in editor toolchain. |
| 5.8.4 | Same; verify 5.8 Insights UI names if citing menus. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NewObject in Tick without pooling note.
- 5.8.4: comparing 5.8 captures to 5.7 budgets without stating pin.

### 8. Sources

- CCGS-authored skill (this repository)
- `project.yaml` (`engine_plugins`)
- `tools/ue_run.py`
- `docs/engine-reference/unreal/VERSION.md`
- `tools/ue_engine_path.py`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/?application_version=5.8
<!-- skill-contract:end -->


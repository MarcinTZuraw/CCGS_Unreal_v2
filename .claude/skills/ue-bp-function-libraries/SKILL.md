---
name: ue-bp-function-libraries
description: "MUST use when reusable Blueprint helpers are created: UBlueprintFunctionLibrary (C++ or Blueprint), macro libraries, BlueprintPure cost (re-evaluated per pin), world context, and when to move a helper to C++."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, gameplay-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [blueprint, cpp]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["Blueprint Function Library", "UBlueprintFunctionLibrary", "macro library", "pure function", "BlueprintPure"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Blueprint: function libraries, macro libraries and pure vs impure nodes

Shared helpers prevent copy-pasted graphs. The main traps are pure nodes doing heavy work many times and libraries that hard-reference content.

## Engine facts used (checked on both pins)

- `UBlueprintFunctionLibrary` with static `UFUNCTION(BlueprintCallable|BlueprintPure, meta=(WorldContext=...))` (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- The same graph appears in several Blueprints.

## When not to use

communication patterns (`ue-bp-communication-patterns`), Blueprint/C++ split (`ue-bp-cpp-boundary`).

## Workflow

1. Collect duplicated graphs and decide: function library (stateless), macro library (flow with exec pins), component (stateful).
2. Mark nodes pure only when cheap and side-effect free; pure nodes run once per connected pin.
3. Pass world context explicitly where the helper needs the world.
4. Move hot or complex helpers to a C++ function library.
5. Keep libraries free of hard references to content assets.

## Verify

- List of replaced duplicates and the library assets; reference viewer of the library.

## Gotchas

- Macros are expanded inline and cannot be called from other assets' functions in all cases.
- A pure node feeding a loop body is evaluated every iteration.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-bp-communication-patterns`
- `ue-bp-cpp-boundary`
- `ue5-blueprint-specialist`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when reusable Blueprint helpers are created. Do NOT use it for: communication patterns (`ue-bp-communication-patterns`), Blueprint/C++ split (`ue-bp-cpp-boundary`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Find duplicated graphs and pick library type.
3. Pure only when cheap.
4. Explicit world context.
5. Hot helpers to C++.
6. No content hard refs.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mark expensive nodes pure.
- NEVER store state in function libraries.
- NEVER hard-reference content from shared libraries.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the duplicate list, the library assets, and their reference viewer.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Duplicates found
- [ ] Correct library type
- [ ] Pure checked
- [ ] World context
- [ ] No content refs

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no pin difference.
- 5.8.4: no pin difference.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

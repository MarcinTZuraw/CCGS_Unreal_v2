---
name: ue-bp-communication-patterns
description: "MUST use when Blueprints must talk to each other: direct references vs Blueprint interfaces vs event dispatchers (BlueprintAssignable) vs subsystems; avoiding cast chains that hard-load assets; documenting the choice."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, gameplay-programmer, game-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [blueprint]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["Blueprint interface", "event dispatcher", "direct reference", "cast", "BlueprintAssignable", "BlueprintImplementableEvent"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Blueprint: choosing communication (direct ref, interface, dispatcher, subsystem)

Most Blueprint spaghetti and memory bloat comes from casts and hard references between unrelated assets. This skill picks the lightest communication path for each case.

## Engine facts used (checked on both pins)

- C++ side of the same patterns (both pins): `UINTERFACE` + `BlueprintImplementableEvent`/`BlueprintNativeEvent`, `DECLARE_DYNAMIC_MULTICAST_DELEGATE` with `BlueprintAssignable`, `Execute_` calls for interfaces.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A new interaction between two Blueprints is built.
- Reference viewer shows a Blueprint pulling in many assets.

## When not to use

C++/Blueprint boundary decisions (`ue-bp-cpp-boundary`), general Blueprint work (`ue5-blueprint-specialist`).

## Workflow

1. Classify the link: one known target (direct reference), many unrelated targets with the same action (interface), one source many listeners (dispatcher), global service (subsystem).
2. Avoid casting to concrete Blueprint classes across systems; casts create hard references and load those assets.
3. Define interfaces and dispatchers in C++ or a small base Blueprint so they do not drag content.
4. Unbind dispatchers when listeners are destroyed.
5. Check the size map/reference viewer before and after.

## Verify

- Reference viewer or size-map screenshots before and after; list of links with chosen pattern.

## Gotchas

- Interface calls on actors that do not implement them silently do nothing.
- Dispatchers bound in construction scripts bind many times.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-bp-cpp-boundary`
- `ue5-blueprint-specialist`
- `ue-bp-function-libraries`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Blueprints must communicate. Do NOT use it for: C++/Blueprint boundary decisions (`ue-bp-cpp-boundary`), general Blueprint work (`ue5-blueprint-specialist`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Classify each link.
3. Remove cross-system casts.
4. Lightweight interface/dispatcher definitions.
5. Unbind on destroy.
6. Compare reference viewer before/after.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER cast to a concrete Blueprint across systems where an interface fits.
- NEVER leave dispatcher bindings on destroyed listeners.
- NEVER route global state through level Blueprints.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the link list and the reference/size-map comparison.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Links classified
- [ ] Casts removed
- [ ] Light definitions
- [ ] Unbinding
- [ ] Size map compared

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

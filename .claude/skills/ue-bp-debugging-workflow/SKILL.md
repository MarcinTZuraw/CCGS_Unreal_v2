---
name: ue-bp-debugging-workflow
description: "MUST use when a Blueprint bug is investigated: breakpoints and stepping, watch values, debug object selection, call stack, break on exceptions (bBreakOnExceptions), and replacing Print String spam with logged evidence."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, qa-lead, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, QA]
  content_kinds: [blueprint]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["Blueprint debugger", "breakpoints", "watch values", "Print String", "debug filter", "Blueprint call stack"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Blueprint: debugging with breakpoints, watches and the debug object filter

Blueprint bugs are found faster with the debugger than with Print String. This skill gives a repeatable procedure and the evidence to attach to the bug.

## Engine facts used (checked on both pins)

- `FKismetDebugUtilities` (breakpoints, watches) and the editor setting `bBreakOnExceptions` (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A Blueprint behaves wrongly in PIE.

## When not to use

performance profiling (`ue-insights-profile`), C++ debugging (`ue-debugging-techniques`).

## Workflow

1. Reproduce in PIE with a fixed seed or steps; write them down.
2. Select the debug object (the exact instance) in the Blueprint editor.
3. Set breakpoints at the entry of the suspect event and step; add watches on the inputs.
4. Enable break on exceptions to stop on accessed-none errors.
5. Record the call stack and values; fix; rerun the steps and attach the before/after log.

## Verify

- Repro steps, call stack/watches screenshot, and the after-fix run log.

## Gotchas

- Breakpoints in functions called from many instances stop on the first one unless filtered.
- Accessed-none warnings appear only at the end of PIE in the message log.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-debugging-techniques`
- `ue5-blueprint-specialist`
- `ue-bp-communication-patterns`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Blueprint bug is investigated. Do NOT use it for: performance profiling (`ue-insights-profile`), C++ debugging (`ue-debugging-techniques`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write repro steps.
3. Select debug instance.
4. Breakpoints and watches.
5. Break on exceptions.
6. Record, fix and rerun.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit leftover Print String debug nodes.
- NEVER close a bug without rerunning the repro.
- NEVER debug only in standalone without noting it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the repro steps, debugger capture, and after-fix log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Repro written
- [ ] Instance selected
- [ ] Watches
- [ ] Exceptions on
- [ ] Rerun proof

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

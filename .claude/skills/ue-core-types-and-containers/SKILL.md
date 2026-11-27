---
name: ue-core-types-and-containers
description: "Unreal core string and container types: FName, FText, FString, TArray, TMap, TSet; conversions, localization, slack, removal and hashing rules. MUST use when C++ chooses or converts string types or containers."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, ai-programmer, network-programmer, ui-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Core types: strings and containers

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Epic documents three string classes with different jobs. `FName` is a case-insensitive, immutable handle into a global name table (index plus instance number), compared by index and therefore cheap. `FText` is the localization-aware type for every user-facing string; `FText::AsCultureInvariant` / `INVTEXT` make non-localized text. `FString` is the only mutable, searchable string and therefore the most expensive. `TArray` is a value-type sequence container, `TMap` stores key/value pairs (`TMultiMap` allows duplicate keys) and `TSet` stores unique values; map and set keys need `operator==` and a non-member `GetTypeHash` overload, or custom KeyFuncs.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (string handling, FName, FText, FString, TArray, TMap pages; text identical to 5.8). `TArray`, `TMap`, `TSet`, `FName`, `FText`, `FString` present in the installed tree. |
| UE 5.8.4 | Documented (same page text). Same identifiers present. |

## When to use

- Choosing the string type for an identifier, a UI label or a log line.
- Choosing TArray vs TMap vs TSet for gameplay data, and sizing it.
- Reviewing code for per-frame string building or container reallocation.

## When not to use

Logging format and categories (`ue-logging-and-assertions`); localization pipeline and gather (`localize`); UPROPERTY reflection of containers (`ue5-cpp-programmer`).

## Workflow

1. Classify every string: identifier compared often -> `FName`; anything a player reads -> `FText`; text that is built, searched or edited -> `FString`.
2. Never round-trip user-facing text through `FString`: Epic states FText<->FString conversion is lossy and drops localization data.
3. Compare `FText` with its comparison functions (Epic: no overloaded comparison operators), and `FName` with `==` (index compare).
4. When looking up an `FName` that may not exist, use the constructor search type that does not add to the name table (Epic: Searching the Name Table).
5. Pick the container: ordered sequence -> `TArray`; lookup by key -> `TMap` (duplicate keys -> `TMultiMap`); membership -> `TSet`. Prefer `Emplace` over `Add` to avoid temporaries.
6. Reserve capacity when the final size is known (`Reserve`), and use `Reset` instead of `Empty` when the buffer will be refilled; check `GetSlack()` in tests if allocation matters.
7. Remove with `RemoveSwap`/`RemoveAtSwap` when order does not matter; plain `Remove` keeps order and shifts elements.
8. For custom key types provide `operator==` and `GetTypeHash`; document it next to the type.

## Verify

- A unit/automation test exercises the container code with the expected sizes and passes on the active pin.
- A review grep finds no `FString` used for UI labels and no `FText::ToString()` fed back into UI text.

## Gotchas

- `FName` is case-insensitive: two names differing only by case are the same name.
- Iterating a `TMap` yields `TPair` elements; sorting a map changes iteration order only until the next modification (Epic: Sort).
- `Remove` on `TArray` removes all equal elements, not only the first.
- `TArray` is a value type: passing it by value copies every element.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [String Handling (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/string-handling-in-unreal-engine?application_version=5.8)
- [String Handling (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/string-handling-in-unreal-engine?application_version=5.7)
- [FName (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/fname-in-unreal-engine?application_version=5.8)
- [FName (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/fname-in-unreal-engine?application_version=5.7)
- [FText (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/ftext-in-unreal-engine?application_version=5.8)
- [FText (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/ftext-in-unreal-engine?application_version=5.7)
- [FString (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/fstring-in-unreal-engine?application_version=5.8)
- [FString (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/fstring-in-unreal-engine?application_version=5.7)
- [TArray: Arrays (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/array-containers-in-unreal-engine?application_version=5.8)
- [TArray: Arrays (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/array-containers-in-unreal-engine?application_version=5.7)
- [TMap (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/map-containers-in-unreal-engine?application_version=5.8)
- [TMap (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/map-containers-in-unreal-engine?application_version=5.7)
- [TSet (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/set-containers-in-unreal-engine?application_version=5.8)
- [TSet (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/set-containers-in-unreal-engine?application_version=5.7)

## Related skills

- `ue5-cpp-programmer`
- `ue-logging-and-assertions`
- `localize`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when C++ chooses, converts or stores FName, FText, FString, TArray, TMap or TSet data. Do NOT use it for: Logging format and categories (`ue-logging-and-assertions`); localization pipeline and gather (`localize`); UPROPERTY reflection of containers ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Classify every string: identifier compared often -> `FName`; anything a player reads -> `FText`; text that is built, searched or edited -> `FString`.
3. Never round-trip user-facing text through `FString`: Epic states FText<->FString conversion is lossy and drops localization data.
4. Compare `FText` with its comparison functions (Epic: no overloaded comparison operators), and `FName` with `==` (index compare).
5. When looking up an `FName` that may not exist, use the constructor search type that does not add to the name table (Epic: Searching the Name Table).
6. Pick the container: ordered sequence -> `TArray`; lookup by key -> `TMap` (duplicate keys -> `TMultiMap`); membership -> `TSet`. Prefer `Emplace` ...
7. Reserve capacity when the final size is known (`Reserve`), and use `Reset` instead of `Empty` when the buffer will be refilled; check `GetSlack()` in ...
8. Remove with `RemoveSwap`/`RemoveAtSwap` when order does not matter; plain `Remove` keeps order and shifts elements.
9. For custom key types provide `operator==` and `GetTypeHash`; document it next to the type.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER convert player-facing FText to FString and back; NEVER build FStrings every frame for display.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>.Core;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed and a review grep (`rg "FString\(" Source/`) showing no FText round-trips.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Player-facing text is FText end to end
- [ ] Containers reserve capacity when the size is known
- [ ] Custom map/set keys provide operator== and GetTypeHash
- [ ] A unit/automation test exercises the container code with the expected sizes and passes on the active pin.
- [ ] A review grep finds no `FString` used for UI labels and no `FText::ToString()` fed back into UI text.
- [ ] `FName` is case-insensitive: two names differing only by case are the same name.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (string handling, FName, FText, FString, TArray, TMap pages; text identical to 5.8). `TArray`, `TMap`, `TSet`, `FName`, `FText`, `FString` present in the installed tree. |
| 5.8.4 | Documented (same page text). Same identifiers present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/string-handling-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/string-handling-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/fname-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/fname-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ftext-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ftext-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/fstring-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/fstring-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

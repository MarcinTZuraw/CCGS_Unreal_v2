---
name: ue-gas-effect-calculations
description: "MUST use when GameplayEffect numbers are designed or coded: plain modifiers vs UGameplayModMagnitudeCalculation vs UGameplayEffectExecutionCalculation, attribute capture definitions, SetByCaller tags, and a numeric test per formula."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-gas-specialist, gameplay-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [cpp, blueprint]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["GAS", "GameplayEffect", "UGameplayEffectExecutionCalculation", "UGameplayModMagnitudeCalculation", "SetByCaller", "attribute capture"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GAS: gameplay effect maths (modifiers, MMC, execution calculations, SetByCaller)

GAS offers three levels of effect maths. Picking the simplest one that fits keeps prediction working and keeps designers able to tune numbers in data.

## Engine facts used (checked on both pins)

- `UGameplayModMagnitudeCalculation::CalculateBaseMagnitude_Implementation` and `UGameplayEffectExecutionCalculation::Execute_Implementation` with `FGameplayEffectCustomExecutionParameters` / `Output` (both pins).
- `DECLARE_ATTRIBUTE_CAPTUREDEF` / `DEFINE_ATTRIBUTE_CAPTUREDEF`, `SetSetByCallerMagnitude`, `AssignTagSetByCallerMagnitude`, `GetSetByCallerMagnitude` (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A damage, healing or buff formula is added.
- Numbers differ between predicted and server results.

## When not to use

attribute definitions (`ue-gas-attribute-sets`), balancing values (`balance-check`).

## Workflow

1. Write the formula and its inputs; use a plain modifier with curve tables when it is linear.
2. Use an MMC when one magnitude depends on captured attributes; it stays predictable.
3. Use an execution calculation only for multi-attribute outputs (damage with armour and crit); executions are not predicted on clients.
4. Pass runtime values with SetByCaller tags; define the tags in the project tag list.
5. Write a numeric test per formula with fixed inputs and expected outputs.

## Verify

- Numeric test log with expected vs actual for each formula.

## Gotchas

- Execution calculations run only on the server for predicted abilities.
- Captured attributes snapshot at spec creation unless set to not snapshot.
- Missing SetByCaller values log an error and return 0.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-gas-attribute-sets`
- `ue-gas-setup`
- `balance-check`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when GameplayEffect maths is designed or coded. Do NOT use it for: attribute definitions (`ue-gas-attribute-sets`), balancing values (`balance-check`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the formula.
3. Plain modifier if possible.
4. MMC for single captured magnitudes.
5. Execution only when needed.
6. SetByCaller tags defined.
7. Numeric test per formula.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put balance constants in C++ when a curve table can hold them.
- NEVER read SetByCaller tags that are not defined.
- NEVER ship a formula without a numeric test.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the formula list with the chosen mechanism and the numeric test log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Formula written
- [ ] Simplest mechanism
- [ ] Tags defined
- [ ] Snapshot choice made
- [ ] Numeric tests

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no difference for these classes; see `ue-gas-setup` for 5.8 handle deprecations.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

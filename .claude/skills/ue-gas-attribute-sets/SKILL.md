---
name: ue-gas-attribute-sets
description: "MUST use when GAS attributes are defined or changed: UAttributeSet with FGameplayAttributeData, accessor macros, clamping in PreAttributeChange/PreAttributeBaseChange, meta attributes in PostGameplayEffectExecute, GAMEPLAYATTRIBUTE_REPNOTIFY."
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
  content_kinds: [cpp]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["GAS", "UAttributeSet", "FGameplayAttributeData", "ATTRIBUTE_ACCESSORS", "PreAttributeChange", "PostGameplayEffectExecute", "GAMEPLAYATTRIBUTE_REPNOTIFY"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GAS: attribute sets (definition, clamping, meta attributes, replication)

Attribute sets hold the numbers GAS changes. Most bugs come from clamping in the wrong place, from damage applied directly instead of through a meta attribute, or from missing replication notifies.

## Engine facts used (checked on both pins)

- `UAttributeSet`, `FGameplayAttributeData`, `GAMEPLAYATTRIBUTE_PROPERTY_GETTER` / `_VALUE_GETTER` / `_VALUE_SETTER` / `_VALUE_INITTER` (both pins).
- `PreAttributeChange`, `PreAttributeBaseChange`, `PostAttributeChange`, `PostGameplayEffectExecute` with `FGameplayEffectModCallbackData`; `GAMEPLAYATTRIBUTE_REPNOTIFY` (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A new stat (health, stamina, armour) is added.
- Values go out of range or desync.

## When not to use

initial GAS wiring (`ue-gas-setup`), effects maths (`ue-gas-effect-calculations`), ability tasks (`ue-gas-ability-tasks`).

## Workflow

1. Declare attributes as `FGameplayAttributeData` with accessor macros; one set per concern (vital, combat).
2. Clamp current values in `PreAttributeChange` and base values in `PreAttributeBaseChange`; final clamps after execution in `PostGameplayEffectExecute`.
3. Route damage and healing through meta attributes (not replicated) handled in `PostGameplayEffectExecute`.
4. Replicate persistent attributes with `DOREPLIFETIME_CONDITION_NOTIFY` and `GAMEPLAYATTRIBUTE_REPNOTIFY` in the OnRep.
5. Initialise from a data table or an init effect, not hard-coded constructors.
6. Test: apply effects past the limits and check clamped values on server and client.

## Verify

- Automation or PIE log showing clamped values on server and client after over-limit effects.

## Gotchas

- `PreAttributeChange` does not run for base value changes from instant effects; use `PreAttributeBaseChange`.
- Forgetting the REPNOTIFY macro breaks client prediction of attributes.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-gas-setup`
- `ue-gas-effect-calculations`
- `ue-gas-ability-tasks`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when GAS attributes are defined or changed. Do NOT use it for: initial GAS wiring (`ue-gas-setup`), effects maths (`ue-gas-effect-calculations`), ability tasks (`ue-gas-ability-tasks`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Declare attributes with accessors.
3. Clamp in the right callbacks.
4. Use meta attributes for damage/heal.
5. Replicate with REPNOTIFY.
6. Initialise from data.
7. Test limits on server and client.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER set attribute values directly from gameplay code instead of through effects (except init).
- NEVER replicate meta attributes.
- NEVER clamp only on the client.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the attribute set source paths and the limit-test log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Accessors
- [ ] Correct clamping callbacks
- [ ] Meta attributes
- [ ] REPNOTIFY
- [ ] Data-driven init
- [ ] Limit test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: check `ue-gas-setup` for the 5.8 deprecations that affect effect handles.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

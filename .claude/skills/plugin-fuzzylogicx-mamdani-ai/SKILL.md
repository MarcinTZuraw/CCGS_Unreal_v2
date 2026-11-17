---
name: plugin-fuzzylogicx-mamdani-ai
description: "Use UFuzzyLogicXComponent for Mamdani fuzzy inference in AI: configuration struct, fuzzification, rule format limits, defuzzification methods, JSON/txt import paths and packaging. Use when AI scoring uses fuzzy rules from this plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin FuzzyLogicX (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [FuzzyLogicX]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ai-programmer]
  content_kinds: [cpp, blueprint, config]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["fuzzy logic", "Mamdani", "defuzzification", "UFuzzyLogicXComponent", "AI decision"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `FuzzyLogicX`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/FuzzyLogicX`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# FuzzyLogicX: Mamdani fuzzy inference for AI decisions (UFuzzyLogicXComponent)

FuzzyLogicX implements a small Mamdani engine as an actor component. Inputs and one output are described by fuzzy sets (triangle or bell), rules are strings, and the crisp result comes from one of four defuzzification methods. It suits smooth AI judgements (aggression from health and distance) and needs care with its rule grammar and file paths.

## What the plugin contains (read-only analysis)

- `Source/FuzzyLogicX/Public/FuzzyLogicXComponent.h`: `InferMamdani(map of input values)`, `InferMamdaniFromConfiguration()`, `Fuzzification`, `Defuzzificate(outputs, method)`, `IsValid(rule)`, `IsValidRules()`, `TryImportConfiguration(path)`, `TryImportRules(path)`, `ExportConfiguration(path)`, `ExportRules(path)`; property `Configuration`.
- `Private/FuzzyLogicEngine/FLEngine.h`: `FFuzzyLogicEngineConfig` with `Inputs` (array of variables), one `Output`, `Rules` (strings); `EMfType` Triangle and Bell; `EDefuzzificationMethod` CenterOfGravity, Bisector, MeanOfMaxima, WeightedAverage.
- `Private/FuzzyLogicEngine/FuzzyRuleValidator.cpp`: valid rule = `IF <set> [AND|OR <set>] THEN <set>` - at most two antecedents, no NOT (commented out as future work); tokens are fuzzy set names.
- `Private/FuzzyLogicEngine/FLEngine.cpp`: import/export paths are `FPaths::ProjectContentDir()` + relative path (loose .json/.txt files under Content).
- Editor content (names only): `Content/Editor/FuzzyLogicLightEditor`, 11 `WBP_` widgets, 7 `BPI_` interfaces.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `FuzzyLogicX` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, IOS, Android, Linux, TVOS. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- An AI needs smooth decisions from a few continuous inputs (health, distance, ammo) in a prototype.
- Designers want readable IF/THEN rules instead of curve tables.

## When not to use

Behaviour structure (`ue-behavior-trees`, `ue-cpp-state-trees`), utility AI theory (`disc-ai-behavior-trees-utility-ai`) or rule authoring by designers (`plugin-fuzzylogicx-rule-authoring`).

## Workflow

1. Define inputs and the single output as variables with ranges and named sets (unique set names across all variables - rules refer to set names only).
2. Write rules within the grammar: one or two antecedents joined by AND or OR, no NOT; split longer logic into several rules.
3. Validate with `IsValidRules()` at BeginPlay in development builds and log any invalid rule.
4. Pick the defuzzification method and document why (CenterOfGravity for smooth blends, MeanOfMaxima for decisive picks).
5. Call `InferMamdani` at a throttled rate (for example in a BT service every 0.2-0.5 s), never per frame for many agents.
6. If configurations live in files, add their Content subfolder to "Additional Non-Asset Directories to Package"; loose files under Content are not cooked otherwise.

## Own recipe (`wlasny_PP`, written from scratch)

Own triangle membership helper for unit tests (written from scratch):

```cpp
// wlasny_PP: reference membership for test oracles.
static float OurTriangle(float X, float A, float B, float C)
{
    if (X <= A || X >= C) { return 0.f; }
    return X < B ? (X - A) / (B - A) : (C - X) / (C - B);
}
```

## Verify

- Automation test feeding fixed inputs and comparing the crisp output with a hand-computed expected value.
- Cooked build log or runtime log proving the rule file loads from the packaged directory.

## Gotchas found in the plugin

- Rules cannot use NOT and allow at most two antecedents.
- Files under Content are loose files: not packaged unless listed as non-asset directories.
- Only one output variable per configuration; use several components for several outputs.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Cooking Content (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine?application_version=5.7)
- [Cooking Content (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/FuzzyLogicX/` (read-only; never copied into the project)

## Related skills

- `plugin-fuzzylogicx-rule-authoring`
- `disc-ai-behavior-trees-utility-ai`
- `ue-behavior-trees`
- `ue-build-package`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AI decisions are computed with the FuzzyLogicX component or its rule/configuration files. Do NOT use it for: Behaviour structure (`ue-behavior-trees`, `ue-cpp-state-trees`), utility AI theory (`disc-ai-behavior-trees-utility-ai`) or rule authoring by designers (`plugin-fuzzylogicx-rule-authoring`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the variable table (inputs, output, ranges, set names, membership type and parameters) and confirm set names are unique.
3. Write rules within the two-antecedent AND/OR grammar and run `IsValidRules()`.
4. Choose and justify the defuzzification method.
5. Integrate inference at a throttled rate and measure its cost with the expected agent count.
6. Check packaging of configuration/rule files (non-asset directories) in a cooked build.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER write rules outside the validated grammar (NOT, three antecedents).
- NEVER run inference per frame for many agents.
- NEVER ship a build that loads rule files without the non-asset directory packaging check.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the variable and rule table, `IsValidRules()` log, an automation test with expected vs actual crisp output on 5.7.4, and a cooked-build log showing the rule file loaded.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Set names are unique across variables
- [ ] All rules pass IsValidRules
- [ ] Defuzzification choice documented
- [ ] Inference throttled and measured
- [ ] Rule files packaged and loaded in a cooked build

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `FuzzyLogicX` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, IOS, Android, Linux, TVOS. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: paths are relative to `ProjectContentDir()`; an absolute path is appended to it and fails.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) FuzzyLogicX tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Cooking Content (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine?application_version=5.7)
- [Cooking Content (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

---
name: plugin-resourcecomp-damage-modifiers
description: "Author UDamageModificationData rules for UHealthResource: channel, Add/Multiply/Override/Modify_From_DamageType, bone and damage-type whitelists, range bands, rule order. Use when armour, headshots or resistances are designed or debugged."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, gameplay-programmer, qa-tester, game-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ResourceCompPlugin (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ResourceCompPlugin]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [systems-designer, gameplay-programmer, qa]
  content_kinds: [cpp, blueprint, dataasset]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["damage modifier", "armor", "headshot", "weak spot", "UDamageModificationData", "resistance"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ResourceCompPlugin`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ResourceCompPlugin`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# ResourceCompPlugin: damage modification rules (armour, weak spots, resistances, range falloff)

`UHealthResource` passes every incoming engine damage event (any, point, radial) through an ordered list of modification rules before draining health. Rules can come from Data Assets, so designers can build armour sets, weak spots and resistances without code. The order and an early return make this list behave like a small program, which is exactly where balance bugs hide.

## What the plugin contains (read-only analysis)

- `Source/ResourceCompPlugin/Public/Data/DamageModificationData.h`: `FIncomingDamageModification` with `ModificationName`, `DamageChannel` (AllChannels, PointDamage, RadialDamage, GenericDamage), `ModificationType` (Add_Damage, Multiply_Damage, Override_Damage, Modify_From_DamageType), `Magnitude`, `WhitelistedBoneNames`, `MinimumRange`, `MaximumRange`, `WhitelistedDamageTypes`, `bWhitelistChildDamageTypes`; asset class `UDamageModificationData : UPrimaryDataAsset` with `Modifications` and `GetAllModificationNames()`.
- `Private/Components/Health/HealthResource.cpp` `ModifyDamage`: rules are applied in array order; Override returns its magnitude immediately and ignores later rules; Add and Multiply accumulate; Modify_From_DamageType calls `IDamageTypeModificationInterface::ModifyDamage` on the damage type CDO.
- Binding: `BindDamageDelegates` adds handlers to the owner's `OnTakeAnyDamage`, `OnTakePointDamage`, `OnTakeRadialDamage`; point and radial handlers set `bBlockDamage` so the following any-damage callback is skipped (no double hit).
- Runtime API: `GiveModifier(rule, insertAt)`, `GiveModificationData(asset, beginInsertAt)`, `RemoveModifier(name)`, `HasModifications(names)`; library `GiveModificationDataToActor`, `RemoveModificationFromActor`, `ActorImplementsAnyModification`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `ResourceCompPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 and Mac. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Armour, shields, headshot multipliers, fire resistance or explosion falloff are designed for a prototype on this plugin.
- A hit deals unexpected damage and the rule list must be traced.

## When not to use

Resource regen tuning (`plugin-resourcecomp-resource-setup`) or GAS damage executions (`ue-gas-setup`).

## Workflow

1. Write each rule as a line: name, channel, type, magnitude, bones, damage types (+children), range band; then order the lines deliberately - order is semantics.
2. Put Override rules last unless they must cancel everything after them (an Override returns at once).
3. Group rules into Data Assets per gameplay concept (ArmourLight, HelmetHeavy) and give them with `GiveModificationData`; insert with `beginInsertAt` when a buff must run before armour.
4. Bone whitelists apply only to point damage; check bone names against the Skeletal Mesh (for example head, spine_03) before relying on them.
5. Range is measured from the damage origin (DamageCauser location for any/point, Origin for radial) to the owner; a 0 bound means unlimited.
6. Use `Modify_From_DamageType` only with damage type classes that implement `IDamageTypeModificationInterface`.
7. Build a test matrix (damage type x channel x bone x distance) with expected numbers and run it as an automation test or a scripted test map.

## Own recipe (`wlasny_PP`, written from scratch)

Own expected-value helper for the QA matrix (written from scratch, not plugin code):

```cpp
// wlasny_PP: evaluates an ordered rule list the same way our design sheet does, for test oracles.
float OurExpectedDamage(float In, const TArray<FOurRule>& Rules)
{
    float D = In;
    for (const FOurRule& R : Rules)
    {
        if (!R.Matches()) { continue; }
        if (R.Kind == EOurRuleKind::Override) { return R.Value; }  // later rules never run
        D = (R.Kind == EOurRuleKind::Add) ? D + R.Value : D * R.Value;
    }
    return D;
}
```

## Verify

- Automation or scripted test map that applies each matrix row with `ApplyPointDamage`/`ApplyRadialDamage` and logs the drained amount next to the expected value.
- Toggle `bDebug` on the health component to see the per-channel on-screen value.

## Gotchas found in the plugin

- The any-damage handler reads `DamageCauser->GetActorLocation()` without a null check; `ApplyDamage` with no causer can crash.
- `ModificationAcceptsDamageType` dereferences the damage type; a null damage type with a whitelist crashes.
- An Override rule early in the list silently disables every rule after it.
- Bone whitelists are ignored for radial and generic damage.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ResourceCompPlugin/` (read-only; never copied into the project)

## Related skills

- `plugin-resourcecomp-resource-setup`
- `balance-check`
- `ue-automation-tests`
- `ue5-cpp-programmer`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when armour, weak spots, resistances or damage falloff are authored or debugged with ResourceCompPlugin damage modification data. Do NOT use it for: Resource regen tuning (`plugin-resourcecomp-resource-setup`) or GAS damage executions (`ue-gas-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the ordered rule sheet (name, channel, type, magnitude, bones, damage types, child flag, range band) for every asset touched.
3. Check bone names against the target skeleton and damage type classes against the project classes.
4. Confirm order effects: Override returns immediately, Add/Multiply accumulate in array order, insert positions of runtime rules.
5. Build the damage test matrix with expected values and run it in a test map or automation test.
6. Run negative tests: null DamageCauser, null DamageType, rules with whitelists against unlisted types.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER apply damage through this component without a DamageCauser actor (the plugin dereferences it).
- NEVER place an Override rule before rules that must still apply.
- NEVER trust a balance number that was not produced by the test matrix run.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the ordered rule sheet, the test matrix with expected vs measured values from a 5.7.4 PIE or automation run (log path), and the negative-test log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Rule order is written and justified
- [ ] Override rules are placed deliberately
- [ ] Bone names were checked on the target skeleton
- [ ] Matrix expected vs measured values agree
- [ ] Null causer/type cases are guarded by our caller code

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ResourceCompPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 and Mac. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: engine damage order on 5.7.4: point/radial callbacks fire before the any-damage callback; the plugin relies on that order through `bBlockDamage`.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ResourceCompPlugin tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

---
name: ue-niagara-custom-modules
description: "Writing custom Niagara modules: Script Editor, Module Usage Bitmask, dependencies, Expose to Library, deprecation, module and emitter versioning with optional Python upgrade scripts. MUST use when a team creates or changes a shared Niagara module."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, engine-programmer, tools-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Custom Niagara modules

Custom modules are Niagara Scripts authored in the Niagara Script Editor. Script properties documented by Epic include Module Usage Bitmask (which stages may reference the module), Category, Provided and Required Dependencies, Deprecated with a message and replacement, an experimental message and Expose to Library. Built-in versioning (Versioning button) lets a module or a saved emitter asset publish versions: Is Exposed Version, Is Visible in Version Select, change notes, and an optional Python upgrade script (Direct Text Entry or an external asset; Epic marks the Python part experimental). Without versioning, edits push straight into every asset that uses the module.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Creating Custom Modules, Script Editor Reference, Versioning Modules and Emitters; text identical to 5.8). |
| UE 5.8.4 | Documented (same text). |

## When to use

- A reusable behaviour is missing from the shipped module library.
- A shared module or emitter used by many systems must change safely.
- A module needs a deprecation path.

## When not to use

Using shipped modules in a system (`ue-niagara-vfx`); performance audit (`ue-niagara-vfx` budget audit section); C++ data interfaces (`ue-plugin-dev` plus engine source).

## Workflow

1. Check the shipped module references first; write why no existing module fits.
2. Create the module script, set Module Usage Bitmask to only the stages it supports, and fill Category and description.
3. Declare Required and Provided Dependencies so the stack warns when the order is wrong.
4. Enable versioning before the first shared use; publish v1 as the exposed version.
5. For changes create a new version, keep it hidden from Version Select while testing, then expose it with change notes.
6. If property mapping between versions is ambiguous add a Python upgrade script and test it on a copy of a dependent system.
7. Deprecate replaced modules with a message and suggested replacement instead of deleting them.
8. Profile one system using the module at worst-case count before exposing a version.

## Verify

- A dependent test system upgraded to the new version compiles without stack errors on the active pin.
- Version notes and the dependency list are visible in the module asset (screenshot).

## Gotchas

- Unversioned edits change every existing system immediately.
- Versioning is not source control: commit the asset to Git/Perforce as well (Epic).
- A wrong Module Usage Bitmask lets the module be added to stages where its attributes do not exist.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Creating Custom Modules (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-custom-modules-in-niagara-effects-for-unreal-engine?application_version=5.8)
- [Creating Custom Modules (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-custom-modules-in-niagara-effects-for-unreal-engine?application_version=5.7)
- [Niagara Script Editor Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/script-editor-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Niagara Script Editor Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/script-editor-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Versioning Modules and Emitters (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/versioning-modules-and-emitters-in-niagara-effects-for-unreal-engine?application_version=5.8)
- [Versioning Modules and Emitters (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/versioning-modules-and-emitters-in-niagara-effects-for-unreal-engine?application_version=5.7)

## Related skills

- `ue-niagara-vfx`
- `ue-niagara-vfx`
- `ue-niagara-sequenced-effects`
- `ue-source-control`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a team creates or changes a shared custom Niagara module or emitter. Do NOT use it for: Using shipped modules in a system (`ue-niagara-vfx`); performance audit (`ue-niagara-vfx` budget audit section); C++ data interfaces (`ue-plugin-dev` ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Check the shipped module references first; write why no existing module fits.
3. Create the module script, set Module Usage Bitmask to only the stages it supports, and fill Category and description.
4. Declare Required and Provided Dependencies so the stack warns when the order is wrong.
5. Enable versioning before the first shared use; publish v1 as the exposed version.
6. For changes create a new version, keep it hidden from Version Select while testing, then expose it with change notes.
7. If property mapping between versions is ambiguous add a Python upgrade script and test it on a copy of a dependent system.
8. Deprecate replaced modules with a message and suggested replacement instead of deleting them.
9. Profile one system using the module at worst-case count before exposing a version.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER edit a shared unversioned module in place; NEVER delete a module still used instead of deprecating it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a dependent system upgraded to the new module version with no stack errors in `-run=DataValidation` and the version notes screenshot.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Module Usage Bitmask matches supported stages
- [ ] Dependencies are declared
- [ ] New versions stay hidden until tested
- [ ] A dependent test system upgraded to the new version compiles without stack errors on the active pin.
- [ ] Version notes and the dependency list are visible in the module asset (screenshot).
- [ ] Unversioned edits change every existing system immediately.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Creating Custom Modules, Script Editor Reference, Versioning Modules and Emitters; text identical to 5.8). |
| 5.8.4 | Documented (same text). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-custom-modules-in-niagara-effects-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-custom-modules-in-niagara-effects-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/script-editor-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/script-editor-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/versioning-modules-and-emitters-in-niagara-effects-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/versioning-modules-and-emitters-in-niagara-effects-for-unreal-engine?application_version=5.7
<!-- skill-contract:end -->

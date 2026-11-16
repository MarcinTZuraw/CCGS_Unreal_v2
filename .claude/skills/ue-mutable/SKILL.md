---
name: ue-mutable
description: "Mutable runtime skeletal mesh customization: 5.7 Dataless Customizable Objects (Experimental); 5.8 production ready, skeletal mesh pin, parallel updates for crowds. Plugins Mutable. MUST use when customisable characters or objects use Mutable."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, gameplay-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Mutable (Customizable Objects)

Mutable generates skeletal meshes, materials and textures at runtime from Customizable Objects (character creators, gear variations). Dataless objects evaluate parameters at runtime instead of compile time for faster compiles, smaller packages and normal encryption/packaging.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available; Dataless Mutable Experimental. |
| UE 5.8.4 | Production ready. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Mutable` | Mutable | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MutableClothing` | Mutable Clothing | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MutableDataflow` | Mutable Dataflow Extensions | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MutableAssetUserData` | Mutable Asset User Data | 5.8.4 | 5.8.4: true |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Character customization systems; variation for crowds.

## When not to use

Static variants only - plain assets are simpler.

## Workflow

1. Enable Mutable; author a Customizable Object.
2. Consider converting to dataless (5.7 Experimental, 5.8 production) for iteration and patching; it is optimised for mesh operations and simple texture composition.
3. 5.8: use the skeletal mesh pin instead of per-section work; parallel updates help crowd throughput.

## Verify

- Measure generation time and memory per instance on target hardware.

## Gotchas

- On 5.7.4 dataless is Experimental - sign-off needed.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Dataless Mutable](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#datalessmutable(experimental))
- [UE 5.8 release notes - Mutable](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mutable)

## Related skills

- `ue-metahuman-crowds`
- `ue-chaos-cloth`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when customisable characters or objects use Mutable. Do NOT use it for: Static variants only - plain assets are simpler.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable Mutable; author a Customizable Object.
3. Consider converting to dataless (5.7 Experimental, 5.8 production) for iteration and patching; it is optimised for mesh operations and simple texture ...
4. 5.8: use the skeletal mesh pin instead of per-section work; parallel updates help crowd throughput.
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER ship a Customizable Object without testing every option combination budget.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the compiled Customizable Object with its compile log and a Standalone `stat unit` capture.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Worst-case combinations are measured
- [ ] Options are data-driven
- [ ] Feature status per pin is recorded
- [ ] Measure generation time and memory per instance on target hardware.
- [ ] On 5.7.4 dataless is Experimental - sign-off needed.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Available; Dataless Mutable Experimental. |
| 5.8.4 | Production ready. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Mutable` (Mutable): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `MutableClothing` (Mutable Clothing): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `MutableDataflow` (Mutable Dataflow Extensions): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `MutableAssetUserData` (Mutable Asset User Data): present in 5.8.4; EnabledByDefault 5.8.4: true - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#datalessmutable(experimental)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mutable
<!-- skill-contract:end -->

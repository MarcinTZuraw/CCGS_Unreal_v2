---
name: ue-metasound-node-config
description: "MetaSound programmer features: Node Configuration (5.7; 5.8 Experimental expansions, FClassInterface stable), MetaSound Templates (5.8 Experimental). MUST use when MetaSound node configuration features are used."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [audio-director, engine-programmer, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** audio-director, engine-programmer, sound-designer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MetaSound Node Configuration, Templates and CAT

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Node Configuration lets a MetaSound node change its own inputs/outputs via the Details panel; Templates (5.8) are C++ UStructs that rebuild a MetaSound graph from designer-facing properties; CAT carries multichannel audio of any format in one pin type.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Node Configuration introduced; CAT audio-rate multichannel type. |
| UE 5.8.4 | Node Configuration Experimental expansions; Templates Experimental; CAT Experimental with Ambisonics, Wave Player 2.0, CAT Mixer, Grain Player. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Metasound` | MetaSound | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Writing custom MetaSound nodes in C++; building designer-friendly sound tools.

## When not to use

Plain MetaSound authoring -> `/ue-metasounds`.

## Workflow

1. 5.8: use `FMetaSoundDynamicInterfaceNodeConfiguration` for sub-interface counts; the Node Update Transform API for interface migrations; `FNodeClassMetadata::DefaultInterface` takes `FClassInterface` (no longer experimental).
2. Templates: designers pick a template from the MetaSound Editor toolbar; a Randomizer template ships as reference; convertible back to a standard MetaSound.
3. CAT (5.8): data-defined formats, first-order Ambisonics, automatic transcoding at graph boundaries.

## Verify

- Unit/automation tests for custom nodes; listen tests on target speaker layouts.

## Gotchas

- Experimental APIs; removed deprecated helpers in 5.8 may break 5.7 code - branch by pin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - MetaSound Node Configuration](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metasoundnodeconfiguration)
- [UE 5.8 release notes - MetaSound Templates](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metasoundtemplates(experimental))

## Related skills

- `ue-metasounds`
- `ue-audio-insights`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when MetaSound node configuration features are used. Do NOT use it for: Plain MetaSound authoring -> `/ue-metasounds`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.8: use `FMetaSoundDynamicInterfaceNodeConfiguration` for sub-interface counts; the Node Update Transform API for interface migrations; ...
3. Templates: designers pick a template from the MetaSound Editor toolbar; a Randomizer template ships as reference; convertible back to a standard ...
4. CAT (5.8): data-defined formats, first-order Ambisonics, automatic transcoding at graph boundaries.
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER rely on node features not present on the active pin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the MetaSound asset preview result and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Node configuration is documented
- [ ] Feature status per pin is recorded
- [ ] Audio output is tested in game
- [ ] Unit/automation tests for custom nodes; listen tests on target speaker layouts.
- [ ] Experimental APIs; removed deprecated helpers in 5.8 may break 5.7 code - branch by pin.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Node Configuration introduced; CAT audio-rate multichannel type. |
| 5.8.4 | Node Configuration Experimental expansions; Templates Experimental; CAT Experimental with Ambisonics, Wave Player 2.0, CAT Mixer, Grain Player. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Metasound` (MetaSound): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metasoundnodeconfiguration
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metasoundtemplates(experimental)
<!-- skill-contract:end -->

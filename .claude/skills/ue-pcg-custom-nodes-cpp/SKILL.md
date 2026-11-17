---
name: ue-pcg-custom-nodes-cpp
description: "MUST use when a custom PCG node is added in C++ (UPCGSettings plus IPCGElement), including module setup and a compile-then-generate proof. Complements ue-pcg-framework (official node catalogue)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, tools-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer (custom PCG nodes in C++). Complements `ue-pcg-framework` references; do not copy that catalogue into this file.

# Custom PCG nodes in C++

A native PCG node is a `UPCGSettings` subclass that creates an `IPCGElement` (execution body). Data between nodes is `UPCGData` wrapped in `FPCGTaggedData` inside an `FPCGDataCollection`, with `FPCGContext` as the element context. These types are present in the official `PCG` plugin on both 5.7.4 and 5.8.4.

The detailed official node catalogue and element contract already live under `ue-pcg-framework` (merged MIT reference). Use that file for type lists. This skill does not repeat it. Here the work is: add a module dependency on `PCG`, implement settings + element, compile on the active pin, put the node in a small graph, and prove it with a headless generate.

Blueprint-only nodes use `UPCGBlueprintSettings` / `UPCGBlueprintElement` and belong to `ue-pcg-graph-authoring` unless a native element is required.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPCGSettings`, `IPCGElement`, `FPCGContext`, `FPCGDataCollection` | available | available |
| `UPCGBlueprintSettings`, `UPCGBlueprintElement` | available | available (out of scope unless the task is native) |

## Proof

Build the editor target for the active pin, then run the headless generate from `ue-pcg-python-headless` on a graph that contains the new node. The `CCGS_PCG_GEN` line must name the node/settings class, instance or point count, and `time_ms`. FAIL if the build fails, if the node never executes, if time exceeds the threshold, or if required output count is zero. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a custom PCG node is implemented in C++ (`UPCGSettings` and `IPCGElement`) or when an existing native node module is changed. Do NOT use it for: Blueprint PCG elements (`ue-pcg-graph-authoring`); reciting the official node catalogue (`ue-pcg-framework` references); the measurement command itself (`ue-pcg-python-headless`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the module, the settings class name, the element class name, the graph that will host the node, and the time and output-count thresholds.
3. Add the official `PCG` module to the target's Build.cs only after a lock and "May I write this to [path]?". Do not copy source from unlicensed plugins.
4. Implement a `UPCGSettings` subclass whose `CreateElement` returns an `IPCGElement`. Use only headers present on the active pin. Confirm pin names and `FPCGDataCollection` usage against the installed headers, not from memory.
5. Compile the editor target for this pin. A non-zero UBT exit is FAIL; do not skip ahead to generate.
6. Place the node in a minimal graph and run `ue-pcg-python-headless`. The `CCGS_PCG_GEN` line must name the new settings class, the output count and `time_ms`.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy a node catalogue or sample from an unlicensed repository into this skill's work.
- NEVER report PASS when UBT failed or the new node did not run in the generate proof.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER write module or source files without a lock and "May I write this to [path]?".

### 4. Definition of Done (evidence required)

- Required evidence: the UBT command and exit code 0, the settings and element class names, the headless command, and the `CCGS_PCG_GEN` line naming the new node, output count and `time_ms`.
- FAIL if the build failed, if the node is missing from the generate, if required output count is zero, if `time_ms` exceeds the threshold, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Settings and element are separate types (`UPCGSettings` + `IPCGElement`)
- [ ] Build.cs lists the official `PCG` module
- [ ] Headers were confirmed on the active pin
- [ ] UBT on that pin exited 0
- [ ] The headless log names the new settings class
- [ ] Element execution is thread-safe as required by the installed `IPCGElement` contract; if that cannot be shown, say so (CONCERNS), do not assume it

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UPCGSettings`, `IPCGElement`, `FPCGContext`, `FPCGDataCollection` present in the official PCG plugin. Live compile of a project node was not run. |
| 5.8.4 | The same types are present. A node that uses a 5.8-only header must not be compiled for 5.7.4. Live compile of a project node was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not include 5.8-only element headers. A successful 5.8 compile is not proof on 5.7.4. `-nullrhi` can abort the generate proof.
- 5.8.4: still compile on this pin; ABI and helpers can differ. Do not treat the merged 5.8-targeted catalogue as a substitute for a header check.
- Both pins: `UPCGBlueprintElement` is not a native `IPCGElement` replacement. Skipping UBT and jumping to a Python stub is FAIL.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- Official headers under `Engine/Plugins/PCG/Source/PCG/Public/`
- Node catalogue already maintained in `ue-pcg-framework` references (do not copy it here)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->

---
name: ue-pcg-mesh-instancing
description: "MUST use when a PCG graph spawns static meshes, assigns materials, or chooses ISM/HISM/componentless instancing (Static Mesh Spawner, managed ISM resources, FastGeo interop). Complements ue-pcg-framework and ue-nanite-foliage."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Artist (meshes, materials, instancing). Complements `ue-pcg-framework`.

# PCG mesh spawn and instancing

Official spawn settings live in `UPCGStaticMeshSpawnerSettings` (`Elements/PCGStaticMeshSpawner.h`, both pins). Generated mesh components are tracked as managed resources, including `UPCGManagedISMComponent`, `UPCGManagedISKMComponent`, `UPCGManagedComponent`, `UPCGManagedActors` and `UPCGManagedSplineMeshComponent` (`PCGManagedResource.h`, both pins). Count instances from those managed ISM components (or from the actor's `UInstancedStaticMeshComponent`) after a generate; do not invent a count.

The console variable `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives` is present on both pins. The `ue-pcg-framework` skill already records that dense static-mesh scatter may use the official `PCGFastGeoInterop` plugin (Experimental, EnabledByDefault false on both pins) together with that cvar. Enabling FastGeo or changing the cvar needs a lock, "May I write this to [path]?", and for Experimental, `technical-director` sign-off.

Materials stay on the spawned mesh or its override slots; this skill does not author materials in an external DCC.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPCGStaticMeshSpawnerSettings` | available | available |
| `UPCGManagedISMComponent`, `UPCGManagedISKMComponent`, `UPCGManagedComponent`, `UPCGManagedActors` | available | available (same header family; 5.8 not re-listed file-by-file beyond the 5.7 header hit plus the shared plugin layout) |
| `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives` | available | available |
| Plugin `PCGFastGeoInterop` (Experimental, off by default) | available | available |

Confirm `UPCGManagedISMComponent` on 5.8.4 in `PCGManagedResource.h` before writing code that names it; if the symbol is missing, report NOT SOURCEABLE rather than guessing a replacement.

## Proof

Run the headless generate from `ue-pcg-python-headless`. The `CCGS_PCG_GEN` line must include `instances=` counted from managed ISM (or ISM components) and `time_ms`. FAIL if instances exceed the written cap, if the count is zero when spawn was required, or if time exceeds the threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG graph spawns static meshes, assigns mesh materials, or chooses instancing (ISM, HISM, componentless primitives, FastGeo interop). Do NOT use it for: Nanite foliage asset creation (`ue-nanite-foliage`, `ue-procedural-vegetation`); density windows (`ue-pcg-density-biomes`); custom native nodes (`ue-pcg-custom-nodes-cpp`); the measurement command itself (`ue-pcg-python-headless`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the graph, the static mesh(es) and materials, the instancing mode, the instance cap, and the generation-time threshold.
3. Spawn only through official settings such as `UPCGStaticMeshSpawnerSettings`. Confirm each mesh and material already exists; do not create new binary assets without approval.
4. If componentless primitives or FastGeo are requested, confirm `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives` and the official `PCGFastGeoInterop` plugin on this pin. Experimental enablement needs sign-off, a lock, and "May I write this to [path]?".
5. Run the headless generate from `ue-pcg-python-headless`. Count instances from `UPCGManagedISMComponent` / ISM components after generate, not from a guess.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent an instance count or skip the managed-ISM count after generate.
- NEVER enable FastGeo or the componentless cvar in production without sign-off and a written "May I write".
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when instances exceed the cap, when required spawn produced zero instances, or when time exceeds the threshold.

### 4. Definition of Done (evidence required)

- Required evidence: the headless command, exit code 0, the `CCGS_PCG_GEN` line with `instances=` and `time_ms`, the mesh list, and the instancing mode actually used.
- FAIL if `instances` is above the cap or zero when spawn was required, if `time_ms` is above the threshold, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every spawned mesh and material already existed or was approved
- [ ] Instancing mode (ISM / managed ISM / componentless / FastGeo) is written down
- [ ] Instance count came from managed ISM or ISM components after generate
- [ ] The instance cap and time threshold were set before the run
- [ ] Experimental FastGeo was not turned on silently
- [ ] 5.7.4 proof used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UPCGStaticMeshSpawnerSettings`, `UPCGManagedISMComponent`, `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives`, official `PCGFastGeoInterop` present. Live spawn was not run. |
| 5.8.4 | The same official identifiers and the FastGeo plugin are present in the official tree. Confirm `UPCGManagedISMComponent` in this pin's `PCGManagedResource.h` before coding against it. Live spawn was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor before any ISM exists to count. Componentless primitives are a runtime-generation cvar; do not assume they apply to an editor-only OnDemand generate without checking the generate trigger.
- 5.8.4: FastGeo and GPU scatter paths can change instance accounting; still count from managed resources, not from a UI preview.
- Both pins: `UPCGManagedActors` is not the same as instanced meshes. Mixing actor spawns into an ISM cap without saying so makes the count incomparable.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- `Engine/Plugins/PCG/Source/PCG/Public/Elements/PCGStaticMeshSpawner.h`
- `Engine/Plugins/PCG/Source/PCG/Public/PCGManagedResource.h`
- Official plugin `Engine/Plugins/Experimental/PCGInterops/PCGFastGeoInterop/PCGFastGeoInterop.uplugin`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->

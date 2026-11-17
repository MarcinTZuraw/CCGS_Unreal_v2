---
name: plugin-vrm4u-mocap-vmc
description: "Use when live mocap drives VRM avatars: VRM4U_VMCSubsystem CreateVMCServer/GetVMCData, mocopi receiver (Listen/SetAddress/buffers), local-network only ports, latency and dropped-frame checks."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, tools-programmer, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin VRM4U (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [VRM4U]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, tools]
  content_kinds: [animation, config]
  engine_574: "plugin installed (1.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["VRM4U", "VMC protocol", "mocopi", "OSC", "motion capture", "VTuber"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `VRM4U`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# VRM4U: live motion capture through VMC/OSC and mocopi receivers

VMC and mocopi stream poses over UDP. They are useful for previs and streaming, but the ports must stay on the local network and the stream must be checked for latency and drops.

## What the plugin contains (read-only analysis)

- `UVRM4U_VMCSubsystem`: `CreateVMCServer`, `DestroyVMCServer`, `DestroyVMCServerAll`, `GetVMCData`; `UVRM4U_AnimSubsystem` raw bone data by port.
- `UVrmCaptureManager::CreateVrmMocopiReceiver`; `UVrmMocopiReceiver`: `Listen`, `SetAddress`, `SetBufferNum`, `GetLatestFrameData`, `Stop`; `UVrmNetworkBPFunctionLibrary::VRMGetIPAddressTable`.
- Modules `VRM4U`, `VRM4ULoader`, `VRM4UCapture`, `VRM4URender`, `VRM4UImporter`, `VRM4UEditor`, `VRM4UMisc` (mostly Win64; loader/importer also Mac); depends on IKRig, OSC, LevelSequenceEditor, MovieRenderPipeline. Upstream VRM4U is published as MIT, but this Fab copy has no licence file, so it stays `licencja_nieznana` until checked. Each VRM avatar carries its own licence metadata, separate from the plugin.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/DYLOsVRM6ecbd0e631fdV3/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A VTuber, previs or live demo streams motion into Unreal.

## When not to use

Live Link based capture (`ue-live-link-hub`), offline retargeting (`plugin-vrm4u-retarget-animation`).

## Workflow

1. Bind the server to a LAN address and a fixed port; firewall it from the internet.
2. Start and stop servers explicitly; destroy all on level exit.
3. Buffer a few frames and log latency and dropped frames.
4. Record a take with Sequencer if the session must be reviewed.
5. Document sender app and version.

## Verify

- Session log with latency and drops; firewall note.

## Gotchas found in the plugin

- UDP drops frames silently.
- Servers left open keep ports bound after PIE.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1/` (read-only; never copied into the project)

## Related skills

- `ue-live-link-hub`
- `plugin-vrm4u-retarget-animation`
- `ue-sec-secrets-config-hygiene`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when live mocap streams into VRM avatars. Do NOT use it for: Live Link based capture (`ue-live-link-hub`), offline retargeting (`plugin-vrm4u-retarget-animation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Bind the server to a LAN address and a fixed port.
3. Start and stop servers explicitly.
4. Buffer a few frames and log latency and dropped frames.
5. Record a take with Sequencer if the session must be reviewed.
6. Document sender app and version.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); VRM4U (DYLO Fab build) is installed for both pins (1.0 on 5.7.4, 1.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER expose mocap ports to the internet.
- NEVER leave servers running after the session.
- NEVER use capture data without the performer's consent.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: session log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] LAN bind
- [ ] Start/stop
- [ ] Latency logged
- [ ] Recording
- [ ] Sender documented

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/DYLOsVRM7cf264b17fb7V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | VRM4U (DYLO Fab build) 1.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/DYLOsVRM6ecbd0e631fdV3/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) VRM4U tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

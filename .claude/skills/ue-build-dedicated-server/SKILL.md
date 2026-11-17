---
name: ue-build-dedicated-server
description: "MUST use when an official dedicated server cook or package must be proven with a CCGS_BUILD SERVER line (-dedicatedserver, -serverconfig, -servertargetplatform). Complements ue-platform-targets and ue-build-uat-profiles."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [release-manager, devops-engineer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Release / build (official dedicated-server UAT flags). Complements `ue-platform-targets` (platform SDKs and server targets at project level) and `ue-build-uat-profiles` (client profiles).

# Dedicated server BuildCookRun flags

Official UAT parse names on both pins (`ProjectParams.cs` help/parse strings):

- `-dedicatedserver`
- `-serverconfig` (the server build configuration, distinct from `-clientconfig`)
- `-servertargetplatform=PlatformName` (exact help spelling `servertargetplatform=PlatformName`)
- `-servercmdline`, `-serverdevice`
- `-skipserver` if the server target must be skipped

Do not invent `-DedicatedServer` as a different flag; the registered parse name is `-dedicatedserver`. Do not treat `-clientconfig=Shipping` as proof that a server was built — a server proof needs the dedicated-server flags and a server binary or staged server directory.

`-serverconfig` may be Development or Shipping independently of the client. Quote the value that was actually passed.

On 5.7.4, if an editor/cooker host is launched, use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_BUILD SERVER pin=<5.7.4|5.8.4> dedicatedserver=<0|1> serverconfig=<name> servertarget=<name|->`

FAIL if the line is missing, if `dedicatedserver` is 0 when a dedicated server package was required, if only `-clientconfig` was supplied as proof, or if `-dedicatedserver` / `-serverconfig` / `-servertargetplatform` were misspelt.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, cook and stage a dedicated server for <UPROJECT> with -dedicatedserver -serverconfig=<Development|Shipping> and -servertargetplatform=<PLATFORM> if it differs from the client. Do not treat -clientconfig alone as proof. Emit CCGS_BUILD SERVER and FAIL if dedicatedserver is 0.`
2. `Leave client-only profiles to ue-build-uat-profiles. Leave platform SDK setup to ue-platform-targets.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official dedicated server cook or package must be proven with `CCGS_BUILD SERVER`. Do NOT use it for: client-only profiles (`ue-build-uat-profiles`), platform SDK installation (`ue-platform-targets`), or server gameplay/replication code (`ue-iris-replication`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether a dedicated server is required, `-serverconfig`, and `-servertargetplatform` if it differs from the client platform.
3. Confirm `-dedicatedserver`, `-serverconfig` and `-servertargetplatform` on this pin. Do not invent a PascalCase alias. A client-only command is not sufficient proof.
4. After a lock and "May I write this to [paths]?", run or record the server BuildCookRun on approved paths. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD SERVER`. FAIL if `dedicatedserver` is 0 when a server package was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `-DedicatedServer` as a different flag; the registered parse name is `-dedicatedserver`.
- NEVER treat `-clientconfig` alone as proof that a dedicated server was built.
- NEVER skip `-serverconfig` when a server configuration was required.

### 4. Definition of Done (evidence required)

- Required evidence: the BuildCookRun command with dedicated-server flags, the staged or archived server binary or directory, and a `CCGS_BUILD SERVER pin=... dedicatedserver=<0|1> serverconfig=<name> servertarget=...` line.
- FAIL if the line is missing, `dedicatedserver` is 0 when a server package was required, only a client flag was used as proof, or a flag was misspelt.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `-dedicatedserver` spelling matches registration
- [ ] `-serverconfig` is recorded separately from `-clientconfig`
- [ ] `-servertargetplatform` is recorded when a server platform was set
- [ ] A server binary or staged directory was identified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `-dedicatedserver`, `-serverconfig` and `-servertargetplatform` are present. A live server package was not produced in this staging pass. |
| 5.8.4 | The same flags are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Client and server configurations are independent flags.
- `-skipserver` is present when a server must be omitted; do not describe it as absent.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs`
- `Engine/Source/Programs/AutomationTool/Scripts/BuildCookRun.Automation.cs`
<!-- skill-contract:end -->

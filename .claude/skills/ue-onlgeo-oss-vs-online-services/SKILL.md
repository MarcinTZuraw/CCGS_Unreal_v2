---
name: ue-onlgeo-oss-vs-online-services
description: "MUST use when a project must choose Online Subsystem or Online Services as the active engine-interface stack and emit a CCGS_ONLGEO OSSOS proof. Complements ue-iris-replication; do not use it for Iris enablement or Game Features."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, engine-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking (official OSS and Online Services plugins; alternative stacks). Complements `ue-iris-replication` (Iris net driver) and `ue-cpp-module-build-system` (module names only).

# Online Subsystem versus Online Services

Online Subsystem (`OnlineSubsystem`, `EnabledByDefault` true) and Online Services (`OnlineServices`, `EnabledByDefault` false) are alternative stacks. Do not require both as the active `UOnlineEngineInterface` implementation.

Official selection on both pins (`OnlineEngineInterface.cpp`):

- Preferred config: `[/Script/Engine.OnlineEngineInterface] ClassName=`
  - OSS path: `/Script/OnlineSubsystemUtils.OnlineEngineInterfaceImpl`
  - Online Services path: `/Script/OnlineSubsystemUtils.OnlineServicesEngineInterfaceImpl`
- Command line `-bUseOnlineServices` forces the Online Services class name.
- `[/Script/Engine.OnlineEngineInterface] bUseOnlineServicesV2` is deprecated; if found, record the warning and migrate to `ClassName`. Do not introduce the deprecated key as the preferred setting.

Service selection:

- OSS: `[OnlineSubsystem] DefaultPlatformService=` and `IOnlineSubsystem::Get`
- Online Services: `[OnlineServices] DefaultServices=` and `GetServices` / `IOnlineServicesPtr GetServices(const UWorld* World, EOnlineServices OnlineServices = EOnlineServices::Default)` (`OnlineServicesEngineUtils.h`). Sourced `EOnlineServices` values include `Default`, `Epic`, `EpicAccount`, `EpicGame`, `None`, `Null`, `Platform`.

Plugin `OnlineServicesOSSAdapter` is an official adapter, not a reason to run both stacks as the live engine interface.

5.8-only plugins (`OnlineServicesXbl`, `OnlineSubsystemGDK`, `MSGameOSSSelector`) must never be required on 5.7.4. Plugin `CommonUser` / `UCommonUserSubsystem` is absent from both official trees (do not confuse with CommonUI `UCommonUserWidget`).

Proof line:

`CCGS_ONLGEO OSSOS pin=<5.7.4|5.8.4> active=<OSS|OnlineServices> classname=<path>`

FAIL if the line is missing, if `active` is missing, if both stacks were required as the active engine interface, or if a 5.8-only online plugin was required on 5.7.4.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set [/Script/Engine.OnlineEngineInterface] ClassName to /Script/OnlineSubsystemUtils.OnlineEngineInterfaceImpl or OnlineServicesEngineInterfaceImpl (exactly one). Emit CCGS_ONLGEO OSSOS active=<OSS|OnlineServices> classname=<path> and FAIL if both stacks are the active interface. Do not prefer deprecated bUseOnlineServicesV2.`
2. `Do not invent UCommonUserSubsystem. Do not require OnlineServicesXbl or OnlineSubsystemGDK on 5.7.4.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a project must choose Online Subsystem or Online Services as the active engine-interface stack and emit `CCGS_ONLGEO OSSOS`. Do NOT use it for: Iris enablement (`ue-iris-replication`), EOS artifact secrets (`ue-onlgeo-eos-setup`), or Game Features.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the intended active stack (`OSS` or `OnlineServices`), the `ClassName` (or current deprecated key), and `DefaultPlatformService` / `DefaultServices`.
3. Confirm the official class names and `GetServices` / `IOnlineSubsystem::Get` on this pin. Treat `bUseOnlineServicesV2` as deprecated. Treat `OnlineServicesXbl`, `OnlineSubsystemGDK` and `MSGameOSSSelector` as 5.8-only. Treat `UCommonUserSubsystem` as absent.
4. After a lock and "May I write this to [paths]?", set exactly one active engine-interface stack. Do not enable both as the live `UOnlineEngineInterface`. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO OSSOS`. FAIL if `active` is missing, if both stacks were required as the active interface, or if a 5.8-only plugin was required on 5.7.4.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER require Online Subsystem and Online Services as the active `UOnlineEngineInterface` at the same time.
- NEVER introduce deprecated `bUseOnlineServicesV2` as the preferred setting; migrate to `ClassName`.
- NEVER require `OnlineServicesXbl`, `OnlineSubsystemGDK` or `MSGameOSSSelector` on 5.7.4.
- NEVER invent `UCommonUserSubsystem` or a CommonUser plugin (absent on both pins).
- NEVER pass `-nullrhi` when an editor/PIE host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the chosen active stack, the official `ClassName`, DefaultPlatformService or DefaultServices, and a `CCGS_ONLGEO OSSOS pin=... active=<OSS|OnlineServices> classname=...` line.
- FAIL if the line is missing, `active` is missing, both stacks were required as the active engine interface, or a 5.8-only online plugin was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `active` is exactly `OSS` or `OnlineServices`
- [ ] `ClassName` is one of the two official `/Script/OnlineSubsystemUtils.*` paths (or recorded cmdline `-bUseOnlineServices`)
- [ ] The other stack is not also the active engine interface
- [ ] Deprecated `bUseOnlineServicesV2` was not newly preferred
- [ ] 5.8-only Xbox/GDK plugins were not required on 5.7.4
- [ ] CommonUser was not invented
- [ ] `CCGS_ONLGEO OSSOS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugins `OnlineSubsystem` (EBD true) and `OnlineServices` (EBD false) are present. Official `ClassName` paths, `DefaultPlatformService`, `DefaultServices` and `GetServices` were found. `bUseOnlineServicesV2` is deprecated. CommonUser is absent. A live driver switch was not executed in this staging pass. |
| 5.8.4 | The same selection APIs are present. 5.8-only plugins `OnlineServicesXbl`, `OnlineSubsystemGDK` and `MSGameOSSSelector` exist and must not be required on 5.7.4. CommonUser remains absent. A live driver switch was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not call Xbox/GDK Online Services plugins.
- 5.8.4: those Microsoft plugins remain optional and must not be back-ported as a 5.7 requirement.
- Both pins: Iris (`ue-iris-replication`) is a net-driver choice, not this stack choice.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/OnlineEngineInterface.cpp`; `OnlineServicesEngineUtils.h`; `[OnlineSubsystem] DefaultPlatformService`; `[OnlineServices] DefaultServices`.

<!-- skill-contract:end -->

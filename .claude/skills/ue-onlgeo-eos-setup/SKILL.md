---
name: ue-onlgeo-eos-setup
description: "MUST use when official EOS plugins (OnlineSubsystemEOS and/or OnlineServicesEOS) and UEOSSettings must be configured and a CCGS_ONLGEO EOS line is required. Never write real ClientSecret, ProductId or encryption keys into examples or the repository."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, engine-programmer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking (official EOS plugins; no secrets in examples). Complements `ue-onlgeo-oss-vs-online-services` (stack choice) and `ue-onlgeo-null-testing` (store-free login).

# Official EOS plugin and settings setup

Stack choice stays in `ue-onlgeo-oss-vs-online-services`. This skill enables official EOS plugins and records settings *names*, never secret values.

Official plugins on both pins (`EnabledByDefault` false unless noted): `OnlineSubsystemEOS`, `OnlineServicesEOS`, `OnlineServicesEOSGS`, `OnlineServicesEpicCommon`, `EOSShared`, `SocketSubsystemEOS`. Related: `EOSOverlayInputProvider`, `EOSVoiceChat` (optional, not required for this proof).

Settings object `UEOSSettings` / artifact structs `FArtifactSettings` and `FEOSArtifactSettings` (`EOSSettings.h`): `ArtifactName`, `DefaultArtifactName`, `ClientId`, `ClientSecret`, `ProductId`, `SandboxId`, `DeploymentId`, `ClientEncryptionKey` / `EncryptionKey`, plus flags such as `bUseEAS`, `bUseEOSConnect`, `bPreferPersistentAuth`. Command line overrides sourced in `EOSSettings.cpp`: `-EpicApp`, `-EpicSandboxId`, `-EpicDeploymentId`.

`UDEPRECATED_EOSArtifactSettings` is deprecated; do not require it.

NEVER write a real ClientSecret, ProductId, SandboxId, DeploymentId or encryption key into a skill example, commit, log, or proof line. Use placeholders only (`<EOS_CLIENT_ID>`, `<EOS_CLIENT_SECRET>`, `<EOS_PRODUCT_ID>`, `<EOS_SANDBOX_ID>`, `<EOS_DEPLOYMENT_ID>`, `<EOS_ENCRYPTION_KEY>`). FAIL if a secret value appears in committed examples. `secrets_in_repo` must be 0.

Proof line:

`CCGS_ONLGEO EOS pin=<5.7.4|5.8.4> plugins=<int> artifacts_configured=<0|1> secrets_in_repo=<0|1>`

FAIL if the line is missing, if `plugins` is 0, or if `secrets_in_repo` is not 0.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable OnlineSubsystemEOS and/or OnlineServicesEOS and record UEOSSettings / FArtifactSettings using placeholders only (<EOS_CLIENT_ID>, <EOS_CLIENT_SECRET>, <EOS_PRODUCT_ID>, <EOS_SANDBOX_ID>, <EOS_DEPLOYMENT_ID>, <EOS_ENCRYPTION_KEY>). Emit CCGS_ONLGEO EOS plugins=<int> artifacts_configured=<0|1> secrets_in_repo=0 and FAIL if plugins is 0 or any real secret was committed.`
2. `Do not require UDEPRECATED_EOSArtifactSettings. Do not invent CommonUser.`

## Execution pack: Online Services EOS in C++, config data, Python scan, engine test (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Plugin `OnlineServicesEOS` | one module `OnlineServicesEOS` (Runtime, `PostConfigInit`; Win64, Mac, Linux, LinuxArm64, Android); plugin dependencies `OnlineServices`, `OnlineServicesEOSGS`, `EOSShared` | same | `Engine/Plugins/Online/OnlineServicesEOS/OnlineServicesEOS.uplugin` |
| Module dependencies (`Build.cs`) | `OnlineServicesInterface`, `OnlineServicesCommon`, `OnlineServicesEOSGS`, `CoreOnline`, `EOSSDK`, `EOSShared`, `OnlineServicesEpicCommon` | same | `OnlineServicesEOS.Build.cs` |
| Services type | the module registers its factory as `EOnlineServices::Epic` | same | `OnlineServicesEOSModule.cpp` |
| C++ entry point | `UE::Online::GetServices(EOnlineServices OnlineServices = EOnlineServices::Default, FName InstanceName = NAME_None, FName InstanceConfigName = NAME_None)` and the templated `GetServices<ServicesClass>` | same | `OnlineServices/Source/OnlineServicesInterface/Public/Online/OnlineServices.h` |
| Default services | `[OnlineServices]` `DefaultServices=Epic` in `DefaultEngine.ini` | same | `OnlineServicesRegistry.cpp`; the string goes through `LexFromString` in `CoreOnline.cpp` |
| Platform config | `[OnlineServices.EOS]` `PlatformConfigName=<name>` points to `[EOSSDK.Platform.<name>]` with `ProductId`, `SandboxId`, `DeploymentId`, `ClientId`, `ClientSecret`, `ClientEncryptionKey`; without it `[EOSSDK]` `DefaultPlatformConfigName=` is used. The same keys directly under `[OnlineServices.EOS]` are the legacy path and log a warning | same | `OnlineServicesEpicCommonPlatformFactory.cpp`, `EOSShared/Private/EOSSDKManager.cpp` |
| Engine automation test | `System.Engine.Online.EosAccountIdReplicationTest` (EditorContext, SmokeFilter) | same | `OnlineServicesEOS/Source/Private/Online/Tests/OnlineIdEOSTests.cpp` |

C++ (game module that lists `OnlineServicesInterface` and `CoreOnline` in its `Build.cs`):

```cpp
#include "Online/OnlineServices.h"

TSharedPtr<UE::Online::IOnlineServices> Services = UE::Online::GetServices(UE::Online::EOnlineServices::Epic);
if (!Services.IsValid())
{
    // OnlineServicesEOS is not enabled or the platform config is missing: report FAIL, do not fall back silently.
}
```

Config written to the repository (placeholders only):

```ini
[OnlineServices]
DefaultServices=Epic

[OnlineServices.EOS]
PlatformConfigName=<EOS_PLATFORM_CONFIG_NAME>

[EOSSDK.Platform.<EOS_PLATFORM_CONFIG_NAME>]
ProductId=<EOS_PRODUCT_ID>
SandboxId=<EOS_SANDBOX_ID>
DeploymentId=<EOS_DEPLOYMENT_ID>
ClientId=<EOS_CLIENT_ID>
ClientSecret=<EOS_CLIENT_SECRET>
ClientEncryptionKey=<EOS_ENCRYPTION_KEY>
```

Where the real values live outside the repository is the producer's decision; ask it with `python tools/ask.py ask` and never guess a location.

Python secret scan (plain Python on the repository, no engine and no `PythonScriptPlugin` needed). It reads every `Config/*.ini` and counts EOS keys whose value is not empty and not a `<EOS_...>` placeholder:

```python
import configparser, pathlib, re
KEYS = {"productid", "sandboxid", "deploymentid", "clientid", "clientsecret", "clientencryptionkey", "encryptionkey"}
real = 0
for ini in pathlib.Path("Config").glob("*.ini"):
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.read(ini, encoding="utf-8")
    for sec in cp.sections():
        if sec.startswith(("OnlineServices.EOS", "EOSSDK.Platform.", "/Script/OnlineSubsystemEOS.EOSSettings")):
            for key, value in cp.items(sec):
                if key.lower().lstrip("+-.!") in KEYS and value.strip() and not re.fullmatch(r"<EOS_[A-Z_]+>", value.strip()):
                    real += 1
print("CCGS_EOS_SCAN files={} secrets_in_repo={}".format(len(list(pathlib.Path("Config").glob("*.ini"))), 1 if real else 0))
```

The scan never prints a value. `secrets_in_repo=1` is FAIL and feeds the `CCGS_ONLGEO EOS` line; struct-valued entries in `[/Script/OnlineSubsystemEOS.EOSSettings]` (artifacts) are checked by eye as well.

Engine test, with `OnlineServicesEOS` enabled in the `.uproject`: `python tools/ue_run.py test --filter System.Engine.Online.Eos` (1 test on both pins; the prefix exists only in this plugin). It checks account id replication and needs no login. A live login against Epic services is NOT ASSESSED unless the producer runs it with real credentials outside the repository.

Genre profiles: `.claude/docs/genres/genres.json` assigns this skill to no genre system. The modifier `multiplayer_online` uses `ue-onlgeo-sessions-lobbies` and `ue-onlgeo-null-testing`; EOS is added only when the producer chooses it as the online stack (`ue-onlgeo-oss-vs-online-services`).

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official EOS plugins and `UEOSSettings` must be configured and emit `CCGS_ONLGEO EOS`. Do NOT use it for: choosing OSS vs Online Services (`ue-onlgeo-oss-vs-online-services`) or store-free Null/Developer login (`ue-onlgeo-null-testing`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: which official EOS plugins to enable, whether settings go to OSS `UEOSSettings` and/or Online Services EOS, and the placeholder artifact fields (never real secrets).
3. Confirm `OnlineSubsystemEOS` / `OnlineServicesEOS` / `UEOSSettings` / `FArtifactSettings` on this pin. Treat `UDEPRECATED_EOSArtifactSettings` as deprecated. Confirm command-line `-EpicApp`, `-EpicSandboxId`, `-EpicDeploymentId`.
4. After a lock and "May I write this to [paths]?", enable the plugins and record configuration using placeholders only. Scan the change for committed secrets. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO EOS`. FAIL if `plugins` is 0 or `secrets_in_repo` is not 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER write a real ClientSecret, ProductId, SandboxId, DeploymentId or encryption key into examples, commits, logs or the proof line.
- NEVER require deprecated `UDEPRECATED_EOSArtifactSettings`.
- NEVER invent a CommonUser-based EOS login path (CommonUser is absent on both pins).
- NEVER pass `-nullrhi` when an editor/PIE host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the official EOS plugins enabled, the settings class names, placeholder-only artifact fields, a secrets scan result of 0, and a `CCGS_ONLGEO EOS pin=... plugins=... artifacts_configured=<0|1> secrets_in_repo=0` line.
- FAIL if the line is missing, `plugins` is 0, or `secrets_in_repo` is not 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] At least one official EOS plugin was enabled (`plugins>=1`)
- [ ] Settings used `UEOSSettings` / `FArtifactSettings` (not the deprecated artifact class)
- [ ] Examples use placeholders only; `secrets_in_repo=0`
- [ ] CommonUser was not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO EOS` is present
- [ ] `DefaultServices=Epic` and `PlatformConfigName` are set, and the named `[EOSSDK.Platform.<name>]` section holds placeholders only
- [ ] `CCGS_EOS_SCAN` reports `secrets_in_repo=0` and the engine test `System.Engine.Online.EosAccountIdReplicationTest` was run on the pin

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official EOS plugins and `UEOSSettings` were found. Deprecated artifact settings class is present and must not be required. A live EOS enablement with real credentials was not executed in this staging pass, and no secret values were written into this skill. |
| 5.8.4 | The same official EOS plugins and settings types are present. A live EOS enablement with real credentials was not executed in this staging pass, and no secret values were written into this skill. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: command-line sandbox/deployment IDs override config; still never paste real secrets into the repo.
- Both pins: Voice/overlay plugins are optional and not this proof.
- Both pins: EOS keys written directly under `[OnlineServices.EOS]` are the legacy path and log a warning; use `PlatformConfigName` and `[EOSSDK.Platform.<name>]`.
- Both pins: the key `EncryptionKey` is stripped from packaged builds by `IniKeyDenylist` in `BaseGame.ini`; use `ClientEncryptionKey`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Online/OnlineSubsystemEOS/.../EOSSettings.h`; `OnlineServicesEOS`, `EOSShared`, `SocketSubsystemEOS` plugin descriptors.
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Online/OnlineServicesEOS/OnlineServicesEOS.uplugin`, `Source/OnlineServicesEOS.Build.cs`, `Private/Online/OnlineServicesEOSModule.cpp`, `Private/Online/Tests/OnlineIdEOSTests.cpp`; `Engine/Plugins/Online/OnlineServices/Source/OnlineServicesInterface/Public/Online/OnlineServices.h`, `Private/Online/OnlineServicesRegistry.cpp`; `Engine/Plugins/Online/OnlineServicesEpicCommon/Source/OnlineServicesEpicCommon/Private/Online/OnlineServicesEpicCommonPlatformFactory.cpp`; `Engine/Plugins/Online/EOSShared/Source/EOSShared/Private/EOSSDKManager.cpp`; `Engine/Source/Runtime/CoreOnline/Private/Online/CoreOnline.cpp`.
<!-- skill-contract:end -->

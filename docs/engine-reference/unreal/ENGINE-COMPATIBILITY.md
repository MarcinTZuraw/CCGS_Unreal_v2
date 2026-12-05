# Unreal Engine compatibility: 5.7.4 and 5.8.4

This kit supports two engine lines. Pick one per project (`project.yaml` `engine.version`: `"5.7"` or `"5.8"`) and keep it in step with the project's `.uproject` `EngineAssociation` and `*.Target.cs`.

| Line | Hotfix supported | Released (Epic) |
|------|------------------|-----------------|
| 5.7  | **5.7.4** | 5.7: November 2025; 5.7.4: 10 March 2026 |
| 5.8  | **5.8.4** | 5.8: June 2026; 5.8.3: 22 September 2026; 5.8.4: 20 October 2026 |

Status: compiled from Epic's release notes (sources below). The 5.8 notes page returned 403 on 2026-11-29, so the 5.8 SDK column below is still the previously compiled column (5.8 release notes and 5.8.3 headlines), NOT ASSESSED for 5.8.4-specific hotfix text. On 2026-12-05 the installed 5.7.4 and 5.8.4 trees were present, `python tools/ue_plugin_fingerprint.py` matched the stamp, and `python tools/ccgs_currency.py` recorded allowlisted `.uplugin` flags. That does not replace Epic's 5.8.4 notes. The desktop command inventory in [current-best-practices.md](current-best-practices.md) was checked against those trees (`python tools/ue_desktop_hosts.py`). That check reads UnrealBuildTool and the batch files. It does not launch a Linux or macOS editor.

## Development machines

One project uses one pin. The rows below are the machine that runs the editor. A packaged game sets its own minimum. Graphics RAM is the card's memory, separate from the 32 GB of system RAM. Lumen, Nanite and MegaLights sit above the base card row: on Windows they want a DirectX 12 card in the AMD RX 6000, Intel Arc A or NVIDIA RTX 2000 class, with Shader Model 6. On Mac, the current requirements page marks hardware Lumen and MegaLights experimental on Apple Silicon M2 or newer, and Nanite beta on M2 or newer. The 5.7 notes say Shader Model 6 on Mac needs macOS 15 and is beta.

| | Windows | Linux | macOS |
|------|---------|-------|-------|
| Applies to | both pins, except the compiler row | both pins | split by pin below |
| Recommended OS | Windows 11 | Ubuntu 22.04 | 5.7.4: latest Sonoma 14. 5.8.4: latest Sequoia 15 |
| Minimum OS to run the editor | Windows 10 22H2 64-bit, or Windows 10 Enterprise 21H2 64-bit | Rocky Linux 8 or Red Hat Linux 8 or newer, kernel 4.18 or newer, glibc 2.28 or newer. glibc 2.35 or newer avoids a slow `dlopen` | 5.7.4: Sonoma 14.0. 5.8.4: Sonoma 14.5 |
| Processor | Quad-core Intel or AMD, 2.5 GHz or faster | Quad-core Intel or AMD, 2.5 GHz or faster | 5.7 notes do not name a chip. The current Mac page recommends Apple Silicon (M3 recommended, M1 or M2 minimum depending on the renderer) |
| System RAM | 32 GB | 32 GB | 16 GB minimum, 32 GB recommended, on the current Mac page |
| Graphics RAM | 8 GB or more | 8 GB or more. The Linux page says Vulkan deals badly with a low amount | not given as its own number; the card must support Metal 1.2 |
| Graphics API | DirectX 12 and current drivers. DirectX 11 remains the floor for some features | Vulkan. AMD RADV minimum 24.2.8, recommended 25.0.0 or newer. NVIDIA 570 or newer. Recommended card on that page: GeForce 2080 | Metal 1.2 |
| Compiler for this kit | 5.7.4: Visual Studio 2022 17.14 or newer, Windows SDK 10.0.22621.0 or newer, .NET 8.0. MSVC 14.50 is not supported. 5.8.4: Visual Studio 2026 / MSVC 14.50 recommended, Visual Studio 2022 17.14 minimum | clang 20.1.8, native and cross-compile toolchain v26. The 5.7 notes require the SDL3 OS update. An unversioned Linux quickstart still prints clang 18.1.0; this kit follows the 5.7 notes and the 5.7–5.8 row of the Linux version history | 5.7.4: Xcode 15.2 minimum, 15.4 or newer recommended. 5.8.4: Xcode 26.0 minimum, 26.1.1 recommended. That page marks Xcode 26.4 incompatible |

The unversioned Windows hardware page tells programmers to use Visual Studio 2026. That sentence is the current docs line. It does not replace the 5.7.4 compiler row. The current Mac page header writes "Sequoia 14" where its own version-history row writes "Sequoia 15"; the history row is the one used above. Windows on ARM64 can package a 5.8 game target. The editor is not supported on ARM64.

## Differences that affect a project built with this kit

| Area | UE 5.7.4 | UE 5.8 line (pin 5.8.4; column checked up to 5.8.3) | Source |
|------|----------|----------|--------|
| Windows toolchain | Visual Studio 2022 v17.14 or newer, Windows SDK 10.0.22621.0 or newer, .NET 8.0. MSVC 14.50 (bundled with VS 2026) **is not supported** | Recommended VS 2026 / MSVC 14.50; minimum VS 2022 v17.14, MSVC 14.38; default Windows SDK 10.0.26100.0, minimum 10.0.22621.0; .NET 10.0 for VS 2026 | [5.7 notes], [5.8 notes] "Platform SDK Upgrades" |
| Build farm reference | VS 2022 17.14, toolchain 14.44.35207, SDK 10.0.22621.0 | same | [5.7 notes], [5.8 notes] |
| LLVM Clang (Windows) | min 18.1.8, preferred 20.1.8 | same | both notes |
| One machine for both | Use VS 2022 17.14 with the 14.44 toolset: it is inside both supported ranges. Do not make MSVC 14.50 the only toolset if 5.7 projects are built on the same machine | | derived from the two rows above |
| `*.Target.cs` `DefaultBuildSettings` | `BuildSettingsVersion.V6` (upgrade note: launcher builds must set V6) | `V7` with `IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8` - **not in Epic's 5.8 notes**; community sources only. Confirm in the installed `Engine/Source/Programs/UnrealBuildTool` before relying on it | [5.7 notes] "Dev Tools"; [community-5.8] |
| `IncludeOrderVersion` | `EngineIncludeOrderVersion.Unreal5_7` (template default; not stated in the notes) | `Unreal5_8` (community source, see above) | — |
| Logging | `UE_LOG` | `UE_LOGF` added; `UE_LOG` "will eventually be deprecated", `ConvertUELog.py` ships with the release | [5.8 notes] Core |
| Platform macros | `#if PLATFORM_*` | optional migration to `#if UE_PLATFORM_*` | [5.8 notes] Build |
| Removed deprecations | — | Several non-reflected `UE_DEPRECATED` items from 5.3-5.6 removed (Animation, Control Rig, Motion Warping `GetCharacterOwner`, ...): code that still compiled with warnings on 5.7 can fail on 5.8 | [5.8 notes] Animation, Control Rig |
| Enhanced Input | Legacy-mapping deprecation warnings (switch off with `bEnabledLegacyMappingDeprecationWarnings`); `ENHANCED_INPUT_ALLOW_LEGACY_BINDING` in a `.Build.cs` keeps legacy key bindings | Raw Input plugin deprecated in favour of "Game Input for Windows"; behaviour fixes behind CVars `EnhancedInput.IgnoreHeldKeysOnFlush`, `EnhancedInput.CorrectTouchBoolActionKeys` (default on); `UE_USE_LEGACY_INPUT_DEVICE_SCOPE` target define restores `FInputDeviceScope`. Packaging the GameInput redist needs `[GameInput] IncludeRedistFiles=True` in `DefaultEngine.ini` | [5.7 notes] Gameplay; [5.8 notes] Gameplay, Platform/Windows |
| GAS | — | `FActiveGameplayEffectHandle(int32)` constructor deprecated (use `GetInstantExecutedHandle`) | [5.8 notes] Gameplay |
| World Partition | Custom HLOD actor class; HLOD layer settings reworked | World Partition Insights / World Streaming Insights (experimental); HLOD build for a selected region; Mesh Terrain (experimental) integrates with WP/OFPA | [5.7 notes], [5.8 notes] |
| Lumen / Nanite | `r.Lumen.TraceMeshSDFs 0`: mesh-SDF software traces are a deprecated path (use HWRT for higher quality) | `r.Lumen.HeightFog 1` by default (fog on reflection hits); Lumen Lite (Beta); MegaLights production-ready | [5.7 notes] Rendering; [5.8 notes] Lumen, What's New |
| MetaHuman | — | One-off content migration: `UnrealEditor-Cmd.exe <Project>.uproject -run=ConvertLegacyDNAAssets -PathFilter=/Game/MetaHumans -ResaveDNA` (try `-DryRun` first); `FRigLogicConfiguration::CalculationType`/`RotationOrder` deprecated; DNA optimised cooking needs a re-cook | [5.8 notes] MetaHuman |
| Python editor scripting | — | A Python `ufunction(ret=(a, b))` must now return values in declaration order (was reversed) | [5.8 notes] Scripting |
| Slate | — | `EWindowType::GameWindow` → `EWindowType::Normal`; a `.Build.cs` depending on `SlateRHIRenderer` may also need `SlateBaseRenderer` | [5.8 notes] Slate |
| Iris / networking | Iris Beta | `UE_SUPPORT_PARALLEL_IRIS=0` compiles out the new thread-safety primitives | [5.8 notes] Networking |
| Linux | SDL2 → SDL3 starting with 5.7 | same | [5.7.4 hotfix] |
| ARM64 Windows | — | Game targets only (`RunUAT BuildCookRun` can package them); the editor is not supported on ARM64 | [5.8 notes] |

## Plugin updates and the skills that cite them

Epic replaces plugin code inside a pinned hotfix without using `.uplugin` `Version` and `VersionName` as a hotfix counter. On the installed 5.7.4 and 5.8.4 trees those two fields are identical for all 39 allowlisted plugins, and they are not all 1 / 1.0 (PCG is Version 8, HairStrands is Version 2, Mutable's VersionName is 1.8.0, and several others use 0.1). The source digest differs for 38 of the 39 plugins. Iris is the one match. A skill that stores only VersionName cannot tell the two pins apart. `python tools/ue_plugin_fingerprint.py` hashes each allowlisted `.uplugin` plus its source files (C, C++, C#, shader and Python sources, skipping `Intermediate` and `Binaries`) and compares the digest to `tools/ue_plugin_fingerprints.json`. A mismatch names the catalog skills whose `plugin` field is that plugin. Those skills are stale until a person reviews them against the new plugin and restamps. The tool does not rewrite skill text, and a driver or RAM change does not change the digest.

## Unchanged for this kit

Nothing in either set of notes changes the `RunUAT BuildCookRun` flags (`-build -cook -stage -pak -iostore -archive -utf8output -unattended`) or the `UnrealEditor-Cmd ... -ExecCmds="Automation RunTests ...; Quit" -unattended -nullrhi` call used by `.github/workflows/ci.yml` and the `ue-*` skills, so they are kept for both lines. No `.uplugin` field change was found in either set of notes. No Python interpreter version change for editor scripting was found in either set of notes - check `Engine/Binaries/ThirdParty/Python3` in the install.

## Not found / not checked

- Epic does not state `BuildSettingsVersion.V7` / `EngineIncludeOrderVersion.Unreal5_8` in the 5.8 release notes; the values come from community posts (below).
- The hotfix lists 5.7.1-5.7.3 and 5.8.1-5.8.2 were not reviewed item by item; 5.7.4 and 5.8.3 were read only for their headline notes.
- No engine was launched and nothing was compiled. The desktop command file inventory was read from the installed trees; see [current-best-practices.md](current-best-practices.md).

## Sources

- [5.7 notes] https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- [5.8 notes] https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- 5.8 announcement: https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available
- [5.7.4 hotfix] https://forums.unrealengine.com/t/5-7-4-hotfix-released/2705041
- 5.8.1 hotfix: https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864
- 5.8.3 hotfix: https://forums.unrealengine.com/t/5-8-3-hotfix-released/2833315
- [community-5.8] https://jakubpradeniak.com/posts/dev-notes/migrating-unreal-engine-5-8-cpp-project/ (not Epic)
- Hardware, Windows (current docs; the Visual Studio 2026 sentence is not the 5.7.4 compiler): https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine?application_version=5.7
- Linux requirements, including the 5.7–5.8 version-history row (clang 20.1.8, toolchain v26): https://dev.epicgames.com/documentation/en-us/unreal-engine/linux-development-requirements-for-unreal-engine?application_version=5.7
- macOS requirements version history (5.6–5.7 and 5.8 rows). The 5.8 notes URL returned 403 on 2026-11-29, so the 5.8.4 Mac OS and Xcode cells follow this table, not a fresh read of the 5.8 notes: https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine?application_version=5.8
- iOS quickstart labeled current UE 5.8 (Sequoia 15.x, Xcode 26.1.1) agrees with that 5.8 Mac row: https://dev.epicgames.com/documentation/en-us/unreal-engine/ios-ipados-tvos-quick-start-guide-for-unreal-engine?application_version=5.8

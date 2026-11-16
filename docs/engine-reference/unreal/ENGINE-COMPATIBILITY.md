# Unreal Engine compatibility: 5.7.4 and 5.8.4

This kit supports two engine lines. Pick one per project (`project.yaml` `engine.version`: `"5.7"` or `"5.8"`) and keep it in step with the project's `.uproject` `EngineAssociation` and `*.Target.cs`.

| Line | Hotfix supported | Released (Epic) |
|------|------------------|-----------------|
| 5.7  | **5.7.4** | 5.7: November 2025; 5.7.4: 10 March 2026 |
| 5.8  | **5.8.4** | 5.8: June 2026; 5.8.3: 22 September 2026; 5.8.4: 20 October 2026 |

Status: compiled from Epic's release notes (sources below), **not** checked against a 5.8 install. Earlier "verified against the UE 5.7.4 install" notes in skills still hold for 5.7.4 only. 5.8.4 was released on 20 October 2026. It is the pinned 5.8 hotfix by owner decision (2026-11-16), but its hotfix notes have not been reviewed here: the 5.8 column below comes from the 5.8 release notes and the 5.8.3 headline notes (NOT ASSESSED for 5.8.4-specific changes).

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

## Unchanged for this kit

Nothing in either set of notes changes the `RunUAT BuildCookRun` flags (`-build -cook -stage -pak -iostore -archive -utf8output -unattended`) or the `UnrealEditor-Cmd ... -ExecCmds="Automation RunTests ...; Quit" -unattended -nullrhi` call used by `.github/workflows/ci.yml` and the `ue-*` skills, so they are kept for both lines. No `.uplugin` field change was found in either set of notes. No Python interpreter version change for editor scripting was found in either set of notes - check `Engine/Binaries/ThirdParty/Python3` in the install.

## Not found / not checked

- Epic does not state `BuildSettingsVersion.V7` / `EngineIncludeOrderVersion.Unreal5_8` in the 5.8 release notes; the values come from community posts (below).
- The hotfix lists 5.7.1-5.7.3 and 5.8.1-5.8.2 were not reviewed item by item; 5.7.4 and 5.8.3 were read only for their headline notes.
- Nothing here was compiled or run: no engine was launched.

## Sources

- [5.7 notes] https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- [5.8 notes] https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- 5.8 announcement: https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available
- [5.7.4 hotfix] https://forums.unrealengine.com/t/5-7-4-hotfix-released/2705041
- 5.8.1 hotfix: https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864
- 5.8.3 hotfix: https://forums.unrealengine.com/t/5-8-3-hotfix-released/2833315
- [community-5.8] https://jakubpradeniak.com/posts/dev-notes/migrating-unreal-engine-5-8-cpp-project/ (not Epic)

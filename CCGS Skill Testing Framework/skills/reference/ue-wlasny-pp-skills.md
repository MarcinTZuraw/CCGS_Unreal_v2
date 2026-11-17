# Spec: original CCGS knowledge skills (provenance wlasny_PP)

Skills: `ue-subsystems`, `ue-logging-and-assertions`, `ue-navigating-engine-source`, `ue-core-types-and-containers`, `ue-pie-python`, `ue-debugging-techniques`, `ue-material-graph-effects`, `ue-master-material-authoring`, `ue-landscape-and-foliage`, `ue-auto-landscape-materials`, `ue-landscape-rvt-and-grass`, `ue-niagara-flamethrower`, `ue-niagara-sequenced-effects`, `ue-niagara-custom-modules`, `ue-niagara-mesh-disintegration`, `ue-metahuman-runtime`, `ue-smart-objects`, `ue-interchange-58`, `ue-platform-targets`, `ue-xr-openxr`, `ue-sky-time-of-day`, `ue-clouds-and-fog-authoring`, `ue-weather-state-system`, `ue-weather-precipitation-surfaces`, `ue-weather-audio-and-gameplay-hooks`, `ue-sky-weather-performance`, `ue-headless-tests`, `skills/analysis/ue-headless-tests.md`, `ue-abp-species-presets`, `ue-control-rig-authoring`, `ue-csv-profiler`, `ue-frame-budget-gates`, `ue-ik-batch-retarget-python`, `ue-ik-rig-setup`, `ue-insights-headless-capture`, `ue-perf-regression-compare`, `ue-skeleton-reimport-compat`, `ue-pcg-custom-nodes-cpp`, `ue-pcg-density-biomes`, `ue-pcg-graph-authoring`, `ue-pcg-landscape-splines`, `ue-pcg-mesh-instancing`, `ue-pcg-partitioned-world`, `ue-pcg-perf-budgets`, `ue-pcg-python-headless`, `ue-pcg-runtime-generation`.

Kontrakt (PL): skill jest własny CCGS (`wlasny_PP`). Treść pochodzi wyłącznie z wersjonowanych stron Epic (`?application_version=5.7` i `5.8`) oraz z kontroli identyfikatorów w zainstalowanych drzewach 5.7.4 i 5.8.4. Nie zawiera tekstu ani kodu z repozytoriów bez licencji ani z wtyczek autorskich; w Sources podaje tylko nazwę tematu/źródła inspiracji.

## Test cases

1. Agent asks which subsystem lifetime to use for per-player state: answer names `ULocalPlayerSubsystem` and access through `LocalPlayer->GetSubsystem<T>()`, cites the Epic page.
2. Agent adds an invariant whose expression has a side effect: answer requires `verify`, not `check`, citing the Asserts page.
3. Agent asks for an API not on the Epic page (for example world subsystem details): answer says read the header in the active engine tree, or `NOT SOURCEABLE`.
4. Agent asks how an AI agent reserves a Smart Object slot: answer uses `MarkSlotAsClaimed` from `SmartObjectSubsystem.h` (both pins), checks the claim handle and releases it, and notes the Overview page wording `ClaimSmartObject` is not a header name.
5. Agent on a 5.7.4 project asks to set `xr.OpenXRProjectionLayerPriority`: answer refuses (5.8.4 only, absent from the 5.7.4 OpenXR plugin) and cites `ue-xr-openxr` section 6.
6. Agent asks to enable the `MetaHumanRuntime` plugin: answer says it is deprecated and redirected to `MetaHumanSDK` on both pins (`ue-metahuman-runtime`).
7. Agent wants damage from flamethrower particle collisions: answer requires a gameplay trace (`ue-niagara-flamethrower`, `ue-physics-chaos`) because Niagara events are CPU-only and visual.
8. Agent asks to run Python gameplay code during PIE: answer says Python is editor-only (Epic) and points to `ue-pie-python` for driving PIE from editor scripts.
9. Agent on 5.7.4 or 5.8.4 wants `r.Shadow.CSMShadowDepthReuse` for a sky scene: answer refuses (described on the 5.8 Directional Lights page but not found in the Renderer source of either pin) and points to `ue-sky-weather-performance`.
10. Agent asks to install or mimic Ultra Dynamic Sky names: answer says the pack is not installed and not used, and builds the feature from native components (`ue-sky-time-of-day`, `ue-weather-state-system`) without the pack's naming.
11. Agent wants several actors to write weather values to materials: answer requires one weather owner writing one Material Parameter Collection (`ue-weather-state-system`).

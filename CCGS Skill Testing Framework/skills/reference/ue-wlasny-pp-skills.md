# Spec: original CCGS knowledge skills (provenance wlasny_PP)

Skills: `ue-subsystems`, `ue-logging-and-assertions`, `ue-navigating-engine-source`, `ue-core-types-and-containers`, `ue-pie-python`, `ue-debugging-techniques`, `ue-material-graph-effects`, `ue-master-material-authoring`, `ue-landscape-and-foliage`, `ue-auto-landscape-materials`, `ue-landscape-rvt-and-grass`, `ue-niagara-flamethrower`, `ue-niagara-sequenced-effects`, `ue-niagara-custom-modules`, `ue-niagara-mesh-disintegration`, `ue-metahuman-runtime`, `ue-smart-objects`, `ue-interchange-58`, `ue-platform-targets`, `ue-xr-openxr`.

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

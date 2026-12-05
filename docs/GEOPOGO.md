# Geopogo OSM City Data Loader

Checked on 15 November 2026. Geopogo is not installed.

Producer sources: [geopogo.ai/unreal](https://geopogo.ai/unreal) and [geopogo.ai/unreal/docs](https://geopogo.ai/unreal/docs). The project pin stays Unreal Engine 5.8. Gap: [production/gaps/GAP-003-geopogo-kompatybilnosc.md](../production/gaps/GAP-003-geopogo-kompatybilnosc.md).

## Verdict

The producer's declaration is Unreal Engine **5.3 or 5.7**, Windows 64-bit. The approved CCGS pin is **5.8**. The requirements table has no 5.8. Binaries are Win64 only. The documentation says Mac and Linux are planned, and the current version is compiled for Windows.

The kit has no `.uproject` file. The install instructions copy a purchased `OSMLoader` zip into `YourProject/Plugins/OSMLoader/`. That zip is not in this kit's Fab library. The plugin cannot be built or run here.

## What the producer declares, and what follows

| Request | Producer documentation |
|---|---|
| Buildings from OpenStreetMap | Walls and roofs extruded from OSM tags. Separate material slots. |
| Streets and roads | Road ribbons, width by type, intersections. |
| Parks and green areas | Polygons of parks, gardens, and recreation grounds. |
| Rivers and bodies of water | Flat water polygons. |
| Terrain and spatial data | A ground plane on the query rectangle, with water cutouts. This is not a height model. |
| An area from coordinates or a radius | A rectangle (south, north, west, east) or a center and a radius in kilometres. |
| Thousands of actors | The product page states more than 24,000 actors. Documentation: at a 4 km radius 50,000-100,000 actors can be created. That is the producer's number, not a measurement of this project. |
| UE5 and Windows | Narrowed to 5.3 or 5.7, Win64. |

Editor panel: Window → Geopogo OSM City Data Loader. Geometry is created in the editor. A packaged game does not query the network. Actors saved in the level stay in the build. The plugin enables `ProceduralMeshComponent`.

The producer describes map data as coming from OpenStreetMap and its contributors. The plugin's own license was not read from the Fab card, so it does not enter the third-party software registry.

## The CCGS kit

Import is not a list of eight sectors and is not canon text. The `world-optimization` package still requires a measurement file before a frame count or an actor count becomes a budget.

The Geopogo add-on for Blender is a different product (early access, Blender 3.x / 4.x). That was not installed either.

UnrealClaude stays a separate plugin with an `EngineVersion` declaration of 5.7.0. It was not tested together with Geopogo.

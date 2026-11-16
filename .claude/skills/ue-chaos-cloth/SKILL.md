---
name: ue-chaos-cloth
description: "Chaos Cloth Asset / panel Cloth Editor (Beta 5.7, production ready 5.8): skeletal mesh clothing data, ReferenceBone, accessory meshes; 5.8 CLO/Marvelous round-trip, USD constraints, Cloth Interactor data."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, gameplay-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Chaos Cloth (panel cloth editor, outfits)

The panel-based Cloth Editor ingests DCC panel setups (CLO/Marvelous Designer) and builds cloth via Dataflow, replacing the legacy skeletal-mesh cloth workflow.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Cloth Editor Beta; accessory meshes Experimental. |
| UE 5.8.4 | Production ready (Epic: "Chaos cloth is production ready"). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ChaosCloth` | Chaos Cloth | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `ChaosClothAsset` | Chaos Cloth Asset | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosClothEditor` | Chaos Cloth Editor | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosOutfitAsset` | Chaos Outfit Asset | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosClothAssetDataflowNodes` | Chaos Cloth Asset Dataflow Nodes | 5.8.4 | 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Character garments and capes; importing DCC panel cloth.

## When not to use

Cheap cosmetic secondary motion -> `ue-control-rig-physics` (Control Rig Dynamics, 5.8).

## Workflow

1. 5.7: add cloth/outfit assets as skeletal mesh clothing data so render sections deform without an extra cloth component; ReferenceBone node / Local Damping space for explicit reference frames.
2. 5.7 accessory meshes (Experimental): convert a sim mesh collection; Imported Vertex IDs help match reordered vertices.
3. 5.8: non-destructive round-trip with CLO/Marvelous; USD constraints and attributes import; panel structure and springs preserved; Cloth Interactor asset data to set property groups from Blueprints.
4. Keep garment source files and licences in the asset register.

## Verify

- Simulate in the editor and in PIE on the target character at target framerate; unmeasured = `NOT ASSESSED`.

## Gotchas

- 5.7 Cloth Editor is Beta - sign-off required.
- Garments need provenance tags like any imported asset.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Panel Cloth Editor Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.8)
- [Panel Cloth Editor Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.7)
- [UE 5.7 release notes - Chaos Cloth](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoscloth)
- [UE 5.8 release notes - Chaos Cloth](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoscloth)

## Related skills

- `ue-dataflow`
- `ue-mutable`
- `ue-metahuman-creator`

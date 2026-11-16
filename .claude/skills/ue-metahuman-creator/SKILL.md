---
name: ue-metahuman-creator
description: "MetaHuman Creator in-engine (plugin MetaHumanCharacter): create, conform and assemble MetaHumans; 5.7 Python/Blueprint automation and Linux/macOS; 5.8 full-body Mesh to MetaHuman, unbaked materials, custom lighting."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, technical-artist, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** art-director, technical-artist, unreal-specialist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MetaHuman Creator in Unreal Engine

MetaHuman Creator is the MetaHuman Character Editor inside Unreal Engine (fully integrated since 5.6): face, body, hair, clothing and materials, producing rigged, game-ready characters. Characters for UE 5.5 and earlier stay in the web application. Epic's quick start: install UE with *MetaHuman Creator Core Data*, enable the **MetaHuman Creator** plugin, create a MetaHuman character asset in the Content Browser, edit it, then assemble (e.g. with the UE Cine pipeline) to get a character Blueprint.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available (in-engine since 5.6). 5.7 adds Linux/macOS, posed body conforming, Python/Blueprint API for editing and assembly. |
| UE 5.8.4 | Available. 5.8 adds combined head+body Mesh to MetaHuman from any topology, unbaked materials/textures, custom lighting preview scenes. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MetaHumanCharacter` | MetaHuman Creator | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MetaHumanSDK` | MetaHuman SDK | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `MetaHumanCoreTech` | MetaHuman Core Tech | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Creating or converting hero/NPC humans.
- Automating character edits/assembly in a pipeline (5.7+ API).
- Converting a scan or DCC mesh into a MetaHuman (5.8 full-body).

## When not to use

Crowds -> `ue-metahuman-crowds`. Facial/body animation capture -> `ue-metahuman-animator`. Lore/appearance decisions are the user's - never invent a character's look.

## Workflow

1. Check the pin: full-body Mesh to MetaHuman, unbaked materials and custom lighting scenes are 5.8 features; do not plan them on 5.7.4.
2. Install Core Data with the engine and enable the plugin (edits `.uproject`; lock and ask).
3. Create the character asset, design it, then assemble. Upgrading characters across engine versions: follow Epic's "MetaHuman 5.8 Upgrade Scenarios" page on a copy first.
4. 5.7+: batch edits/assembly via Python or Blueprint (sculpting, conforming, wardrobe, rigging, textures).
5. 5.8 Mesh to MetaHuman: head and/or body of any topology, conformed in one step; humanoids only; result adopts MetaHuman topology and rig.
6. 5.8 unbaked assembly: author textures/materials in standard editors or export to a DCC; use overrides so default assemblies still bake.

## Verify

- Open the assembled Blueprint in a test level with the project's lighting (5.8: custom lighting scene in the Creator).
- Run `/ue-asset-pipeline` checks on the assembled assets.

## Gotchas

- Epic's page states the Unreal Engine EULA applies to MetaHuman characters upgraded from the web app; record licence terms in the asset register before any commercial use (unknown = `licencja_nieznana`).
- Fab MetaHuman-compatible content may be paid; agents never acquire Fab items.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [MetaHuman Creator in Unreal Engine](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-in-unreal-engine?application_version=5.8)
- [From Custom Mesh (Mesh to MetaHuman)](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-from-custom-mesh-tool-in-unreal-engine?application_version=5.8)
- [Unbaked assembly](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-unbaked-assembly-in-unreal-engine?application_version=5.8)
- [UE 5.7 release notes - MetaHuman Creator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metahumancreator)
- [UE 5.8 release notes - MetaHuman Creator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metahumancreator)

## Related skills

- `ue-metahuman-animator`
- `ue-metahuman-crowds`
- `ue-skeletal-editor-blendshapes`
- `ue-chaos-hair`

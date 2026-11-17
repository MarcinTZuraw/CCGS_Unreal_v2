---
name: plugin-lgui-canvas-3d-ui
description: "Use when UI is built with LGUI instead of UMG: LGUICanvas render modes (screen, world, render target), UIItem anchors, UISprite/UIText/UITexture, batching and draw calls, and choosing LGUI vs UMG per screen."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, technical-artist, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin LGUI (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [LGUI]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui/ux, programming]
  content_kinds: [blueprint, material]
  engine_574: "plugin installed (3.4.24); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (3.4.25); workflow NOT ASSESSED until run"
  trigger_keywords: ["LGUI", "LGUICanvas", "world-space UI", "UIItem", "UIText", "batching"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `LGUI`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# LGUI: canvases, UI items and batching for screen and world-space UI

LGUI renders UI as meshes in the world or on screen, which suits diegetic and VR UI. It has its own anchors, batching and text, so mixing it with UMG needs clear rules.

## What the plugin contains (read-only analysis)

- `ULGUICanvas` (`GetActualRenderMode`, `GetActualRenderTarget`, clip type, pixel-perfect, sort order), `UUIItem` anchors (`GetAnchorMin`/`Max`, `GetAnchoredPosition`), `UUIText` (font, overflow, rich text), `UUIBaseRenderable` (`SetColor`, `SetAlpha`, raycast type), `UUIBatchMeshRenderable`.
- Actors: `AUISpriteActor`, `AUITextActor`, `AUITextureActor`, `AUIBackgroundBlurActor`, `AUIBackgroundPixelateActor`; `ULGUIManager` layout and culture-change registration.
- Modules `LGUI`, `LGUIEditor`, `LGUIComponentVisualizer`, `LGUIK2Nodes`, `LTween` (runtime on Win64, Mac, Linux, iOS, Android). LGUI is a separate UI system from UMG with its own canvas, batching and event system.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | LGUI 3.4.24 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | LGUI 3.4.25 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LGUI3DUI1e96f9daaf2aV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Diegetic, VR or heavily world-space UI is planned.

## When not to use

UMG/CommonUI screens (`ue-umg-commonui`), LGUI events (`plugin-lgui-events-navigation`).

## Workflow

1. Decide per screen: UMG for flat menus, LGUI for world-space or VR.
2. Pick the canvas render mode and resolution; set pixels-per-unit for world canvases.
3. Build layouts with anchors, not absolute positions; test three aspect ratios.
4. Keep texts and sprites batchable (shared atlases, few material variants) and count draw calls.
5. Hook culture changes for localised text.

## Verify

- Draw-call counts per screen and aspect-ratio screenshots.

## Gotchas found in the plugin

- Background blur and pixelate actors are expensive post effects.
- Custom materials break batching.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/` (read-only; never copied into the project)

## Related skills

- `ue-umg-commonui`
- `plugin-lgui-events-navigation`
- `ue-ui-perf-budgets`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UI is built with LGUI. Do NOT use it for: UMG/CommonUI screens (`ue-umg-commonui`), LGUI events (`plugin-lgui-events-navigation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Decide per screen.
3. Pick the canvas render mode and resolution.
4. Build layouts with anchors, not absolute positions.
5. Keep texts and sprites batchable (shared atlases, few material variants) and count draw calls.
6. Hook culture changes for localised text.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); LGUI is installed for both pins (3.4.24 on 5.7.4, 3.4.25 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER mix LGUI and UMG in one screen without a written reason.
- NEVER ship blur actors without measuring cost.
- NEVER hardcode UI text that needs localisation.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: draw-call numbers and screenshots on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] UI system choice
- [ ] Render mode
- [ ] Anchors
- [ ] Batching
- [ ] Localisation

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | LGUI 3.4.24 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | LGUI 3.4.25 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LGUI3DUI1e96f9daaf2aV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: LGUI 3.4.24.
- 5.8.4: LGUI 3.4.25; same headers.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) LGUI tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

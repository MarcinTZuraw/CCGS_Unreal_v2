---
name: ue-ui-import-fonts
description: "MUST use when a UI font or UI texture is imported and must carry a licence tag plus a CCGS_UI IMPORT line. Complements ue-import-interchange; do not invent an Interchange font factory."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, ui-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official font factories, Interchange textures, and a licence receipt). Complements `ue-import-interchange` / `ue-interchange-58` (general Interchange planner) and leaves runtime style use to `ue-umg-commonui`.

# UI font and texture import with a licence tag

General Interchange planner work stays in `ue-import-interchange`. This skill is the UI-asset pass: a font or a UI texture is imported through official factories and is not done until a licence tag is recorded.

Fonts (both pins) — there is no `UInterchangeFontFactory` / `UInterchangeFont` in either official tree. Use:

- `UFontFactory` — creates a `UFont`
- `UFontFileImportFactory` — binary font-file import / reimport (`FReimportHandler`)
- `UTrueTypeFontFactory` (with `UFontImportOptions`) — raster TrueType import
- Runtime objects: `UFont`, `UFontFace`, `FFontImportOptions`

Textures (both pins) go through the default-on `Interchange` plugin:

- `UInterchangeTextureFactory`, `UInterchangeTextureFactoryNode`, `UInterchangeGenericTexturePipeline`

The skill text is `wlasny_PP`. The imported bytes are not: record the licence tag (for example the project's own tag, or a declared third-party licence) before the import is considered done. An import with no licence tag is FAIL. Do not paste official factory source into the project.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_UI IMPORT pin=<5.7.4|5.8.4> asset=<path> kind=<font|texture> licence=<tag> bytes=<int>`

FAIL if the line is missing, if `licence` is empty, if `bytes` is 0, if `kind` is `font` but the object is not a `UFont` / `UFontFace`, or if an unsourced factory name was used.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `UFontFactory`, `UFontFileImportFactory`, `UTrueTypeFontFactory`, `UFont`, `UFontFace` | available | available |
| `UInterchangeTextureFactory`, `UInterchangeGenericTexturePipeline` | available | available |
| `UInterchangeFontFactory` | absent | absent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a UI font or UI texture is imported and must carry a licence tag plus `CCGS_UI IMPORT`. Do NOT use it for: general Interchange planner/executor work (`ue-import-interchange`, `ue-interchange-58`), or audio/animation imports.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the source file, the expected kind (`font` or `texture`), the destination path, and the licence tag that must be recorded.
3. Confirm the official factory on this pin: font files use `UFontFactory` / `UFontFileImportFactory` / `UTrueTypeFontFactory`; textures use `UInterchangeTextureFactory` / `UInterchangeGenericTexturePipeline`. Do not invent `UInterchangeFontFactory`.
4. Refuse to import when the licence tag is missing. Run the official factory only after a lock and "May I write this to [path]?". On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_UI IMPORT` with `licence` and `bytes`. FAIL if `licence` is empty, if `bytes` is 0, or if the object type does not match `kind`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER import a font or UI texture without a recorded licence tag.
- NEVER invent `UInterchangeFontFactory` or any unsourced font translator; fonts use the `UFont*Factory` types.
- NEVER redo the general Interchange planner/executor contract from `ue-import-interchange`.
- NEVER paste official factory source into the project as original text.

### 4. Definition of Done (evidence required)

- Required evidence: the source path, the factory used, the licence tag, the resulting `UFont` / `UFontFace` or texture path, and a `CCGS_UI IMPORT pin=... asset=... kind=... licence=... bytes=...` line.
- FAIL if the line is missing, `licence` is empty, `bytes` is 0, the object type does not match `kind`, or an unsourced factory name was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Font imports used `UFontFactory` / `UFontFileImportFactory` / `UTrueTypeFontFactory`
- [ ] Texture imports used `UInterchangeTextureFactory` (or the generic texture pipeline)
- [ ] `UInterchangeFontFactory` was not invented
- [ ] Licence tag is recorded and present in the proof line
- [ ] `bytes` is greater than 0
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official font factories and `UFont` / `UFontFace` were found. Interchange texture factory types were found. `UInterchangeFontFactory` is absent. A live import was not executed in this staging pass. |
| 5.8.4 | The same official font factories and Interchange texture types are present. `UInterchangeFontFactory` is still absent. A live import was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: pointing a font file at Interchange and hoping for a font factory will not work; use `UFontFileImportFactory` or `UTrueTypeFontFactory`.
- 5.8.4: do not pull 5.8-only Interchange stacks into a UI texture import, and still do not invent a font Interchange factory.
- Both pins: a successful factory call with no licence tag is still FAIL. The skill text being `wlasny_PP` does not licence the font or image bytes.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Editor/UnrealEd/Classes/Factories/FontFactory.h`, `FontFileImportFactory.h`, `TrueTypeFontFactory.h`, `Engine/Plugins/Interchange` texture factory and `UInterchangeGenericTexturePipeline`.

<!-- skill-contract:end -->

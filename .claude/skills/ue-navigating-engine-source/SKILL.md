---
name: ue-navigating-engine-source
description: "Navigating the installed Unreal Engine 5.7.4/5.8.4 trees: Engine vs project directories, Runtime/Editor/Developer/Programs, modules vs plugins, Public/Private/Internal. MUST use when an answer needs an engine header or source path."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, unreal-specialist, tools-programmer, lead-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Navigating the engine source

Every engine fact in CCGS must be anchored to a versioned Epic page or to a path inside the installed engine tree of the active pin. Epic's Directory Structure page describes the layout this skill relies on: the root holds `Engine`, `Templates` and `GenerateProjectFiles.bat`; engine and project share `Binaries`, `Build`, `Config`, `Content`, `DerivedDataCache`, `Intermediate`, `Plugins`, `Saved` and `Source`. Engine source is split into `Developer` (editor and engine), `Editor` (editor only), `Programs` (external tools) and `Runtime` (engine only). Project modules have `Public` (module header), `Private` (`.cpp` files), `Internal` (cross-module includes inside one plugin or module) and the legacy `Classes` folder, which Epic says should not be added to.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Directory Structure, same text as 5.8). Installed binary build under the 5.7 engine root resolved by `tools/ue_engine_path.py`. |
| UE 5.8.4 | Documented (same page text). Installed binary build under the 5.8 engine root. Header paths can move between pins: re-resolve every path on the active pin. |

Epic also documents building from GitHub source (Release branch = current official release, `ue5-main` = active development that may be ahead of both releases). CCGS pins are the installed launcher builds 5.7.4 and 5.8.4: code read from `ue5-main` or a different release branch is NOT evidence for either pin.

## When to use

- A skill, review or ADR must cite where a class, macro or module lives.
- A compile error names a header and you need its module to add to `*.Build.cs`.
- Deciding whether code belongs in a module (code only) or a plugin (code plus assets and a `.uplugin`).

## When not to use

Writing gameplay code itself (`ue5-cpp-programmer`); setting up a plugin (`ue-plugin-dev`); build or packaging (`ue-build-package`).

## Workflow

1. Resolve the engine root for the active pin with `python tools/ue_engine_path.py`; never type a drive path from memory.
2. Classify the question: runtime code lives under `Engine/Source/Runtime`, editor-only code under `Engine/Source/Editor`, shared editor/engine code under `Engine/Source/Developer`, tools under `Engine/Source/Programs`, optional features under `Engine/Plugins/<Category>/<Plugin>`.
3. Search headers with Grep limited to that subtree and the `Public` folders first; a symbol found only under `Private` is not a supported include for game code.
4. Read the owning `*.Build.cs` next to the header to get the module name; add that module to the project dependency list instead of copying code.
5. For a plugin symbol, open the `.uplugin` and record `EnabledByDefault`, beta/experimental flags and the module type before recommending it.
6. Run `python tools/ue_api_anchor_check.py --skill <skill>` for any skill you edit, so every identifier it names exists on both pins.
7. Cite the path relative to the engine root (for example `Engine/Source/Runtime/Core/Public/...`) with the pin; never cite an absolute personal path.

## Verify

- The cited relative path exists under the active pin root (Glob result pasted).
- `tools/ue_api_anchor_check.py` reports no missing identifier for the edited skill on 5.7.4 and 5.8.4.

## Gotchas

- Project `Config` values override `Engine/Config`; read both when explaining a setting.
- Engine `Content` is visible to every project that uses that engine install; project `Content` is not shared.
- `Intermediate` and `DerivedDataCache` are generated: never cite or commit them as sources.
- The first launch of a fresh source build fills the DDC and is slow; that is not a regression signal.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Directory Structure (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-directory-structure?application_version=5.8)
- [Directory Structure (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-directory-structure?application_version=5.7)
- [Downloading Unreal Engine Source Code (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/downloading-source-code-in-unreal-engine?application_version=5.8)
- [Downloading Unreal Engine Source Code (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/downloading-source-code-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-plugin-dev`
- `ue5-cpp-programmer`
- `ue-build-package`
- `ue-logging-and-assertions`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an answer, review or skill must cite an engine header, module or plugin path on the active pin. Do NOT use it for: Writing gameplay code itself (`ue5-cpp-programmer`); setting up a plugin (`ue-plugin-dev`); build or packaging (`ue-build-package`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Resolve the engine root for the active pin with `python tools/ue_engine_path.py`; never type a drive path from memory.
3. Classify the question: runtime code lives under `Engine/Source/Runtime`, editor-only code under `Engine/Source/Editor`, shared editor/engine code ...
4. Search headers with Grep limited to that subtree and the `Public` folders first; a symbol found only under `Private` is not a supported include for ...
5. Read the owning `*.Build.cs` next to the header to get the module name; add that module to the project dependency list instead of copying code.
6. For a plugin symbol, open the `.uplugin` and record `EnabledByDefault`, beta/experimental flags and the module type before recommending it.
7. Run `python tools/ue_api_anchor_check.py --skill <skill>` for any skill you edit, so every identifier it names exists on both pins.
8. Cite the path relative to the engine root (for example `Engine/Source/Runtime/Core/Public/...`) with the pin; never cite an absolute personal path.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER cite code from ue5-main, another release branch or memory as evidence for 5.7.4 or 5.8.4.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the relative engine path found by Glob on the active pin and a clean tools/ue_api_anchor_check.py run for the edited skill.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every cited path is relative to the engine root and names the pin
- [ ] Public headers are preferred over Private ones
- [ ] The owning Build.cs module is named for each new dependency
- [ ] The cited relative path exists under the active pin root (Glob result pasted).
- [ ] `tools/ue_api_anchor_check.py` reports no missing identifier for the edited skill on 5.7.4 and 5.8.4.
- [ ] Project `Config` values override `Engine/Config`; read both when explaining a setting.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Directory Structure, same text as 5.8). Installed binary build under the 5.7 engine root resolved by `tools/ue_engine_path.py`. |
| 5.8.4 | Documented (same page text). Installed binary build under the 5.8 engine root. Header paths can move between pins: re-resolve every path on the active pin. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-directory-structure?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-directory-structure?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/downloading-source-code-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/downloading-source-code-in-unreal-engine?application_version=5.7
- Repository: `tools/ue_api_anchor_check.py`
- Repository: `tools/ue_engine_path.py`
<!-- skill-contract:end -->

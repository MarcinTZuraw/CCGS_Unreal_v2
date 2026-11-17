---
name: plugin-webview-js-bridge
description: "Use when page JavaScript and Unreal exchange messages through WebView: BindJsEventOne/UnbindJsEventOne, ExecuteJavascript, JSON payloads with MatureJson helpers, schema checks and treating page input as untrusted."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, security-engineer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin WebView (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [WebView]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [blueprint]
  engine_574: "plugin installed (1.0.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.0.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["WebView", "JavaScript bridge", "BindJsEventOne", "ExecuteJavascript", "MatureJson"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `WebView`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# WebView (CEF): JavaScript to Unreal messaging with validated JSON

The bridge lets a page call into the game. Every message is untrusted input, so it needs a small fixed set of events, a JSON schema, and validation before anything in the game changes.

## What the plugin contains (read-only analysis)

- `WebBase.h`: `BindJsEventOne`, `UnbindJsEventOne`, `ExecuteJavascript`; `MatureJson` value/object/array helpers (`Parse`, `GetString`, `HasKey`, `ToString`, ...).
- Modules: `CefBase`, `WebView`, `BaseBrowser`, `MatureJson` (+`MatureJsonK2Node`); CEF-based, so the shipped build carries Chromium binaries and their licences.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | WebView (aSurgingRiver, CEF) 1.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | WebView (aSurgingRiver, CEF) 1.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/aWebView74f50ca77e9dV12/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A web panel must trigger game actions or receive game data.

## When not to use

browser setup (`plugin-webview-browser-widget`), HTTP REST from C++ (engine HTTP module).

## Workflow

1. Define a fixed list of event names and JSON shapes.
2. Bind events with `BindJsEventOne`; unbind on widget destruction.
3. Parse with MatureJson and validate every field before acting; reject unknown keys.
4. Send data to the page with `ExecuteJavascript` using escaped JSON, never string-built code from user text.
5. Write a test page that sends valid and malformed messages.

## Verify

- Test-page log: valid messages act, malformed ones are rejected.

## Gotchas found in the plugin

- String-concatenated JavaScript is an injection vector.
- Bindings left after widget destruction call dead objects.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11/` (read-only; never copied into the project)

## Related skills

- `plugin-webview-browser-widget`
- `ue-sec-server-rpc-validation`
- `ue-umg-commonui`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when JavaScript and Unreal exchange messages through WebView. Do NOT use it for: browser setup (`plugin-webview-browser-widget`), HTTP REST from C++ (engine HTTP module).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define a fixed list of event names and JSON shapes.
3. Bind events with `BindJsEventOne`.
4. Parse with MatureJson and validate every field before acting.
5. Send data to the page with `ExecuteJavascript` using escaped JSON, never string-built code from user text.
6. Write a test page that sends valid and malformed messages.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); WebView (aSurgingRiver, CEF) is installed for both pins (1.0.0 on 5.7.4, 1.0.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER execute page-provided strings as commands.
- NEVER act on unvalidated JSON.
- NEVER build JavaScript from player text without escaping.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: event schema and test-page log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Event list
- [ ] Bind/unbind
- [ ] Validation
- [ ] Escaped output
- [ ] Malformed test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | WebView (aSurgingRiver, CEF) 1.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | WebView (aSurgingRiver, CEF) 1.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/aWebView74f50ca77e9dV12/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) WebView tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

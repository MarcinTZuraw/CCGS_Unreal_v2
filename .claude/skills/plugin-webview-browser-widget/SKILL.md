---
name: plugin-webview-browser-widget
description: "Use when an in-game or tool UI embeds web pages with the aSurgingRiver WebView plugin: WebBase load/navigation, input modes (mouse/keyboard/penetrate), dev tools off in shipping, URL allow-lists, cookies and packaging CEF binaries."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ue-umg-specialist, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin WebView (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [WebView]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui/ux, programming]
  content_kinds: [blueprint, config]
  engine_574: "plugin installed (1.0.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.0.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["WebView", "CEF", "in-game browser", "LoadString", "ExecuteJavascript", "dev tools"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `WebView`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# WebView (CEF): embedding a browser widget safely

An embedded browser is a whole Chromium inside the game. It needs an allow-list of what it may load, shipping builds without dev tools, and a check that the CEF files are packaged and licensed.

## What the plugin contains (read-only analysis)

- `WebBase.h`: `LoadString`, `Reload`/`ReloadNoCache`, `GoBack`/`GoForward`, `GetUrl`, `ExecuteJavascript`, `ShowDevTools`, `MouseMode`, `KeyboardMode`, `Penetrate`, `ZoomLevel`, `StopRender`, `AudioOnUE`.
- `WebViewFunLib.h`: `SetCookie`, `DeleteCookies`, `PopupURL`, `EncodeURL`, `MouseTransparency`, `Base64Encode`/`Decode`, `Zip`/`UnZip`.
- Modules: `CefBase`, `WebView`, `BaseBrowser`, `MatureJson` (+`MatureJsonK2Node`); CEF-based, so the shipped build carries Chromium binaries and their licences.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | WebView (aSurgingRiver, CEF) 1.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | WebView (aSurgingRiver, CEF) 1.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/aWebView74f50ca77e9dV12/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A launcher, news panel or tool page is shown inside Unreal.

## When not to use

native UMG screens (`ue-umg-commonui`), JS bridge design (`plugin-webview-js-bridge`).

## Workflow

1. List the allowed origins; load only those and block navigation elsewhere.
2. Disable `ShowDevTools` and logging in shipping builds.
3. Set input mode per screen (mouse/keyboard/penetrate) and test focus switching with gamepad.
4. Clear cookies on logout; never store tokens in page-accessible storage.
5. Package a build and confirm CEF files are present and their licences listed.

## Verify

- Packaged-build check listing CEF files and a navigation test that blocks a non-listed URL.

## Gotchas found in the plugin

- Browsers keep rendering offscreen unless stopped (`StopRender`).
- Mouse penetration settings can make clicks fall through to the game.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/aWebView49bbe282c137V11/` (read-only; never copied into the project)

## Related skills

- `plugin-webview-js-bridge`
- `ue-umg-commonui`
- `ue-sec-secrets-config-hygiene`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a web page is embedded with the WebView plugin. Do NOT use it for: native UMG screens (`ue-umg-commonui`), JS bridge design (`plugin-webview-js-bridge`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List the allowed origins.
3. Disable `ShowDevTools` and logging in shipping builds.
4. Set input mode per screen (mouse/keyboard/penetrate) and test focus switching with gamepad.
5. Clear cookies on logout.
6. Package a build and confirm CEF files are present and their licences listed.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); WebView (aSurgingRiver, CEF) is installed for both pins (1.0.0 on 5.7.4, 1.0.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER load arbitrary user-supplied URLs.
- NEVER ship with dev tools enabled.
- NEVER omit Chromium licence notices from the build.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: allow-list, navigation test log and packaged file list on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Allow-list
- [ ] Dev tools off
- [ ] Input modes
- [ ] Cookies cleared
- [ ] CEF packaged and licensed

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

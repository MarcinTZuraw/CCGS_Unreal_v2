---
name: ue-ui-mvvm
description: "MUST use when a UMG widget is bound through the official ModelViewViewModel plugin and a CCGS_UI MVVM proof is required. Complements the MVVM mention in ue-umg-commonui; do not use for Slate-only IM or 5.8-only MVVMToolset on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-umg-specialist, ui-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** UMG specialist (official MVVM view models and widget views). Complements `ue-umg-commonui` (which only asks you to confirm the plugin) and leaves CommonUI activation proofs to `ue-ui-commonui-actions`.

# UMG ViewModel (ModelViewViewModel) bindings

`ue-umg-commonui` may mention view models. This skill is the producer pass: a `UMVVMViewModelBase` (which participates in `INotifyFieldValueChanged` / Field Notification) is bound to a UMG view (`UMVVMView` / `UMVVMViewClass`) through the official `ModelViewViewModel` plugin, and the game-side collection is reached via `UMVVMGameSubsystem` / `UMVVMViewModelCollectionObject`. Editor helpers such as `UMVVMSubsystem` and `UMVVMViewModelContextResolver` exist on both pins; use them only in the editor.

Plugin facts, identical in kind on both pins:

- `ModelViewViewModel` — `EnabledByDefault` false, `IsBetaVersion` true
- `ModelViewViewModelPreview` — editor, Beta, off by default (optional)
- `SlateModelViewViewModel` — experimental, off by default (optional, not required)

Do not invent helper macros. Use the types above and `INotifyFieldValueChanged`. `UWidgetCompiledBindingLibrary` was not found in either tree.

5.8-only and therefore forbidden as a requirement on 5.7.4: plugin `MVVMToolset` (`Engine/Plugins/Experimental/Toolsets/MVVMToolset/`, experimental, off by default). Do not enable it on 5.7.4.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_UI MVVM pin=<5.7.4|5.8.4> views=<int> viewmodels=<int> bound=<int>`

FAIL if the line is missing, if `views` is 0, if `viewmodels` is 0, if `bound` is 0, or if the plugin was not enabled.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `ModelViewViewModel` (Beta, off by default) | available | available |
| `UMVVMViewModelBase`, `UMVVMView`, `UMVVMGameSubsystem` | available | available |
| Plugin `MVVMToolset` | absent | available, experimental |


## Execution pack: engine tests, project test, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules | `ModelViewViewModel`, `ModelViewViewModelBlueprint`, `ModelViewViewModelEditor`, `ModelViewViewModelDebugger`, `ModelViewViewModelDebuggerEditor`, `ModelViewViewModelAssetSearch` | same | `Engine/Plugins/Runtime/ModelViewViewModel/Source/*/*.Build.cs` |
| Engine automation tests | 4: `System.Plugins.MVVM.BindingExecution`, `BindingHelper`, `FieldValueChanged`, `GetNotifyBindingInfoFromFieldPath` | same 4 | plugin test sources; the prefix `System.Plugins.MVVM` exists only in this plugin |

Engine tests on the pin: `python tools/ue_run.py test --filter System.Plugins.MVVM` (4 tests). They prove the binding machinery, not the project's view models.

Project test: an Automation test that creates the project view model, sets each field the widget binds to and checks that the field-changed broadcast fired, then logs:

`CCGS_MVVM_TEST pin=<5.7.4|5.8.4> viewmodel=<class> fields=<int> notified=<int>`

FAIL when `notified` is lower than `fields` (a setter that skips `UE_MVVM_SET_PROPERTY_VALUE` or `UE_MVVM_BROADCAST_FIELD_VALUE_CHANGED` from `MVVMViewModelBase.h` leaves the widget stale).

Genre profiles (from `.claude/docs/genres/genres.json`):

| Genre | System |
|---|---|
| `rpg` | Menus: inventory, character, quest log |
| `sim_management` | Overlays and data UI |
| `metroidvania` | Map with fog reveal and markers |
| `card_deckbuilder` | Card UI: drag and target |
| `moba` | HUD: ability bar, minimap, scoreboard, shop |

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a UMG widget is bound through the official `ModelViewViewModel` plugin and must emit `CCGS_UI MVVM`. Do NOT use it for: the CommonUI overview (`ue-umg-commonui`), CommonUI activation proofs (`ue-ui-commonui-actions`), or 5.8-only `MVVMToolset` work on a 5.7.4 pin.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the widget blueprint, the expected `UMVVMViewModelBase` class, and the fields that must notify the view.
3. Confirm plugin `ModelViewViewModel` on this pin (Beta, off by default). Enable it only after sign-off and a lock. On 5.7.4, treat `MVVMToolset` as absent and do not require it.
4. Bind a `UMVVMView` to a `UMVVMViewModelBase` through Field Notification (`INotifyFieldValueChanged`) and, at runtime, through `UMVVMGameSubsystem`. Do not invent `UWidgetCompiledBindingLibrary` or unsourced macros. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_UI MVVM`. FAIL if `views`, `viewmodels` or `bound` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER require plugin `MVVMToolset` on 5.7.4; it is 5.8-only.
- NEVER invent `UWidgetCompiledBindingLibrary` or unsourced MVVM helper macros.
- NEVER treat a per-frame UMG function binding as an MVVM proof.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin enable state (record the Beta risk), the view-model class, the widget view, the bound field list, and a `CCGS_UI MVVM pin=... views=... viewmodels=... bound=...` line.
- FAIL if the line is missing, `views` is 0, `viewmodels` is 0, `bound` is 0, the plugin is off, or `MVVMToolset` was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `ModelViewViewModel` is present, still Beta, and enabled only after sign-off
- [ ] View model derives from `UMVVMViewModelBase`
- [ ] A `UMVVMView` is bound; `bound>=1`
- [ ] `MVVMToolset` was not required on 5.7.4
- [ ] 5.7.4 host used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_UI MVVM` is present and above the written floor
- [ ] Engine tests `System.Plugins.MVVM` were run on the active pin (4 tests)
- [ ] The project test logged `CCGS_MVVM_TEST` and `notified` equals `fields` for every view model the widgets use

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ModelViewViewModel` is present (Beta, off by default). `UMVVMViewModelBase`, `UMVVMView` and `UMVVMGameSubsystem` were found. `MVVMToolset` is absent. A live binding was not executed in this staging pass. |
| 5.8.4 | The same MVVM runtime types are present and still Beta. `MVVMToolset` exists as a 5.8-only experimental plugin; it is optional and must not be back-ported as a 5.7.4 requirement. A live binding was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: asking for `MVVMToolset` is a pin miss. The runtime plugin is still Beta; write that in the verdict.
- 5.8.4: `MVVMToolset` remains experimental and off by default; do not silently enable it.
- Both pins: a comment in `ue-umg-commonui` that MVVM is preferred is not a `CCGS_UI MVVM` proof.
- Both pins: the 4 engine tests pass even when a project setter never broadcasts; only the project test catches that.
- Both pins: a filter wider than `System.Plugins.MVVM` (for example `System.Plugins`) runs tests of other plugins and inflates the count.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/ModelViewViewModel/ModelViewViewModel.uplugin`, `Public/ViewModel/MVVMViewModelBase.h`, `Private/MVVMGameSubsystem.cpp`. 5.8-only: `Engine/Plugins/Experimental/Toolsets/MVVMToolset/`.
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Runtime/ModelViewViewModel/Source` (module `Build.cs` files and test sources); repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->

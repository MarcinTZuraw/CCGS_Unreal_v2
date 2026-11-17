---
name: ue-motion-deformers
description: "MUST use when a Deformer Graph (UOptimusDeformer) or ML Deformer (UMLDeformerAsset, UMLDeformerComponent) is bound or proven with a CCGS_MOTION DEFORM line. DeformerGraph and VertexDelta/NearestNeighbor models are beta."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, unreal-specialist, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine / character runtime (official Optimus and ML Deformer bindings). Complements `ue-skeletal-editor-blendshapes` (Skeletal Editor sculpt, not ML).

# Animation Deformer Graph and ML Deformer

Two official stacks may be in scope. Confirm each plugin on this pin before requiring it. If a stack is not installed or not enabled, the result for that stack is `NOT ASSESSED` (or FAIL only when the brief required it).

1. Animation Deformer Graph — plugin `DeformerGraph` (`Engine/Plugins/Animation/DeformerGraph/DeformerGraph.uplugin`): beta and `EnabledByDefault` false on both pins. Official type: `UOptimusDeformer`.

2. ML Deformer — plugin `MLDeformerFramework` (not marked beta or experimental; it does not declare `EnabledByDefault` true, so treat it as off until enabled). Official types: `UMLDeformerAsset`, `UMLDeformerComponent`, `UMLDeformerModel`. Model plugins present on both pins:
   - `NeuralMorphModel` — not marked beta; depends on the framework and `DeformerGraph`.
   - `VertexDeltaModel` — beta.
   - `NearestNeighborModel` — beta.

Enable beta plugins only after sign-off, a lock, and "May I write this to [path]?". This is not morph-target sculpting in the Skeletal Editor (`ue-skeletal-editor-blendshapes`).

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION DEFORM pin=<5.7.4|5.8.4> kind=<optimus|ml> asset=<name> bound=<0|1>`

FAIL if the line is missing, if a required plugin was disabled, or if `bound` is 0 when a binding was required.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `DeformerGraph` (beta, `EnabledByDefault` false); `UOptimusDeformer` | available | available |
| Plugin `MLDeformerFramework`; `UMLDeformerAsset`, `UMLDeformerComponent`, `UMLDeformerModel` | available | available |
| `UNeuralMorphModel`; beta `UVertexDeltaModel`, `UNearestNeighborModel` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official Deformer Graph or ML Deformer asset must be bound or proven with `CCGS_MOTION DEFORM`. Do NOT use it for: Skeletal Editor morph sculpting (`ue-skeletal-editor-blendshapes`); MetaHuman grooms or DNA (`ue-metahuman-*`); requiring a beta model plugin without sign-off.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether the brief needs Optimus, ML Deformer, or both; the asset path; the target skeletal mesh or component; and the model plugin if ML is in scope.
3. Confirm the official plugins on this pin. Enable `DeformerGraph` and/or `MLDeformerFramework` plus the chosen model plugin only after sign-off (beta where marked) and a lock. If a required plugin is absent, stop with `NOT ASSESSED`.
4. Bind `UOptimusDeformer` or `UMLDeformerComponent` / `UMLDeformerAsset` (and the official model type). Do not use Skeletal Editor lattice/morph tools as a substitute.
5. Capture `CCGS_MOTION DEFORM` on the host. On 5.7.4 use `-RenderOffScreen`. FAIL if `bound` is 0 when a binding was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION DEFORM` line is missing or when a written FAIL threshold is crossed.
- NEVER enable beta `DeformerGraph`, `VertexDeltaModel` or `NearestNeighborModel` without sign-off.
- NEVER treat Skeletal Editor blendshape sculpting as an ML Deformer proof.
- NEVER invent a deformer class outside the official types listed here.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state (beta noted), the kind (`optimus` or `ml`), the asset and component, the launch command, and a `CCGS_MOTION DEFORM pin=... kind=... asset=... bound=...` line.
- FAIL if the line is missing, if a required plugin was disabled or absent when required, or if `bound` is 0 when a binding was required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Required official plugins are present and enabled after sign-off
- [ ] Kind is `optimus` (`UOptimusDeformer`) or `ml` (`UMLDeformer*`)
- [ ] Beta model plugins were not silently enabled
- [ ] This is not a Skeletal Editor sculpt pass
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION DEFORM` shows `bound=1` when required

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `DeformerGraph` (beta), `MLDeformerFramework`, `NeuralMorphModel`, and beta `VertexDeltaModel` / `NearestNeighborModel` are present in the official tree. A live bind was not executed in this staging pass. |
| 5.8.4 | The same official plugins and types are present. A live bind was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `MLDeformerFramework` pulls beta `DeformerGraph`. Record both. A missing NNE/runtime dependency should be `NOT ASSESSED`, not a guessed fallback model.
- 5.8.4: do not assume a new default-on ML path; the framework still does not declare `EnabledByDefault` true.
- Both pins: `VertexDeltaModel` and `NearestNeighborModel` are beta even when the framework itself is not.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/DeformerGraph/DeformerGraph.uplugin`, `Engine/Plugins/Animation/MLDeformer/` framework and model `.uplugin` files, `UOptimusDeformer`, `UMLDeformerAsset` / `UMLDeformerComponent`.
<!-- skill-contract:end -->

---
name: plugin-skill-extraction
description: "Generic method to break any Unreal plugin into many CCGS skills by role and content kind: identify module, extract prompt, map to engine, verify; role table, licence tags, checkable DoD. Use when skills are mined from a plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-director, producer, unreal-specialist, tools-programmer, technical-artist, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS method skill; generalised from the project owner's own skill-extraction recipe"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [technical-director, producer, all-roles]
  content_kinds: [cpp, blueprint, mesh, texture, material, sound, animation, widget, config, python, niagara, datatable, map]
  engine_574: "method skill; applies to any plugin built for 5.7.4"
  engine_584: "method skill; applies the same way to plugins built for 5.8.4"
  trigger_keywords: ["extract skills from plugin", "plugin analysis", "skill per role", "content kinds", "prompt template", "skill growth"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS method skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). This is a method skill: it is not derived from any plugin. It adapts a recipe written by the project owner (own text, used with permission) and generalises it; no third-party text is included.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Plugin skill extraction: turning one Unreal plugin into many role-specific skills

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

One plugin holds far more usable knowledge than one skill: setup, workflows, pipeline hooks, budgets, pitfalls, per-pin differences, and a different angle for every role that touches it. This method looks at the plugin the way a game producer would, splits it into modules and content kinds, and turns each into a focused skill with a prompt, an engine mapping and evidence-based verification. The PCG topic skills are owned by another stream and are not part of this skill.

## Method inputs

- A plugin folder under the active engine (for example `<UE_ROOT_5_7>/Engine/Plugins/...`) or a project `Plugins/` folder: the `.uplugin` descriptor (modules, type, loading phase, platform allow list, plugin dependencies).
- Code: `Source/<Module>/Public` headers (UCLASS/USTRUCT/UENUM, `UFUNCTION(BlueprintCallable)`, delegates, `UDeveloperSettings`/config properties), `Private` implementation (authority checks, timers, threads, file I/O, RPCs), `*.Build.cs` dependencies.
- Content kinds (asset names and folders only, never copied): meshes (`SM_`, `SK_`), textures (`T_`), materials (`M_`, `MI_`, `MF_`, `MPC_`), sounds (`SC_`, `MS_`, wave files), animations (`ABP_`, montages), Niagara (`NS_`/`P_`), widgets (`WBP_`/`W_`), Blueprints (`BP_`, `BPFL_`, `BPI_`), DataTables/DataAssets (`DT_`, `DA_`), maps, Python (`Content/Python`), config (`Config/*.ini`).
- The licence evidence: LICENSE file, store page or receipt; the asset licence tags `producent_1_1`, `pochodny_od_producenta`, `wlasny_PP`, `licencja_nieznana`.
- The existing skill index (`CCGS Skill Testing Framework/catalog.yaml`, `.claude/skills/`) to avoid duplicates.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | The method applies to any plugin built for 5.7.4; engine identifiers are checked in the installed 5.7.4 tree. |
| UE 5.8.4 | The method applies to 5.8.4 the same way; plugins not built for 5.8.4 are marked "nie sprawdzone" for that pin. |

## When to use

- A newly ported or bought plugin should feed CCGS with skills.
- The team wants to measure how much skill coverage a batch of plugins adds.

## When not to use

Writing one specific skill whose topic is already clear (use `skill-improve` or the skill-authoring workflow), or legal review of a licence (escalate to the owner; assistants are not lawyers).

## Workflow

1. Identify modules: read the descriptor and list every module with type, loading phase and platforms; read public headers and list classes, Blueprint API, delegates, settings; inventory content by kind with counts.
2. Tag the licence before anything else: plugin keeps its tag; anything we write from the analysis is `wlasny_PP`; Apache/MIT-derived snippets keep their notice. Unknown licence = learning and tests only, never in P.P. or a sold build.
3. Slice by producer questions: setup/enable, main workflow, pipeline integration, performance/budget, pitfalls/debugging, 5.7 vs 5.8 differences, QA/regression - and by role (table below). Each slice that has concrete, plugin-specific facts becomes a candidate skill.
4. Check overlap: search the skill index for the topic; extend an existing skill or reference a generic one instead of duplicating it (one generic skill, many plugin-specific ones that point to it).
5. Extract the prompt: for each candidate write the trigger sentence ("You MUST use this skill when ..."), the inputs the agent must read (named files and classes), and the output it must produce.
6. Map to the engine: name the engine classes and identifiers the workflow depends on and check them in both installed trees (5.7.4 and 5.8.4); write per-pin availability; anything not checked is "nie sprawdzone".
7. Verify: define a checkable Definition of Done for each skill - a command run headless from the terminal through the CCGS engine binding (`tools/ue_engine_path.py`, `UnrealEditor-Cmd.exe` on the resolved pin) with the log kept as proof, and a measured number (instance count, graph or frame time, memory, test pass count) compared with a spec or budget value.
8. Write the skill in the 8-part contract, assign an owner agent and consumers (catalog + agent routing), run `tools/test_skill_contract.py` and `tools/test_skill_ownership.py`, and log the growth (skills per plugin, role and content kind).

## Role table (who gets which skill)

| Role (CCGS agent) | Questions to ask the plugin | Typical skill |
|---|---|---|
| gameplay-programmer | Which components/subsystems, authority, RPCs, timers? | runtime integration |
| technical-artist | Which materials, render targets, meshes, Niagara, budgets? | content pipeline and look |
| level-designer / world-builder | Which actors, volumes, editor tools are placed in levels? | placement procedure |
| sound-designer | Which sounds, sound classes, MetaSounds, events? | audio hookup or bake |
| ui-programmer / ux-designer | Which widgets, delegates, settings menus? | HUD/menu integration |
| systems-designer / game-designer | Which DataTables, rules, tuning numbers? | data authoring and balance |
| ai-programmer | Which decision or perception logic? | AI integration |
| network-programmer | What replicates, which RPCs, what is client-authoritative? | multiplayer audit |
| tools-programmer / devops-engineer / release-manager | Which commandlets, editor tools, packaging steps? | pipeline/CI step |
| performance-analyst | What costs CPU/GPU/memory, which knobs? | budget table |
| qa-tester / qa-lead | What breaks predictably? | test matrix and regression |
| security-engineer | Keys, servers, file and network access? | hardening checklist |

## Verify

- The growth log lists every new skill with its plugin, role and content kind, and the counts before and after.
- Both lints pass and the full test suite is no worse than before the batch.

## Gotchas

- A skill with only generic advice fails the 85% similarity lint and is useless; every skill needs plugin-specific names, numbers and paths.
- Copying or translating plugin code, docs text or assets breaks the licence rule even for "learning".
- A per-pin claim without an identifier check or a run is a guess.
- Trivial plugins get one skill at most; spend effort where the content is.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)

## Related skills

- `skill-improve`
- `skill-test`
- `ue-plugin-dev`
- `asset-audit`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when skills are extracted from an Unreal plugin or a batch of plugins. Do NOT use it for: Writing one specific skill whose topic is already clear (use `skill-improve` or the skill-authoring workflow), or legal review of a licence (escalate to the owner; assistants are not lawyers).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Inventory the plugin: modules (type, phase, platforms), public API, settings, and content by kind with counts.
3. Record the plugin licence tag and the resulting `skill_licence` for everything written.
4. List candidate skills per producer question and per role, and drop candidates without plugin-specific facts.
5. Check each candidate against the skill index for overlap and decide extend / reference / new.
6. For each skill write trigger, inputs, outputs, engine identifiers with per-pin checks, and a DoD with a headless run log plus a measured value against a spec or budget.
7. Assign owner and consumers, run both lints and the full suite, and update the growth log.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy or translate line by line plugin code, documentation text or assets into a skill; write our own text tagged `wlasny_PP`.
- NEVER mark a plugin feature as available on 5.7.4 or 5.8.4 without a check in that engine tree or a run on that pin.
- NEVER accept "peer review" as the Definition of Done: require a headless run log and a measured value compared with a spec or budget.
- NEVER create a skill that duplicates an existing one; extend or reference it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin inventory, the candidate list with keep/drop reasons, the growth log entry (skills per plugin, role, content kind, before/after counts), and the lint and full-suite results (command, exit code, pass counts).
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every skill names concrete classes, files or settings from the plugin
- [ ] Licence tag of the plugin and skill_licence recorded per skill
- [ ] Overlap with existing skills checked
- [ ] Per-pin availability backed by a check or marked nie sprawdzone
- [ ] Each DoD needs a headless run log and a measured value against a budget

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The method applies to any plugin built for 5.7.4; engine identifiers are checked in the installed 5.7.4 tree. |
| 5.8.4 | The method applies to 5.8.4 the same way; plugins not built for 5.8.4 are marked "nie sprawdzone" for that pin. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: plugins ported from 5.5 may compile on 5.7.4 only after API fixes (for example `FindObject(ANY_PACKAGE)` to `FindFirstObject`); record such fixes in the skill pitfalls.
- 5.8.4: a 5.7.4 result never carries over to 5.8.4; rebuild and re-check identifiers in the 5.8.4 tree.

### 8. Sources

- Own CCGS method skill, provenance `wlasny_PP`; adapted from the project owner's own recipe; not derived from any plugin.
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

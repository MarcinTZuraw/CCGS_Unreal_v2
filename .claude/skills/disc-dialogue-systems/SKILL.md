---
name: disc-dialogue-systems
description: "Builds engine-neutral branching dialogue with Ink, Yarn Spinner or a small JSON graph runner: lines, choices, conditions, variables and localization IDs. Use for NPC conversations, dialogue trees, barks, .ink or .yarn files, or dialogue that dead-ends. Not for visual-novel backlog and"
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [narrative-director, writer]
source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills
license: Apache-2.0
copyright: "Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors"
upstream-name: dialogue-systems
engine-pin: "Unreal Engine 5.8"
---

> **Źródło / Source:** adapted from `dialogue-systems` in https://github.com/gamedev-skills/awesome-gamedev-agent-skills (v2.0.0) — **Apache-2.0**. Tekst licencji i NOTICE: `docs/third-party-licenses/`. Zmiany: nazwa `disc-dialogue-systems`, frontmatter CCGS (`owners`, `source`, `license`), odwołania. Wiedza pinned do **UE 5.8** — w razie sprzeczności z `docs/engine-reference/unreal/` wygrywa referencja projektu.
> **Właściciele / owners:** narrative-director, writer

# Dialogue systems

Model conversations as a graph: nodes hold lines, choices branch, conditions gate options and
a variable store remembers what the player did. The first decision is build or adopt: Ink or
Yarn Spinner when writers need real flow control, a small data-driven runner when lines,
choices and flags are enough. Never build a new scripting language.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Engine-agnostic design guidance: the skill needs no engine API, plugin or CVar, so it applies unchanged to 5.7.4. Any Unreal API, plugin or CVar used to build it MUST come from a `ue-*` skill whose 5.7.4 row covers it. |
| UE 5.8.4 | Engine-agnostic design guidance: the skill needs no engine API, plugin or CVar, so it applies unchanged to 5.8.4. Any Unreal API, plugin or CVar used to build it MUST come from a `ue-*` skill whose 5.8.4 row covers it. |

## When to use

- Designing branching conversations, choice menus or narrative state that later lines read.
- Choosing between Ink, Yarn Spinner and a custom JSON/resource graph.
- Wiring a dialogue runtime into the game loop: advance, show choices, run commands, persist.

**Not this skill:** VN presentation and flow (`visual-novel`), quest logic (`rpg`), widget
code (`godot-ui-control`, `roblox-ui`) and UI layout rules (`game-ui-ux`), persisting variables
across sessions (`save-systems`).

## Core workflow

1. **Inspect the project**: existing `.ink`/`.yarn`/`.yarnproject` files, an installed
   integration (ink-unity-integration, inkjs, Yarn Spinner for Unity or Godot), or a JSON graph.
   Keep what exists.
2. **Choose the tool.**
   - **Ink**: prose-first, weave and gather flow, read counts as free flags; best for
     dialogue-heavy or choose-your-own-adventure narrative.
   - **Yarn Spinner**: node-based, explicit `<<commands>>` dispatched to game code, built-in
     line IDs for localization; best for game-driven dialogue with many engine hooks.
   - **Custom runner**: a JSON graph plus about 100 lines of interpreter, when you need full
     control or no dependency.
3. **Define the node contract**: a node yields a line (speaker plus line ID), a choice set, a
   command, or an end/jump. The runner hands lines and choices to the UI and waits.
4. **Keep variables outside the UI** in one store the dialogue reads and writes, so cutscenes,
   tests and saves see the same state.
5. **Author line IDs from day one**; display text comes from a per-locale string table.
6. **Apply costs on the transition** (the choice), not on a node the player can revisit.
7. **Validate before handing back:**
   - Ink: `inklecate -o story.json story.ink` exits 1 on compile errors.
   - Yarn: `ysc compile story.yarn` reports errors; `ysc run --auto-advance story.yarn` plays it
     in the terminal.
   - Custom graph: run `validate_graph()` from `references/runner.md`; it must return no
     problems (missing targets, nodes without an exit, undeclared variables, unreachable nodes).
   - Then walk each choice path once with a script that picks choices in order.

## Patterns

### 1. Engine-neutral dialogue graph (data, not code)

```json
{
  "start": "guard_intro",
  "vars": { "gold": 0, "gate_open": false },
  "nodes": {
    "guard_intro": {
      "speaker": "Guard", "line": "DLG_GUARD_001",
      "choices": [
        { "text": "DLG_OPT_BRIBE", "to": "bribe", "if": "gold >= 50",
          "set": { "gold": "gold - 50" } },
        { "text": "DLG_OPT_LEAVE", "to": "end" }
      ]
    },
    "bribe": {
      "speaker": "Guard", "line": "DLG_GUARD_BRIBED",
      "set": { "gate_open": true },
      "next": "end"
    },
    "end": { "end": true }
  }
}
```

`line`/`text` are **string-table IDs** (localization), not literal text. `if`
gates a choice; `set` mutates the variable store. The gold cost sits on the
*choice*, so it is paid once per pick even if the `bribe` node is revisited; the
idempotent `gate_open` write can live on the node. A string `set` value is an
expression, so a literal string needs inner quotes: `"mood": "'angry'"`. The full
interpreter that walks this graph is in `references/runner.md`. Its variable store
starts from `vars`; replace those defaults with the player's saved narrative state
when starting a real conversation. Declare every referenced variable so unknown
names still expose authoring mistakes.

### 2. Runner step (a state machine over the graph)

```gdscript
# Godot 4.7. The runner holds the current node and a variable store. Every line
# waits for the player: the UI calls choose() or the continue callback.
func goto(id: String) -> void:
    current = graph.nodes[id]
    apply_set(current.get("set", {}))
    if current.get("end", false):
        ui.close()
        return
    if current.has("line"):
        ui.show_line(current.get("speaker", ""), localize(current.line))
    if current.has("choices"):
        var shown = current.choices.filter(func(c): return eval_cond(c.get("if", "")))
        ui.show_choices(shown)            # only choices whose condition passes
    elif current.has("next"):
        var next_id: String = current.next
        ui.show_continue(func(): goto(next_id))   # advance when the player continues

func choose(choice: Dictionary) -> void:   # called when the player picks a choice
    apply_set(choice.get("set", {}))       # write on the transition (revisit-safe)
    goto(choice.to)
```

### 3. Ink — branching with knots, choices, and variables (inkle)

```ink
// Ink: '*' = once-only choice, '+' = sticky. [bracketed] text shows only in the
// choice, not the printed result. '->' diverts; '-> END' stops the flow.
VAR gold = 60
-> guard_intro                    // the story starts at the top: divert into a knot

=== guard_intro ===
The guard blocks the gate.
* {gold >= 50} [Offer 50 gold]   "Here, take it."
    ~ gold = gold - 50
    The guard pockets it and steps aside. -> END
* [Leave]   You turn back. -> END
```

Ink tracks how often each knot was seen, so `{visited_knot}` is a built-in
condition. Variables are global (`VAR`) or temporary (`~ temp`).

### 4. Yarn Spinner — nodes, options, and commands (Yarn Spinner 3.x)

```yarn
title: GuardIntro
---
<<declare $gold = 60>>
<<declare $gate_open = false>>
Guard: You can't pass.
-> Offer 50 gold <<if $gold >= 50>>
    <<set $gold = $gold - 50>>
    Guard: ...fine. Go on through.
    <<set $gate_open to true>>
-> Leave
    Guard: Good choice.
===
```

Yarn lines may start with `Speaker:`; options use `->`; `<<set>>`/`<<declare>>`
manage `$variables`; `<<if>>` gates an option; `<<jump NodeName>>` moves between
nodes. Interpolate values in text with `{$gold}`. Declare every variable before first
use: an undeclared one still compiles (Yarn infers its type and a zero/false/empty
start value) with only a warning, which hides typos. These constructs are unchanged from
Yarn Spinner 2.x.

## Gotchas

- **Display strings in the script** instead of line IDs turn localization into a rewrite.
  Yarn tags lines with `#line:` IDs (`ysc tag` adds them); Ink has no line IDs, so tag lines
  yourself (`#id:guard_01`) or translate whole files.
- **A cost on a revisitable node** (`gold - 50` on `bribe`) is paid again on every visit. Put it
  on the choice, or guard it with a seen-flag.
- **Ink `*` versus `+`.** `*` choices vanish after one use, so a looping hub menu built from `*`
  empties itself. Hub menus use sticky `+`.
- **Ink choice text printed twice or not at all.** Text inside `[brackets]` shows only in the
  choice; text before them shows in both; text after only in the output.
- **Ink runtime loop stops after a choice.** After `ChooseChoiceIndex(i)` call `Continue()` (or
  `ContinueMaximally()`) again; the chosen branch prints nothing until you do.
- **Yarn undeclared variables compile with only a warning** and start at 0, false or "", which
  hides typos. `<<declare>>` everything.
- **Yarn 3 syntax in a Yarn 2 project** (`<<once>>`, `<<detour>>`, `when:` node groups) fails
  with "requires version 3 or later". Check the `.yarnproject` language version.
- **Ink Unity integration 2.0** imports `.ink` as an `InkFile` asset; code that loaded the old
  generated `.json` `TextAsset` must switch to `new Story(inkFile.storyJson)`.
- **Dead ends** (a node with no next, choices or end) silently stall the conversation. The
  validation step catches them.
- **`eval()` on dialogue expressions** runs arbitrary code from data files and mods. Use a
  whitelisting evaluator (the runner's `evaluate`).

## References

- `references/ink-and-yarn.md`: read when writing or reviewing `.ink` or `.yarn` (side-by-side
  syntax, Ink weave features, Yarn 3 additions, runtime integration and localization).
- `references/runner.md`: read when building or fixing a custom runner (schema, sandboxed
  `evaluate`, `DialogueRunner`, localization lookup, `validate_graph`).

## Related skills

- `save-systems`: persist narrative variables and seen-flags.
- `godot-resources`, `unity-scriptableobjects`: store dialogue as engine data.
- `godot-ui-control`, `game-ui-ux`: text boxes, portraits and choice buttons.
- `visual-novel`, `rpg`: genres that compose this skill.

## Version notes

Last verified: 2026-11-11.

- Ink 1.2.1 (May 2026) with ink-unity-integration 2.0.0 (July 2026); `inklecate` exits with code
  1 on compile errors and defaults its output to `<name>.ink.json`
  (https://github.com/inkle/ink/releases, inklecate `CommandLineTool.cs`).
- Yarn Spinner 3.2.1 compiler (May 2026), Yarn Spinner for Unity 3.2.8 (August 2026), `ysc`
  3.2.2 with `compile`, `run`, `tag` and `extract`
  (https://github.com/YarnSpinnerTool/YarnSpinner-Console).
- Yarn Spinner engine status: Unity stable; Godot GDScript edition in Early Access (3.3 docs,
  Godot 4.6 or later, not yet recommended for shipping); Godot C# edition marked
  work-in-progress without official support; Unreal listed as a pre-release for UE 5.7 or later
  (https://yarnspinner.dev, https://github.com/YarnSpinnerTool/YarnSpinner-Godot-GDScript,
  https://github.com/YarnSpinnerTool/YarnSpinner-Godot).

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a dialogue system (branching, barks, conditions) is designed.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Inspect the project: existing `.ink`/`.yarn`/`.yarnproject` files, an installed
3. Choose the tool.
4. Define the node contract: a node yields a line (speaker plus line ID), a choice set, a
5. Keep variables outside the UI in one store the dialogue reads and writes, so cutscenes,
6. Author line IDs from day one; display text comes from a per-locale string table.
7. Apply costs on the transition (the choice), not on a node the player can revisit.
8. Validate before handing back:
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER write lore or lines that contradict approved canon.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a dialogue system spec with node types, conditions, localisation keys and test scripts.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every line has a localisation key
- [ ] Conditions and state changes are explicit
- [ ] Branches are testable end to end
- [ ] Display strings in the script instead of line IDs turn localization into a rewrite.
- [ ] A cost on a revisitable node (`gold - 50` on `bribe`) is paid again on every visit. Put it
- [ ] Ink `*` versus `+`. `*` choices vanish after one use, so a looping hub menu built from `*`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine-agnostic design guidance: the skill needs no engine API, plugin or CVar, so it applies unchanged to 5.7.4. Any Unreal API, plugin or CVar used to build it MUST come from a `ue-*` skill whose 5.7.4 row covers it. |
| 5.8.4 | Engine-agnostic design guidance: the skill needs no engine API, plugin or CVar, so it applies unchanged to 5.8.4. Any Unreal API, plugin or CVar used to build it MUST come from a `ue-*` skill whose 5.8.4 row covers it. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- gamedev-skills/awesome-gamedev-agent-skills `dialogue-systems` (Apache-2.0, Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors), https://github.com/gamedev-skills/awesome-gamedev-agent-skills - licence and NOTICE: `docs/third-party-licenses/LICENSE-awesome-gamedev-agent-skills-Apache-2.0.txt`, `docs/third-party-licenses/NOTICE-awesome-gamedev-agent-skills.txt`.
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- https://github.com/inkle/ink/releases
- https://github.com/YarnSpinnerTool/YarnSpinner-Console
- https://yarnspinner.dev
- https://github.com/YarnSpinnerTool/YarnSpinner-Godot-GDScript
- https://github.com/YarnSpinnerTool/YarnSpinner-Godot
<!-- skill-contract:end -->

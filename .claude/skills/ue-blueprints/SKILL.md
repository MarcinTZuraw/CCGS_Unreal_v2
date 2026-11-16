---
name: ue-blueprints
description: "Unreal Engine 5 (UE 5.8) Blueprint visual scripting: Blueprint Classes vs the Level Blueprint, Event Graph, and Cast, Interfaces and Event Dispatchers. Use for BP graphs, how one Blueprint calls another, \"cast failed\", slow Event Tick or Blueprint compile errors. Not for C++ (`unreal-cpp-gameplay`), input assets (`unreal-enhanced-input`) or AI trees"
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, gameplay-programmer]
source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills
license: Apache-2.0
copyright: "Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors"
upstream-name: unreal-blueprints
engine-pin: "Unreal Engine 5.8"
---

> **Źródło / Source:** adapted from `unreal-blueprints` in https://github.com/gamedev-skills/awesome-gamedev-agent-skills (v2.0.0) — **Apache-2.0**. Tekst licencji i NOTICE: `docs/third-party-licenses/`. Zmiany: nazwa `ue-blueprints`, frontmatter CCGS (`owners`, `source`, `license`), odwołania. Wiedza pinned do **UE 5.8** — w razie sprzeczności z `docs/engine-reference/unreal/` wygrywa referencja projektu.
> **Właściciele / owners:** ue-blueprint-specialist, gameplay-programmer

# Unreal Blueprints

Structure UE5 gameplay in Blueprints: put logic in the right graph, expose data cleanly, and
connect Blueprints without a web of hard references. Targets **UE 5.8**.

## When to use

- Authoring a Blueprint Class, wiring the Event Graph, using the Construction Script, adding
  variables, functions, macros or Event Dispatchers.
- Choosing how two Blueprints communicate, or untangling slow loads caused by casts.
- Diagnosing Blueprint compile errors and runtime "Accessed None" errors.

**When *not* to use:** hot loops, large data, or code that needs diffs and unit tests →
`ue-cpp-gameplay`. Input assets and bindings → `ue-enhanced-input`. AI decisions →
`ue-behavior-trees`.

## Workflow

1. **Read the project.** Check `EngineAssociation` in the `.uproject`, and whether a `Source/`
   folder exists (C++ base classes may already provide what the Blueprint needs). Blueprints are
   binary `.uasset` files: you cannot edit or grep them as text. Default: write the change as an
   exact node-by-node recipe the user applies, and verify it with the checks below. Escape
   hatches: Epic's `unreal-mcp` skill can create and edit graphs in a running editor, and UE 5.9
   adds Python and Editor Utility functions that edit Blueprints from scripts.
2. **Pick the container.** Reusable behavior goes in a Blueprint Class (Actor, Pawn, Character
   or Actor Component). The Level Blueprint is only for one-off level scripting, because
   nothing else can reach it.
3. **Construction Script for setup, BeginPlay for gameplay.** The Construction Script reruns
   whenever the actor is placed, moved or edited in the editor, so it must be repeatable and
   must not spawn gameplay actors or start timers.
4. **Prefer events to Tick.** Overlaps, timers (`Set Timer by Event`), Timelines and Event
   Dispatchers instead of polling every frame.
5. **Choose communication by coupling.** Default: an Interface call for "do this to whatever I
   hit" and an Event Dispatcher for "tell anyone who cares". Cast only to a class the caller
   already depends on, because the cast loads that class with the caller.
6. **Expose data deliberately.** Instance Editable for per-instance values, Expose on Spawn for
   values set by `Spawn Actor`, categories for anything designers touch. Getters with no side
   effects can be Pure.
7. **Check it (see Verify).**

## Patterns

### Event-driven door (no Tick)

```text
BeginPlay
  -> Bind Event to OnComponentBeginOverlap (TriggerBox)  [custom event OnEnterZone]

OnEnterZone (Other Actor)
  -> Does Object Implement Interface (BPI_CanOpenDoors)?
       True -> Play Timeline 'DoorOpen' -> Set Relative Rotation (Lerp 0..90 by Alpha)
```

### Interface call (decoupled)

```text
// BPI_Interactable: function Interact(Instigator: Actor)
// BP_Door, BP_Chest: Class Settings -> Implemented Interfaces -> BPI_Interactable
Player Use pressed -> Line Trace -> Hit Actor -> Interact (Message) [Target = Hit Actor]
// The Message node does nothing on actors that don't implement it, so no Cast is needed.
```

### Dispatcher broadcast (one to many)

```text
BP_Player: Event Dispatcher OnHealthChanged(NewHealth: float)
ApplyDamage -> Set Health -> Call OnHealthChanged(Health)
WBP_HUD Construct -> Get Player Pawn -> Cast To BP_Player -> Bind Event to OnHealthChanged
```

## Verify

Say which of these you ran; describing a graph is not a test.

1. **Compile every Blueprint headless:**
   `UnrealEditor-Cmd <Project>.uproject -run=CompileAllBlueprints -unattended -nullrhi`
   (`UnrealEditor-Cmd.exe` on Windows). Read the summary at the end of the log and every
   `Error` or `Warning` line that names your assets; don't rely on the exit code alone.
2. **Validate assets:** `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended`.
3. **Behavior:** if the project has functional tests or automation tests for this feature, run
   `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTest <Filter>;Quit" -unattended -nullrhi -ReportExportPath="<dir>"`
   and read the report. Otherwise ask the user to run PIE with a breakpoint (F9) on the node
   in question, and report whether it hit and the values in the Watch window. Print String on
   each branch is the quick fallback.
4. **Optional:** with Epic's `unreal-mcp` connected, compile the edited Blueprint and read its
   messages through the Blueprints toolset.

## Gotchas

- **Slow loads and huge memory from a small Blueprint:** chains of `Cast To` and hard object
  references pull whole asset trees in with it. Use the Reference Viewer (or Size Map) to see
  what loads, then switch to Interfaces, Dispatchers or soft references.
- **"Accessed None" at runtime:** a reference variable was never set, or the actor it pointed
  to was destroyed. Guard with `Is Valid` where the target can legitimately vanish.
- **Variable missing on the placed instance:** Instance Editable is off; for `Spawn Actor`
  pins also tick Expose on Spawn.
- **Construction Script side effects in the editor:** it runs on every edit, so spawned actors
  pile up and timers misbehave. Move gameplay init to BeginPlay.
- **Interface call does nothing:** the target does not implement it, or you called the
  non-Message version on the wrong type.
- **Dispatcher listener fires after it was destroyed or hidden:** unbind on EndPlay or Destruct.
- **Local variable picks up an unrelated default:** it shares a name with a member variable.
  5.8 refuses such names for new locals, but older Blueprints keep the collision until you
  rename one of them.
- **Blueprint Nativization is gone in UE5:** move hot logic to C++ instead.

## References

- Read `references/communication.md` when choosing between Cast, Interface and Event
  Dispatcher, or when wiring and unbinding a dispatcher and handling soft references.
- Epic docs: [Blueprints Visual Scripting](https://dev.epicgames.com/documentation/unreal-engine/overview-of-blueprints-visual-scripting-in-unreal-engine).

## Related skills

- `ue-cpp-gameplay`: C++ base classes for Blueprints and when to move logic to C++.
- `ue-enhanced-input`: input events that feed these graphs.
- `ue-behavior-trees`: AI decisions that Blueprints trigger.

## Version notes

Last verified: 2026-11-11.

- Current release: UE 5.8 (5.8.4 hotfix, October 2026); UE 5.9 is in Preview.
- 5.8: local variables can no longer reuse a member variable's name; existing collisions must
  be renamed by hand.
- 5.9 Preview: new Python and Editor Utility Blueprint functions create and edit Blueprints,
  graphs, nodes and variables from scripts, and the editor MCP gains a Blueprints toolset.
- Sources: [UE 5.8 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-release-notes),
  [UE 5.9 Preview release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes),
  [Epic unreal-mcp plugin](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin).

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Blueprint classes, graphs, interfaces or dispatchers are designed or edited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the project. Check `EngineAssociation` in the `.uproject`, and whether a `Source/`
3. Pick the container. Reusable behavior goes in a Blueprint Class (Actor, Pawn, Character
4. Construction Script for setup, BeginPlay for gameplay. The Construction Script reruns
5. Prefer events to Tick. Overlaps, timers (`Set Timer by Event`), Timelines and Event
6. Choose communication by coupling. Default: an Interface call for "do this to whatever I
7. Expose data deliberately. Instance Editable for per-instance values, Expose on Spawn for
8. Check it (see Verify).
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put heavy per-tick logic in Blueprint without measuring it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the compiled Blueprint (zero errors) and a test of the behaviour.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Communication uses interfaces or dispatchers instead of hard casts where possible
- [ ] Graphs are readable and commented
- [ ] Tick usage is justified
- [ ] Slow loads and huge memory from a small Blueprint: chains of `Cast To` and hard object
- [ ] "Accessed None" at runtime: a reference variable was never set, or the actor it pointed
- [ ] Variable missing on the placed instance: Instance Editable is off; for `Spawn Actor`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | No per-pin difference is recorded in this skill: NOT ASSESSED until checked. |
| 5.8.4 | Same: check before use. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: before using any engine identifier from this skill, run `python tools/ue_api_anchor_check.py --skill ue-blueprints` against the active pin; a missing identifier MUST NOT be used.
- Docs for one pin do not prove the other: open the Epic page with `?application_version=` set to the active pin.

### 8. Sources

- gamedev-skills/awesome-gamedev-agent-skills `unreal-blueprints` (Apache-2.0, Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors), https://github.com/gamedev-skills/awesome-gamedev-agent-skills - licence and NOTICE: `docs/third-party-licenses/LICENSE-awesome-gamedev-agent-skills-Apache-2.0.txt`, `docs/third-party-licenses/NOTICE-awesome-gamedev-agent-skills.txt`.
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- https://dev.epicgames.com/documentation/unreal-engine/overview-of-blueprints-visual-scripting-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
<!-- skill-contract:end -->

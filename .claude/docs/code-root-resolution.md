# Code Root Resolution

Shared procedure for any skill that reads, scans, counts or writes game source
files. **An unresolved code root means the check did not run.** This file gives
the resolution order.

`.claude/docs/directory-structure.md` is the authority for which directory holds
code. This file is the procedure for applying it.

## The roots

| `engine.name` | Code root | Note |
|---|---|---|
| Godot | `src/` | No constraint; Godot loads from `res://` anywhere under the project root |
| Unreal | `Source/<Module>/`, `Plugins/<Genre*>/Source/` | UnrealBuildTool builds only modules under `Source/` and under a plugin's `Source/` (genre GameFeature plugins of the AAA template: `Plugins/GameFeatures/Genre*/Source/`). Configuration lives in `Config/`, assets in `Content/` (and `Plugins/<Genre*>/Content/`); neither holds code. The authority is the Unreal row of `directory-structure.md`. |

In the Godot edition the code root is `src/`.

In the Unreal edition the code roots are `Source/<Module>/` plus every
`Plugins/<Plugin>/Source/` of a code plugin. A scan globs all of them; a write
goes to the module that owns the system (genre code to its `Genre*` plugin,
shared code to the core module). Note: `resolve_code_root()` in
`.claude/hooks/yaml-helper.sh` currently maps only `godot`; for `engine.name`
unreal it returns unresolved, so a hook reports NOT ASSESSED rather than a
false pass. Extending the hook is a separate change.

## Resolution order

1. `engine.name` from `project.local.yaml`, then `project.yaml`.
2. The legacy mirror: an `Engine:` line in
   `.claude/docs/technical-preferences.md`. A value of `[TO BE CONFIGURED]`
   does not count.
3. Derivation from the tree, but **only when it is unambiguous**. `src/` present
   means that is the root. Compare the name exactly as the directory listing
   spells it.
4. Otherwise: **unresolved.**

The hooks already implement exactly this as `resolve_code_root()` in
`.claude/hooks/yaml-helper.sh`. Skills must match its semantics so that a hook
and a skill never disagree about where the code lives.

## Unresolved does not default to `src/`

This is the rule the whole file exists for, and it is obligation 2 of
`.claude/rules/skill-authoring.md`: an absent value may not default to the
permissive one.

**For a read or scan:** report `NOT ASSESSED — code root unresolved` and say
which check did not run. Never report zero hits.

A scan anchored to a root the project does not use matches nothing, and
**nothing is indistinguishable from a clean result.** A localization check finds
no hardcoded strings; a security scan finds no secrets; a content audit counts
no implemented content; a stage detector counts no source files and calls a
finished project greenfield. Every one of those reads as a pass. This has been
found repeatedly across skills and hooks, which is why the resolution lives in
one place now.

**For a write:** do not write. Report the unresolved root and stop.

Writing game code to the wrong root is worse than a false pass, because it
produces a project whose layout the hooks and skills do not expect. Resolving the engine in order to pick a specialist agent is **not** the
same as resolving the code root — a skill can do the first correctly and still
write to the wrong directory.

## Applying it

Where a skill says `src/`, read it as *the code root* and substitute the table
above. Where a skill greps, glob the resolved root. Where a skill writes,
write under the resolved root (`src/<system>/` in the Godot edition).

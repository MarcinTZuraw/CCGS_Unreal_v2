---
name: ue-editor-sandboxes
description: "UE 5.8 editor: Sandboxes (plugin SandboxedEditing) for isolated experiments, plus new gizmo system, Shortcut Manager, Details favorites; 5.7 User Asset Tags (Ctrl+T). MUST use when editor sandboxes are used to try changes safely."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, level-designer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** tools-programmer, level-designer, devops-engineer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Editor Sandboxes and 5.8 editor workflow features

Sandboxes provide an isolated workspace: open a sandbox, edit freely, then persist only what you want, or export/import a sandbox to share with a teammate - without side branches or WIP folders.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | User Asset Tags, Home Screen, orthographic clipping; no Sandboxes. |
| UE 5.8.4 | Sandboxes (plugin off by default), Editor Gizmo System, Shortcut Manager, Details Panel Favorites. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `SandboxedEditing` | Sandboxes | 5.8.4 | 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Risky level or asset experiments on 5.8.
- Organising assets with tags (5.7+).

## When not to use

Replacing git branches/locks - sandboxes do not replace revision control.

## Workflow

1. 5.8: enable Sandboxes; create, switch and browse sandboxes in the dedicated browser; persist selected changes back.
2. Persisting into the project is a normal content write: lock paths and ask first.
3. 5.7+: tag assets with User Asset Tags (Ctrl+T / Manage Tags).

## Verify

- After persisting, `git status` shows only the intended files.

## Gotchas

- Sandboxes are 5.8-only - `NOT ASSESSED` on 5.7.4.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.8 release notes - Sandboxes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#sandboxes)
- [UE 5.7 release notes - User Asset Tags](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#userassettags)

## Related skills

- `ue-source-control`
- `ue-unreal-mcp`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when editor sandboxes are used to try changes safely. Do NOT use it for: Replacing git branches/locks - sandboxes do not replace revision control.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.8: enable Sandboxes; create, switch and browse sandboxes in the dedicated browser; persist selected changes back.
3. Persisting into the project is a normal content write: lock paths and ask first.
4. 5.7+: tag assets with User Asset Tags (Ctrl+T / Manage Tags).
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat sandbox changes as committed work.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the sandbox change list and the editor log lines for the promote step.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Changes are reviewed before leaving the sandbox
- [ ] Feature status per pin is recorded
- [ ] Discarded changes are not left behind
- [ ] After persisting, `git status` shows only the intended files.
- [ ] Sandboxes are 5.8-only - `NOT ASSESSED` on 5.7.4.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | User Asset Tags, Home Screen, orthographic clipping; no Sandboxes. |
| 5.8.4 | Sandboxes (plugin off by default), Editor Gizmo System, Shortcut Manager, Details Panel Favorites. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `SandboxedEditing` (Sandboxes): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#sandboxes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#userassettags
<!-- skill-contract:end -->

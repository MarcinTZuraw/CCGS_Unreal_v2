---
name: ue-editor-sandboxes
description: "UE 5.8 editor: Sandboxes (plugin SandboxedEditing) for isolated experiments, plus new gizmo system, Shortcut Manager, Details favorites; 5.7 User Asset Tags (Ctrl+T). How they fit CCGS locks."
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

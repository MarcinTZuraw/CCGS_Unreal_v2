---
name: ue-ai-assistant
description: "Epic AI Assistant panel in the editor (5.7 Experimental; plugin AIAssistant): questions, step-by-step guidance, code examples, chat history. Policy for using it alongside CCGS agents."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-director, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-director, tools-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# In-editor AI Assistant (Epic)

Epic's AI Assistant is a slide-out editor panel powered by the same AI used in UEFN and the Developer Community; it answers questions, generates code examples and gives step-by-step guidance with chat history.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental. |
| UE 5.8.4 | Plugin present (AIAssistant, off by default); no separate 5.8 note found. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `AIAssistant` | AI Assistant | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Deciding whether team members may use it; reconciling its advice with CCGS rules.

## When not to use

Agent automation of the editor -> `ue-unreal-mcp` (5.8).

## Workflow

1. Treat its answers like any unverified source: check against versioned Epic docs before acting.
2. Do not paste secrets or unreleased proprietary content into it; record the decision in an ADR if the team adopts it.
3. Enabling it edits the .uproject (lock + ask).

## Verify

- Not applicable - advisory tool; report `NOT ASSESSED` for its output quality.

## Gotchas

- Experimental; requires an Epic account/online service (owner's decision).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - AI Assistant](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#aiassistant(experimental))

## Related skills

- `ue-unreal-mcp`

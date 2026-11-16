---
name: ue-ai-assistant
description: "Epic AI Assistant panel in the editor (5.7 Experimental; plugin AIAssistant): questions, step-by-step guidance, code examples, chat history. MUST use when the in-editor AI Assistant is enabled, configured or used."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the in-editor AI Assistant is enabled, configured or used. Do NOT use it for: Agent automation of the editor -> `ue-unreal-mcp` (5.8).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Treat its answers like any unverified source: check against versioned Epic docs before acting.
3. Do not paste secrets or unreleased proprietary content into it; record the decision in an ADR if the team adopts it.
4. Enabling it edits the .uproject (lock + ask).
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat Assistant answers as verified facts; verify against Epic docs or engine source.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the logged assistant prompts and answers saved under production/ plus `python tools/ue_api_anchor_check.py --skill ue-ai-assistant` exit 0 with no missing identifiers on the active pin for every identifier it suggested.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Answers used in code are checked against engine source
- [ ] The feature status on the active pin is recorded
- [ ] No project secrets are pasted into prompts
- [ ] Not applicable - advisory tool; report `NOT ASSESSED` for its output quality.
- [ ] Experimental; requires an Epic account/online service (owner's decision).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental. |
| 5.8.4 | Plugin present (AIAssistant, off by default); no separate 5.8 note found. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `AIAssistant` (AI Assistant): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#aiassistant(experimental)
<!-- skill-contract:end -->

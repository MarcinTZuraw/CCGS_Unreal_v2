---
name: ue-designops-moderation
description: "MUST use when standing community moderation rules (action, evidence, appeal) must be proven with a CCGS_DESIGNOPS MOD line. Do not moderate a live channel and do not write crisis comms."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [community-manager, producer, writer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Standing community moderation rules and appeal path. Complements `ue-designops-crisis-comms` (incidents), `ue-designops-feedback-triage` (player reports that are not rule breaks), and `bug-triage` (product defects).

# Community moderation rules

This skill checks one existing moderation ruleset: what is forbidden, what action follows, what evidence is required, and whether an appeal path is written when the action can exclude a player. It does not moderate a live channel and it does not invent a legal policy.

Each rule needs a name or number already in the source, a trigger, an action, and an evidence note. Actions that remove access (ban, mute, or trade lock — only as the document names them) also need a written appeal or review path, or a written statement that no appeal exists. Do not invent an appeal. Do not apply a rule to a person in this pass.

Proof line:

`CCGS_DESIGNOPS MOD pin=<5.7.4|5.8.4> ruleset=<name> rules=<int> complete=<int> appeal_gaps=<int>`

FAIL if the line is missing, `rules` is 0, `complete` is less than `rules`, or `appeal_gaps` is greater than 0 for exclusion actions.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Written moderation ruleset | available (process) | available (process) |
| Live moderation action from this skill | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when standing community moderation rules must emit `CCGS_DESIGNOPS MOD`. Do NOT use it for: crisis communication (`ue-designops-crisis-comms`), player-feedback routing (`ue-designops-feedback-triage`), or product bug triage (`bug-triage`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing ruleset document and its name.
3. List each rule with trigger, action, and evidence already written. Do not add a rule.
4. For each exclusion action already named, record the appeal or review path, or a written 'no appeal' statement. Count missing paths as `appeal_gaps`. Do not apply a rule to a person.
5. Capture `CCGS_DESIGNOPS MOD`. FAIL if `rules` is 0, any rule is incomplete, or an exclusion action has an appeal gap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER moderate, ban, mute, or message a person from this skill.
- NEVER invent a rule, an action, or an appeal path.
- NEVER treat a crisis holding message or a bug report as a moderation rule.

### 4. Definition of Done (evidence required)

- Required evidence: the ruleset path, the rule table (trigger, action, evidence, appeal state), counts, and a `CCGS_DESIGNOPS MOD pin=... ruleset=... rules=... complete=... appeal_gaps=...` line.
- FAIL if the line is missing, `rules` is 0, a rule is missing trigger/action/evidence, an exclusion action has no appeal or no-appeal statement, a rule was invented, or a live action was taken.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every rule has a trigger, an action and an evidence note from the source
- [ ] Exclusion actions have a written appeal path or a written no-appeal statement
- [ ] No live moderation action was taken
- [ ] No rule was invented
- [ ] `CCGS_DESIGNOPS MOD` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Process check only. No live channel was acted on in this staging pass. |
| 5.8.4 | Same process check on 5.8.4. No live channel was acted on in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A community 'vibe' note is not a rule until it has a trigger and an action.
- 5.8.4: Same as 5.7.4.
- Both pins: Feedback that is not a rule break goes to `ue-designops-feedback-triage`. Incidents go to `ue-designops-crisis-comms`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Moderation ruleset as indicated in the task.

<!-- skill-contract:end -->

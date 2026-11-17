---
name: ue-designops-social-calendar
description: "MUST use when a player-facing social or community post calendar must be proven with a CCGS_DESIGNOPS SOCIAL line. Do not invent content-drop dates or publish posts."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [community-manager, live-ops-designer, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Social and community post calendar (channel, date, source fact). Complements `ue-designops-season-cadence` (content drops), `patch-notes` (the notes a post may translate), and `ue-designops-crisis-comms` (incident messages).

# Social and community post calendar

This skill checks one existing calendar of player-facing posts or community updates. It is not a season drop calendar and it does not publish.

Each slot needs a date, a channel already named in the source, a topic or hook already sourced (patch note, event GDD, or other existing document), and a state (draft / approved / scheduled / sent — only as written). A post without a source fact is a gap. Do not invent a feature announcement or a date.

If a slot repeats a content drop, cite the season calendar slot; do not move the drop. This skill never sends or schedules a post on an external channel.

Proof line:

`CCGS_DESIGNOPS SOCIAL pin=<5.7.4|5.8.4> window=<name> posts=<int> dated=<int> sourced=<int>`

FAIL if the line is missing, `posts` is 0, `dated` is less than `posts`, or `sourced` is less than `posts`.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Social/community calendar document | available (process) | available (process) |
| External publish or schedule from this skill | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a player-facing social or community post calendar must emit `CCGS_DESIGNOPS SOCIAL`. Do NOT use it for: content-drop calendars (`ue-designops-season-cadence`), crisis holding messages (`ue-designops-crisis-comms`), or writing the patch notes themselves (`patch-notes`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing social or community calendar and the window name.
3. List each post slot with date, channel, source fact, and written state. Do not add a slot, and do not invent a feature to announce.
4. Count `sourced` only when the hook cites an existing document (for example patch notes or an event GDD). Do not publish or schedule externally.
5. Capture `CCGS_DESIGNOPS SOCIAL`. FAIL if `posts` is 0, or if any post is undated or unsourced.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER publish, schedule, or send a post on an external channel from this skill.
- NEVER invent a date, a channel, or a feature announcement.
- NEVER move or rewrite a content-drop date from the season calendar.

### 4. Definition of Done (evidence required)

- Required evidence: the calendar path, the post table (date, channel, source, state), the counts, and a `CCGS_DESIGNOPS SOCIAL pin=... window=... posts=... dated=... sourced=...` line.
- FAIL if the line is missing, `posts` is 0, a post is undated or unsourced, a post was published, or a slot was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every post has a date and a named channel from the source
- [ ] Every post cites an existing fact document
- [ ] No post was published or scheduled externally
- [ ] Season drop dates were not rewritten
- [ ] `CCGS_DESIGNOPS SOCIAL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Process check only. No social-network API is required or permitted. No post was sent in this staging pass. |
| 5.8.4 | Same process check on 5.8.4. No post was sent in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A season drop date is not automatically a social post. It needs its own sourced slot.
- 5.8.4: Same as 5.7.4.
- Both pins: Crisis holding messages stay in `ue-designops-crisis-comms`. Patch-note text stays in `patch-notes`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Social or community calendar as indicated in the task.

<!-- skill-contract:end -->

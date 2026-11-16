---
name: gap-fill
description: "Find missing data at every hierarchy level (project, department, agent workspace, tasks) and log. MUST use when missing data must be found and logged at every hierarchy level."
owners: [producer]
argument-hint: "[scope: project | department:<lead> | agent:<name>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/team.py *), Bash(python tools/locks.py *), Bash(python3 tools/team.py *), Bash(python3 tools/locks.py *), Bash(py tools/team.py *), Bash(py tools/locks.py *), Bash(python tools/toolchain.py *), Bash(python3 tools/toolchain.py *), Bash(py tools/toolchain.py *)
model: sonnet
---

# Gap Fill

Requirement fulfilled: **7 (fill in missing data on every level)** and 6 (project correctness).

## Steps

1. **Scan by level** (scope argument narrows it). Record each finding as FOUND / MISSING:
   - **Directors:** `design/gdd/game-concept.md`, pillars, `docs/architecture/` ADRs, `docs/engine-reference/unreal/VERSION.md`, `project.yaml` engine/version, `production/milestones`.
   - **Leads:** per department owned paths from `production/team/hierarchy.json` (`owns`) — empty or absent directories, stories without acceptance criteria, GDDs missing required sections, no test plan (`qa-lead`), no art bible (`art-director`), no audio palette (`audio-director`).
   - **Specialists:** agents whose workspace has no README/notes, whose `owns` is empty, with no journal entry in 3+ days while holding locks or open tasks.
   - **Team system:** agents in `.claude/agents/` without `production/team/<name>/`; hierarchy entries marked `inferred`; expired or foreign-owned locks; handoffs open > 2 days.
   - **Toolchain:** `python tools/toolchain.py report` - an unassigned or login-pending category that an agent needs (`tools` in hierarchy.json) is a project-level gap owned by `producer`; fill it only by asking the producer (`/toolchain-setup`), never by picking a program yourself (`.claude/rules/toolchain-protocol.md`).
   Use `/project-stage-detect` and `.claude/scripts/artifact-check.sh` output as inputs when available (read-only).
2. **Log each gap** (skip duplicates; `gap list` first): `python tools/team.py gap add --level <director|lead|specialist|team> --owner <agent that must supply it> --by ME --title "<what is missing>" --need "<exact input required>"`.
   The owner is the agent whose `owns` covers the missing artifact, else that agent's reports-to. Owner gets an inbox message.
3. **Fill what is fillable from sources**: derive from existing project files only (cite the path). Anything that needs a human or design decision stays open and goes to the user as a question — never fabricate. In Unreal projects a gap in `Content/` is filled by pointing to an existing asset, not by creating one.
4. **Close**: `python tools/team.py gap set <id> filled --source user` or `--source <existing-path>` (and write that source in the gap file) or `wontfill` with a reason. A proposal (`gap propose`) does not fill the gap. Closing without `--source` is refused.
5. **Report:** table of gaps by level (new / still open / filled), owners, and the 3 most blocking.

## Rules
- A scan that could not read an input reports `NOT ASSESSED — <input>`; it is not "no gap".
- Journal the run: `python tools/team.py journal ME "gap-fill: <n> new, <m> filled" --kind gap`.

## Result
`COMPLETE` when every gap is filled or escalated, `BLOCKED` when a gap needs a human decision.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/peer-review new <subject>` to have the filled gaps reviewed.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when missing data must be found and logged at every hierarchy level.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Scan by level (scope argument narrows it). Record each finding as FOUND / MISSING:
3. Log each gap (skip duplicates; `gap list` first): `python tools/team.py gap add --level <director|lead|specialist|team> --owner <agent that must ...
4. Fill what is fillable from sources: derive from existing project files only (cite the path). Anything that needs a human or design decision stays ...
5. Close: `python tools/team.py gap set <id> filled --source user` or `--source <existing-path>` (and write that source in the gap file) or `wontfill` ...
6. Report: table of gaps by level (new / still open / filled), owners, and the 3 most blocking.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER fill a gap with a guess; log it, assign it, and track it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the gap log with each gap, level, owner, question and status, plus tools/ask.py records.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each gap has exactly one owner and a due date
- [ ] Questions are specific enough to answer
- [ ] Closed gaps link to the answer source

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine-agnostic process; applies unchanged. |
| 5.8.4 | Engine-agnostic process; applies unchanged. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->

---
name: gap-fill
description: "Find missing data at every hierarchy level (project, department, agent workspace, tasks) and log, assign and track each gap with an owner — never invent the missing facts."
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

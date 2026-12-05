---
name: lore-guard
description: "Repeatable lore guard (LORE_GUARD). Use when writing, editing, or checking the game's lore, story, dialogue, or any file under design/narrative. The canon is design/narrative/canon.md. A sentence without a source is not lore."
license: MIT
compatibility: Claude Code project skill. The guard script needs Python 3. Narrative agents without Bash follow the same steps by reading PROJECT_TRUTH.md.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/lore-guard/scripts/guard.py)
  - Bash(python3 .claude/skills/lore-guard/scripts/guard.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
metadata:
  package: LORE_GUARD
owners: [narrative-director, writer, world-builder]
source: CCGS_Unreal_v2
---

# LORE_GUARD

Lore-guard package. It contains no text from any game. It stops an agent from adding lore without a source.

## Procedure

1. Read `PROJECT_TRUTH.md` and the game canon `design/narrative/canon.md` (it is created from the template `.claude/docs/templates/narrative-canon.md`; approved entries only, each with a source). Approved lore text is only there. Run `python tools/team.py truth check` when you have Bash. Do not add a sentence that is not in those two files. A missing canon file means the game has no approved lore yet: log a gap.
2. Before you write a lore file or anything under `design/narrative/`, run `scripts/guard.py --path <file> --source user` or `--source <existing-file>`. With no source the script exits 1 and the file stays unwritten. Without Bash apply the same rule by hand. Sentence criterion: [references/guard.md](references/guard.md).
3. A proposal (`gap propose`) is not lore and does not close a gap.
4. A C++ agent does not edit `design/narrative/`. A narrative agent does not invent factions, history, or geography either.
5. Report a missing fact as a gap to `narrative-director`. Direction enters it in `PROJECT_TRUTH.md` only with a source.

## What this package does not do

It does not write dialogue, a name, history, or a world description. It does not approve canon.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when project lore, story, dialogue or files under the lore folders are written, edited or checked.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Follow step 1 of the procedure above exactly as written
3. Before you write a lore file or anything under `design/narrative/`, run `scripts/guard.py --path <file> --source user` or `--source ...
4. A proposal (`gap propose`) is not lore and does not close a gap.
5. A C++ agent does not edit `design/narrative/`. A narrative agent does not invent factions, history, or geography either.
6. Report a missing fact as a gap to `narrative-director`. Direction enters it in `PROJECT_TRUTH.md` only with a source.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent or alter canon; NEVER approve PROJECT_TRUTH.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: a lore check report citing the approved canon lines for each claim.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every lore claim cites approved canon
- [ ] Contradictions are reported, not resolved
- [ ] New lore requests go to the owner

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
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->

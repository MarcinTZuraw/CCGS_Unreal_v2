---
name: safe-delete
description: "Safe "deletion" of files and directories — MOVES them into _DO_USUNIECIA/ in the project (with a manifest), instead of deleting. The Recycle Bin and permanent deletion are done only by the user. MUST use when files or folders must be removed from the project."
owners: [devops-engineer, producer]
argument-hint: "<path> [<path>...] [reason:<reason>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Bash(mkdir *), Bash(mv *), Bash(git mv *), Bash(git status *), Bash(python tools/locks.py *), Bash(python3 tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# Safe Delete

Replaces `rm`, `del`, `Remove-Item`, `rd`, `git clean` (blocked by `.claude/hooks/guard-paths.py` and the `deny` rules). **It never deletes.** It does not empty the Recycle Bin and does not touch locations in `.claude/security/protected-paths.txt` (if the list is not empty).

## Steps
1. **Validation.** Every path must: lie inside the project (after normalization, no `..`, no links that leave the project), exist, and not be `.git/`, `_DO_USUNIECIA/`, `.claude/`, or the project root. A violation → refuse and explain.
2. **Locks.** `python tools/locks.py status <path>`: if another agent holds it — do not touch it, write to the owner (`team.py msg`).
3. **Consent.** Show the list (path, size/file count, whether git tracks it) and ask: "May I move these to `_DO_USUNIECIA/<YYYY-MM-DD_HHMM>/`?". A skipped question is not an answer — wait.
4. **Move.** `mkdir -p _DO_USUNIECIA/<stamp>/<relative-directory>` then `mv` (or `git mv` for tracked files, so history stays readable). Keep the relative directory structure.
5. **Manifest.** Append to `_DO_USUNIECIA/<stamp>/MANIFEST.md`: date, agent, reason, list "old path → new path", how to undo (`mv` back).
6. **Report.** What was moved, where, how to undo. Remind: *permanent deletion of `_DO_USUNIECIA/` is done only by the user, by hand.*

## Rules
- Never delete the contents of `_DO_USUNIECIA/`. Never call commands from the deny list as a bypass (for example through `python -c "shutil.rmtree"`, `os.remove`, `find -delete`).
- Bundled/bulk requests (for example "clean the project") — refuse and ask for an explicit list of paths.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when files or folders must be removed from the project.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Validation. Every path must: lie inside the project (after normalization, no `..`, no links that leave the project), exist, and not be `.git/`, ...
3. Locks. `python tools/locks.py status <path>`: if another agent holds it — do not touch it, write to the owner (`team.py msg`).
4. Consent. Show the list (path, size/file count, whether git tracks it) and ask: "May I move these to `_DO_USUNIECIA/<YYYY-MM-DD_HHMM>/`?". ...
5. Move. `mkdir -p _DO_USUNIECIA/<stamp>/<relative-directory>` then `mv` (or `git mv` for tracked files, so history stays readable). ...
6. Manifest. Append to `_DO_USUNIECIA/<stamp>/MANIFEST.md`: date, agent, reason, list "old path → new path", how to undo (`mv` back).
7. Report. What was moved, where, how to undo. Remind: *permanent deletion of `_DO_USUNIECIA/` is done only by the user, by hand.*
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER delete permanently; move to _DO_USUNIECIA/ with a manifest.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the manifest entry and the moved paths.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every moved path is in the manifest
- [ ] References to moved files are checked
- [ ] Restoration is possible from the manifest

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

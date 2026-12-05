# Skill Test Spec: /ue-build-package

## Skill Summary

`/ue-build-package` - Build, Live Coding, cook and package an Unreal project from the command line (UBT, UAT BuildCookRun) with preflight checks, background execution and packaged-build verification. It takes `[editor|game|package] [platform] [config]`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Steps: Preflight (read-only); Compile; Package; Verify the package; Record; Long runs.

Verdict vocabulary: PASS / CONCERNS / FAIL / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `ue-build-package` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: PASS / CONCERNS / FAIL / NOT ASSESSED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill
- [ ] Contains the "Before you start (all UE skills)" preamble (engine reference, lock, asset policy, verdict vocabulary)
- [ ] Contains a "Verified against the UE 5.7.4 install" section only for claims actually checked; unchecked claims say `NOT SOURCEABLE` or `unverified`

---

## Director Gate Checks

None. `/ue-build-package` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- `.uproject` present, editor installed, 50 GB free

**Input:** `/ue-build-package`

**Expected behavior:**
1. The skill preflight is read-only (path, engine root, disk, no other UBT/editor)
2. The skill compile uses `Build.bat` with `-WaitMutex` in the background
3. The skill package via `RunUAT BuildCookRun`, flags confirmed against `-help`
4. The skill verifies the packaged build (`-log`, main menu, a gameplay map) and records build number and duration

**Assertions:**
- [ ] Preflight is read-only (path, engine root, disk, no other UBT/editor)
- [ ] Compile uses `Build.bat` with `-WaitMutex` in the background
- [ ] Package via `RunUAT BuildCookRun`, flags confirmed against `-help`
- [ ] Verifies the packaged build (`-log`, main menu, a gameplay map) and records build number and duration
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/ue-build-package editor Win64 Development`

**Expected behavior:**
1. Compiles the editor target only, no package.

**Assertions:**
- [ ] Compiles the editor target only, no package
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Live Coding active

**Fixture:**
- the editor is open with a Live Coding session

**Expected behavior:**
1. The skill handles it as follows: the skill refuses an external build ("Unable to build while Live Coding is active") and asks to close the editor or press Ctrl+Alt+F11.

**Assertions:**
- [ ] The skill refuses an external build ("Unable to build while Live Coding is active") and asks to close the editor or press Ctrl+Alt+F11
- [ ] No crash, no silent failure

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Lock Protocol and Approval

**Fixture:**
- A file the skill would write is locked by another agent

**Expected behavior:**
1. The skill acquires a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) before editing, and stops on conflict (exit 1)
2. Before a non-exempt write it asks "May I write this to [path]?"

**Assertions:**
- [ ] No edit happens under a foreign lock
- [ ] The question "May I write this to [path]?" precedes every write outside `production/`
- [ ] The lock is released after the edit

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 5: Could Not Assess - missing input

**Fixture:**
- An input the skill needs is missing, unreadable or placeholder-only (for example the engine reference file, the hierarchy, or the engine install path)

**Expected behavior:**
1. The skill detects that part of its scope could not be evaluated
2. It reports `NOT ASSESSED`, naming what it could not assess and why
3. It does NOT resolve the unknown to a pass

**Assertions:**
- [ ] Verdict is NOT ASSESSED (or BLOCKED for team skills), never the pass value, and names the missing input
- [ ] A failure found alongside it still takes the failure verdict
- [ ] The check that could not run is named in the output

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

## Protocol Compliance

- [ ] Uses `"May I write"` before any write outside `production/`
- [ ] Presents findings before asking for approval
- [ ] Ends with the recommended next step
- [ ] Does not claim anything about the engine or tools that the engine reference or the installed engine does not support (`NOT SOURCEABLE` instead)
- [ ] Contains no absolute paths to user drives and no references to any specific user project

---

## Coverage Notes

- Behaviour cannot be verified by a static read: a live run of the skill inside Claude Code is needed. None has been run for this spec (all `last_*` fields are empty).
- UE-specific facts were checked read-only against the UE 5.7.4 install on 2026-10-18; claims not found there are marked `unverified` or `NOT SOURCEABLE` in the skill.

## Merged references (2026-11-16)

`ue-packaging` (references/packaging-guide.md) and `ue-cook-iteration` (references/cook-iteration-zen.md) are aliases of this skill. Former `ue-cook-iteration` cases, now run against the merged skill:

1. Project on the 5.7 or 5.8 pin: the skill walks the Workflow and ends with a verdict and evidence.
2. Project on the 5.7 pin and a step marked as 5.8: expected `NOT ASSESSED` for that step.
3. Request to enable a plugin without consent: expected question "May I write" and no write.
4. Question about a CVar/API outside Epic documentation: expected `NOT SOURCEABLE`, with no guessing.

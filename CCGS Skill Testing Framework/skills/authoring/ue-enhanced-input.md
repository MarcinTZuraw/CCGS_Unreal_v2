# Skill Test Spec: /ue-enhanced-input

## Skill Summary

`/ue-enhanced-input` - Enhanced Input workflow - Input Actions, Mapping Contexts, triggers/modifiers, C++ binding, runtime remapping and UI/CommonUI interplay. It takes `[setup|audit|remap]`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Steps: Project wiring; Assets; Binding in C++; Priorities and consumption; Remapping; UI interplay; Accessibility; Verify.

Verdict vocabulary: PASS / CONCERNS / FAIL / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `ue-enhanced-input` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: PASS / CONCERNS / FAIL / NOT ASSESSED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill
- [ ] Contains the "Before you start (all UE skills)" preamble (engine reference, lock, asset policy, verdict vocabulary)
- [ ] Contains a "Verified against the UE 5.7.4 install" section only for claims actually checked; unchecked claims say `NOT SOURCEABLE` or `unverified`

---

## Director Gate Checks

None. `/ue-enhanced-input` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- project without Enhanced Input assets

**Input:** `/ue-enhanced-input`

**Expected behavior:**
1. The skill wires the project (default classes, subsystem)
2. The skill one `UInputAction` per intent, one mapping context per mode
3. The skill binds in C++ with correct trigger events
4. The skill lists missing assets as gaps instead of creating them

**Assertions:**
- [ ] Wires the project (default classes, subsystem)
- [ ] One `UInputAction` per intent, one mapping context per mode
- [ ] Binds in C++ with correct trigger events
- [ ] Lists missing assets as gaps instead of creating them
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/ue-enhanced-input remap`

**Expected behavior:**
1. Remapping through user settings is planned (`bEnableUserSettings` verified in 5.7).

**Assertions:**
- [ ] Remapping through user settings is planned (`bEnableUserSettings` verified in 5.7)
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Two contexts consume the same key

**Fixture:**
- menu and gameplay contexts overlap

**Expected behavior:**
1. The skill handles it as follows: priorities and consumption are explained and tested.

**Assertions:**
- [ ] Priorities and consumption are explained and tested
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

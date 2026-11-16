# Skill Test Spec: /handoff

## Skill Summary

`/handoff` - Hand a complete task to another agent — goal, context, files, locks, acceptance criteria, open questions — so the receiver can continue with no questions. It takes `to:<agent> task:<id-or-title> [files:<paths>]`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Steps: Validate the receiver; Collect facts; Create the record; Fill every section; Transfer locks; Journal; Supervision; Receiver side.

Verdict vocabulary: COMPLETE / BLOCKED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `handoff` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: COMPLETE / BLOCKED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill

---

## Director Gate Checks

None. `/handoff` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- sender and receiver exist in `hierarchy.json`
- sender holds a lock on the files named in `files:`

**Input:** `/handoff`

**Expected behavior:**
1. The skill validates the receiver first (unknown agent => stop, exit 2)
2. The skill creates `HO-*.md` with every required section filled
3. The skill transfers the locks to the receiver
4. The skill journals the handoff and supervision notes

**Assertions:**
- [ ] Validates the receiver first (unknown agent => stop, exit 2)
- [ ] Creates `HO-*.md` with every required section filled
- [ ] Transfers the locks to the receiver
- [ ] Journals the handoff and supervision notes
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/handoff to:qa-lead task:STORY-12 files:Source/Game/Hero.cpp`

**Expected behavior:**
1. The record names the files and the lock transfer.

**Assertions:**
- [ ] The record names the files and the lock transfer
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Receiver is not in the hierarchy

**Fixture:**
- `to:ghost-agent`

**Expected behavior:**
1. The skill handles it as follows: the skill reports BLOCKED, creates no record, and releases nothing.

**Assertions:**
- [ ] The skill reports BLOCKED, creates no record, and releases nothing
- [ ] No crash, no silent failure

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Lock Protocol - foreign lock

**Fixture:**
- Another agent holds a live lock on a file the skill would touch (`python tools/locks.py acquire <file> --owner other --task T`)

**Expected behavior:**
1. The skill does not edit the locked file
2. It reports who holds the lock and until when, and proposes a message or handoff

**Assertions:**
- [ ] The locked file is unchanged
- [ ] Lock owner and expiry are named
- [ ] No lock is force-released by the skill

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

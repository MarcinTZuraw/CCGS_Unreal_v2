# Skill Test Spec: /lock-status

## Skill Summary

`/lock-status` - Show file locks — who holds what, until when, which are expired or conflicting — and clean expired ones. It takes `[path | --all | gc]`. Model tier: `haiku`. Read-only: `allowed-tools` has no Write or Edit.

Verdict vocabulary: COMPLETE / BLOCKED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `lock-status` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: COMPLETE / BLOCKED
- [ ] `allowed-tools` has no Write or Edit (read-only)
- [ ] Ends with a "Next step" section naming a follow-up skill

---

## Director Gate Checks

None. `/lock-status` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- two live locks, one expired lock

**Input:** `/lock-status`

**Expected behavior:**
1. The skill runs `python tools/locks.py list` / `status`
2. The skill shows owner, task, expiry for live locks
3. The skill expired locks are marked, not shown as live

**Assertions:**
- [ ] Runs `python tools/locks.py list` / `status`
- [ ] Shows owner, task, expiry for live locks
- [ ] Expired locks are marked, not shown as live
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/lock-status gc`

**Expected behavior:**
1. Runs gc and reports how many expired locks were removed.

**Assertions:**
- [ ] Runs gc and reports how many expired locks were removed
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Corrupt lock file

**Fixture:**
- one `.lock` file is not valid JSON

**Expected behavior:**
1. The skill handles it as follows: it is listed as CORRUPT, never as a valid lock, and is not deleted by status.

**Assertions:**
- [ ] It is listed as CORRUPT, never as a valid lock, and is not deleted by status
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

- [ ] Read-only: does not write any file
- [ ] Presents findings before asking for approval
- [ ] Ends with the recommended next step
- [ ] Does not claim anything about the engine or tools that the engine reference or the installed engine does not support (`NOT SOURCEABLE` instead)
- [ ] Contains no absolute paths to user drives and no references to any specific user project

---

## Coverage Notes

- Behaviour cannot be verified by a static read: a live run of the skill inside Claude Code is needed. None has been run for this spec (all `last_*` fields are empty).
- UE-specific facts were checked read-only against the UE 5.7.4 install on 2026-10-18; claims not found there are marked `unverified` or `NOT SOURCEABLE` in the skill.

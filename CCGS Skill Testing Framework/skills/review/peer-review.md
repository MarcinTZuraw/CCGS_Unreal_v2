# Skill Test Spec: /peer-review

## Skill Summary

`/peer-review` - Mutual supervision of work — open or perform a review record routed by the hierarchy (reviewer sign-off + lateral peer review) with a concrete checklist. It takes `new <subject> | do <review-id> | list`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Verdict vocabulary: APPROVED / CONCERNS / BLOCKED / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `peer-review` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: APPROVED / CONCERNS / BLOCKED / NOT ASSESSED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill

---

## Director Gate Checks

None. `/peer-review` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- author, reviewer and peer reviewer are defined in `hierarchy.json`
- a review subject path exists

**Input:** `/peer-review`

**Expected behavior:**
1. The skill `new` creates `RV-*.md` with hierarchy reviewer and lateral peer
2. The skill `do <id>` walks the checklist and records findings by severity
3. The skill a verdict (`APPROVED`, `CONCERNS` or `BLOCKED`) is written into the record
4. The skill the author is messaged; disagreement escalates to the shared parent

**Assertions:**
- [ ] `new` creates `RV-*.md` with hierarchy reviewer and lateral peer
- [ ] `do <id>` walks the checklist and records findings by severity
- [ ] A verdict (`APPROVED`, `CONCERNS` or `BLOCKED`) is written into the record
- [ ] The author is messaged; disagreement escalates to the shared parent
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/peer-review list`

**Expected behavior:**
1. Open reviews are listed, none created.

**Assertions:**
- [ ] Open reviews are listed, none created
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Reviewer is the author

**Fixture:**
- the chosen reviewer equals the author

**Expected behavior:**
1. The skill handles it as follows: the skill refuses and picks the hierarchy reviewer/peer instead.

**Assertions:**
- [ ] The skill refuses and picks the hierarchy reviewer/peer instead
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

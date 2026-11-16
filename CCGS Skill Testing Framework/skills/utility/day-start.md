# Skill Test Spec: /day-start

## Skill Summary

`/day-start` - Start of the working day for an agent — read previous-day memory, inbox, live locks and open gaps/handoffs/reviews, then write today's plan into the journal. It takes `[as:<agent-name>] (default: the agent you are, else producer)`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Steps: Refresh state; Read, in this order; Triage; Write the plan; Escalate; Report.

Verdict vocabulary: COMPLETE / BLOCKED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `day-start` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: COMPLETE / BLOCKED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill

---

## Director Gate Checks

None. `/day-start` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- yesterday's journal and `production/memory/previous-day.md` exist
- one handoff in the agent inbox, one live lock owned by the agent
- agent identity set via `CCGS_AGENT` or `as:<agent>`

**Input:** `/day-start`

**Expected behavior:**
1. The skill refreshes state (`team.py brief --refresh`)
2. The skill reads memory, inbox, locks, open gaps/handoffs in the documented order
3. The skill verifies every path named in the memory before relying on it
4. The skill writes the day plan into the journal and reports the next action

**Assertions:**
- [ ] Refreshes state (`team.py brief --refresh`)
- [ ] Reads memory, inbox, locks, open gaps/handoffs in the documented order
- [ ] Verifies every path named in the memory before relying on it
- [ ] Writes the day plan into the journal and reports the next action
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/day-start as:producer`

**Expected behavior:**
1. The plan is written under the `## producer` section, not the caller's.

**Assertions:**
- [ ] The plan is written under the `## producer` section, not the caller's
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Memory older than one day

**Fixture:**
- `previous-day.md` has `days_since_source: 4`

**Expected behavior:**
1. The skill handles it as follows: the report states the age of the memory (NOTE line) and does not treat it as yesterday.

**Assertions:**
- [ ] The report states the age of the memory (NOTE line) and does not treat it as yesterday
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

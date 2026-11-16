# Skill Test Spec: /ue-insights-profile

## Skill Summary

`/ue-insights-profile` - Profile an Unreal build with stat commands and Unreal Insights traces - capture, analyse CPU/GPU/memory/loading, compare with budgets, produce ranked fixes. It takes `[system | full] [cpu|gpu|memory|loading|net]`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Steps: Target; Quick triage in-game; Capture a trace; Analyse in Unreal Insights; Rank the findings; Report.

Verdict vocabulary: PASS / CONCERNS / FAIL / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `ue-insights-profile` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: PASS / CONCERNS / FAIL / NOT ASSESSED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill
- [ ] Contains the "Before you start (all UE skills)" preamble (engine reference, lock, asset policy, verdict vocabulary)
- [ ] Contains a "Verified against the UE 5.7.4 install" section only for claims actually checked; unchecked claims say `NOT SOURCEABLE` or `unverified`

---

## Director Gate Checks

None. `/ue-insights-profile` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- a packaged or editor build with a frame-time complaint

**Input:** `/ue-insights-profile`

**Expected behavior:**
1. The skill quick triage in-game first (`stat unit`, `stat fps`)
2. The skill captures a trace with explicit channels and file path
3. The skill ranks findings by cost
4. The skill report with HIGH/MEDIUM/LOW severity and a next profiling step

**Assertions:**
- [ ] Quick triage in-game first (`stat unit`, `stat fps`)
- [ ] Captures a trace with explicit channels and file path
- [ ] Ranks findings by cost
- [ ] Report with HIGH/MEDIUM/LOW severity and a next profiling step
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/ue-insights-profile full memory`

**Expected behavior:**
1. Memory channels are added to the trace.

**Assertions:**
- [ ] Memory channels are added to the trace
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Trace channel name unverified

**Fixture:**
- `loadtime` is requested

**Expected behavior:**
1. The skill handles it as follows: the skill states the channel is unverified in the installed binary and verifies it first.

**Assertions:**
- [ ] The skill states the channel is unverified in the installed binary and verifies it first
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

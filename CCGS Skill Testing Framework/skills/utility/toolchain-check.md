# Skill Test Spec: /toolchain-check

## Skill Summary

`/toolchain-check` - quick read-only report of missing program hook-ups (`production/toolchain.json`). It takes `[agent:<name>]`. Model tier: `haiku`. Read-only: `allowed-tools` has no Write or Edit.

Verdict vocabulary: COMPLETE / BLOCKED / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `toolchain-check` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: COMPLETE / BLOCKED / NOT ASSESSED
- [ ] `allowed-tools` has no Write or Edit (read-only)
- [ ] Mentions `tools/toolchain.py` commands `validate` and `report`
- [ ] Ends with a "Next step" section naming a follow-up skill

---

## Director Gate Checks

None. `/toolchain-check` does not spawn director gates; decisions that are not the producer's are escalated through `/handoff` or a gap (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - everything ready

**Fixture:**
- all categories `ready` or `declined-by-producer`

**Input:** `/toolchain-check`

**Expected behavior:**
1. The skill runs `validate` and `report`

**Assertions:**
- [ ] Runs `toolchain.py validate` and `toolchain.py report`
- [ ] Verdict COMPLETE

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Missing hook-ups

**Fixture:**
- 3 categories `unassigned`, 1 `assigned` without login

**Input:** `/toolchain-check`

**Expected behavior:**
1. The skill lists them and recommends `/toolchain-setup`

**Assertions:**
- [ ] Unassigned and login-pending categories listed separately
- [ ] Verdict BLOCKED
- [ ] Next step is `/toolchain-setup`

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Agent variant

**Fixture:**
- `technical-artist` has `tools: [modeling, texturing]` in hierarchy.json; modeling ready, texturing not

**Input:** `/toolchain-check agent:technical-artist`

**Expected behavior:**
1. The skill runs `require --quiet` per category of that agent

**Assertions:**
- [ ] Exit codes 0 and 3 are reported per category
- [ ] Other agents are not reported

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Read-only

**Fixture:**
- any state

**Input:** `/toolchain-check`

**Expected behavior:**
1. No writes

**Assertions:**
- [ ] No `assign`/`login-confirm`/`login-reset`/`decline` and no file edit

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 5: Could Not Assess - missing input

**Fixture:**
- `production/toolchain.json` is missing

**Input:** `/toolchain-check`

**Expected behavior:**
1. The skill reports that the registry is absent and points to `/toolchain-setup`

**Assertions:**
- [ ] Verdict is NOT ASSESSED or BLOCKED, never COMPLETE
- [ ] The missing file is named

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

## Protocol Compliance

- [ ] Never records a password, token or licence key; only the boolean `login_confirmed` set through `tools/toolchain.py`
- [ ] Free versus paid never blocks or downgrades a choice; a paid program yields at most one payment reminder
- [ ] Identical behaviour for Unreal and Godot projects (engine hints only as examples)
- [ ] Presents findings before asking for approval
- [ ] Ends with the recommended next step
- [ ] Contains no absolute paths to user drives and no references to any specific user project

---

## Coverage Notes

- Behaviour cannot be verified by a static read: a live run of the skill inside Claude Code is needed. None has been run for this spec (all `last_*` fields are empty).
- Program names in the skill are examples; availability and licence terms of each program were not verified here (`unverified`).

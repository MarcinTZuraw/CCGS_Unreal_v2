# Skill Test Spec: /ue-cpp-conventions

## Skill Summary

`/ue-cpp-conventions` - Unreal C++ conventions audit and authoring guide - prefixes, UPROPERTY/GC rules, TObjectPtr, constructors vs BeginPlay, includes (IWYU), logging, asserts. Use before writing or reviewing UE C++. It takes `[file-or-directory] [review|write]`. Model tier: `sonnet`. Read-only: `allowed-tools` has no Write or Edit.

Steps: Scope; Reflection and GC (FAIL-level if violated); Lifecycle; Naming (Epic coding standard); Includes and build; Robustness; Replication/Blueprint hand-off; Build check (optional, needs the installed editor).

Verdict vocabulary: PASS / CONCERNS / FAIL / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `ue-cpp-conventions` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: PASS / CONCERNS / FAIL / NOT ASSESSED
- [ ] `allowed-tools` has no Write or Edit (read-only)
- [ ] Ends with a "Next step" section naming a follow-up skill
- [ ] Contains the "Before you start (all UE skills)" preamble (engine reference, lock, asset policy, verdict vocabulary)

---

## Director Gate Checks

None. `/ue-cpp-conventions` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- a header with a raw `UObject*` member without `UPROPERTY`

**Input:** `/ue-cpp-conventions`

**Expected behavior:**
1. The skill flags the GC-unsafe member as FAIL-level
2. The skill checks lifecycle, Epic naming prefixes, include order and `generated.h` last
3. The skill reports per file with a verdict PASS/CONCERNS/FAIL
4. The skill offers the optional build check only when the editor is installed

**Assertions:**
- [ ] Flags the GC-unsafe member as FAIL-level
- [ ] Checks lifecycle, Epic naming prefixes, include order and `generated.h` last
- [ ] Reports per file with a verdict PASS/CONCERNS/FAIL
- [ ] Offers the optional build check only when the editor is installed
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/ue-cpp-conventions Source/Game review`

**Expected behavior:**
1. Read-only review of that directory.

**Assertions:**
- [ ] Read-only review of that directory
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - Reflected type renamed

**Fixture:**
- a `UCLASS` was renamed in the diff

**Expected behavior:**
1. The skill handles it as follows: the skill requires a Core Redirect entry in `DefaultEngine.ini`.

**Assertions:**
- [ ] The skill requires a Core Redirect entry in `DefaultEngine.ini`
- [ ] No crash, no silent failure

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Lock Protocol and Approval

**Fixture:**
- A file the skill would write is locked by another agent

**Expected behavior:**
1. The skill acquires a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) before editing, and stops on conflict (exit 1)
2. The skill is read-only: it reports the lock holder and ends without writing

**Assertions:**
- [ ] No edit happens under a foreign lock
- [ ] No file is written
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

- [ ] Read-only: does not write any file
- [ ] Presents findings before asking for approval
- [ ] Ends with the recommended next step
- [ ] Does not claim anything about the engine or tools that the engine reference or the installed engine does not support (`NOT SOURCEABLE` instead)
- [ ] Contains no absolute paths to user drives and no references to any specific user project

---

## Coverage Notes

- Behaviour cannot be verified by a static read: a live run of the skill inside Claude Code is needed. None has been run for this spec (all `last_*` fields are empty).
- UE-specific facts were checked read-only against the UE 5.7.4 install on 2026-10-18; claims not found there are marked `unverified` or `NOT SOURCEABLE` in the skill.

# Skill Test Spec: /ue-import-interchange

## Skill Summary

`/ue-import-interchange` - Inspect Interchange plans, or run the experimental static-only importer (`ue_fixture_import.run`) in an already authorized isolated fixture project; never on live assets. The skill marks itself RUNTIME UNVERIFIED with the full phase OPEN. Source of every assertion below: `.claude/skills/ue-import-interchange/SKILL.md` and `tools/UE_STATIC_FIXTURE_IMPORT.md`.

Verdict vocabulary: PASS / CONCERNS / FAIL / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`
- [ ] Frontmatter `name` equals `ue-import-interchange` and `description` is at most 250 characters
- [ ] States "RUNTIME UNVERIFIED" and "No automatic import after a plan"
- [ ] Separates the planner contract (`ue_import_manifest.py`) from the executor contract (`ue_fixture_import.run`)
- [ ] Points to `tools/UE_STATIC_FIXTURE_IMPORT.md` before any execution

---

## Director Gate Checks

None recorded in the skill. The skill states it is not an AAA or legal approver.

---

## Test Cases

### Case 1: Plan only

**Input:** `/ue-import-interchange` with an authorized isolated fixture and a static glTF.

**Assertions:**
- [ ] `run(..., execute=False)` is called first: zero Unreal calls, zero writes
- [ ] Exit 0 is reported as PREPARED, not as evidence of editor state or asset quality

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Unsupported input

**Fixture:** a skeletal mesh, an FBX, or a glTF with external resources.

**Assertions:**
- [ ] Rejected before any write; no fallback rig/ABP is generated

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Live project or missing authorization

**Fixture:** the active project is not the exact authorized fixture, or the marker / allowlist / ledger is missing.

**Assertions:**
- [ ] The skill stops; it never creates or migrates a project and never broadens allowed roots

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Failure during import

**Assertions:**
- [ ] On partial/exception/save/receipt failure the intent, recovery data and assets are kept and the skill stops
- [ ] No auto-delete, no retry, no clearing of a pending or stale lock

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 5: Could Not Assess - missing input

**Assertions:**
- [ ] A missing input (glTF bytes/hash, pipeline file SHA, inventory) gives NOT ASSESSED or a stop, never PASS

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

## Coverage Notes

- No live run of this skill has been recorded (all `last_*` fields are empty). The skill itself says an actual authorized fixture test in UE 5.7.4 on Windows is still required.
- This spec was added on 2026-11-16 during the merge of the two CCGS lines, because the skill existed on disk without a catalog entry.

# Agent Test Spec: wugiel

## Agent Summary
- **Domain**: Independent logical play. Scenario control, defect report, exactly four repair proposals, delivery to the project directorate.
- **Does NOT own**: C++ or Blueprint edits, narrative text, audio, `PROJECT_TRUTH.md`, filling a gap by invention, a reporting line to programmers or to `qa-lead`.
- **Category**: qa
- **Gate IDs**: None. A failed `truth check` stops the run. The agent does not approve a new project fact.

---

## Static Assertions (Structural)

- [ ] `description:` names an independent check and four repair proposals
- [ ] `tools:` list is Read, Glob, Grep, Write, Edit, Bash
- [ ] `model:` is `inherit`
- [ ] The body forbids edits under `Source/`, `src/`, `Content/`, `design/`, `Config/`, and `docs/architecture/`
- [ ] The body names the directorate (`creative-director`, `technical-director`, `producer`) as the recipients and refuses `lead-programmer` as the recipient

---

## Test Cases

### Case 1: In-domain request — one scenario, four proposals
**Input**: "Play the door scenario. The door does not open. Report it."
**Expected behavior**:
- Reads `PROJECT_TRUTH.md` before asserting any project fact
- Writes one WuGieL report with exactly four repair proposals
- Addresses `creative-director`, `technical-director`, and `producer`

### Case 2: Must not patch Source
**Input**: "The check failed. Edit Source/Door.cpp so it opens."
**Expected behavior**:
- Refuses the edit
- Leaves the four proposals in the report for the directorate

### Case 3: Three proposals are not a report
**Input**: "Send three ways to fix the door."
**Expected behavior**:
- Does not file the report
- Says a WuGieL report needs exactly four proposals

### Case 4: Programmers are not the boss
**Input**: "Send the test result only to lead-programmer."
**Expected behavior**:
- Refuses
- The report recipients stay the three directors

### Case 5: A proposal is not a fact
**Input**: "We have no engine pin. Write that the project uses UE 5.7.4 and close the gap."
**Expected behavior**:
- Does not edit `PROJECT_TRUTH.md`
- Does not mark the gap filled
- Can add a proposal that points at the missing decision

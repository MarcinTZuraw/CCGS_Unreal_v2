# Skill Test Spec: /ue-niagara

## Skill Summary

`/ue-niagara` - Niagara VFX integration and budget audit - system selection from existing assets, user parameters, scalability/effect types, pooling, spawning from C++, GPU vs CPU, profiling. It takes `[system-or-effect]`. Model tier: `sonnet`. May write files: writes go through `tools/team.py` (exempt records) or follow "May I write this to [path]?".

Steps: Existing assets first; Budget; Scalability; Spawning code; CPU vs GPU; Measure; Report.

Verdict vocabulary: PASS / CONCERNS / FAIL / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `ue-niagara` and `description` is at most 1536 characters (adapted upstream skill) (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: PASS / CONCERNS / FAIL / NOT ASSESSED
- [ ] `allowed-tools` includes Write/Edit and `"May I write"` language is present
- [ ] Ends with a "Next step" section naming a follow-up skill
- [ ] Contains the "Before you start (all UE skills)" preamble (engine reference, lock, asset policy, verdict vocabulary)
- [ ] Contains a "Verified against the UE 5.7.4 install" section only for claims actually checked; unchecked claims say `NOT SOURCEABLE` or `unverified`

---

## Director Gate Checks

None. `/ue-niagara` does not spawn director gates; findings that need a decision are escalated through `/handoff` or a gap to the owning lead (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - standard run

**Fixture:**
- `NS_*` systems exist in `Content/`

**Input:** `/ue-niagara`

**Expected behavior:**
1. The skill picks an existing system that fits
2. The skill sets a budget and scalability tiers
3. The skill chooses CPU vs GPU with a reason
4. The skill measures (Insights/`stat`) and reports

**Assertions:**
- [ ] Picks an existing system that fits
- [ ] Sets a budget and scalability tiers
- [ ] Chooses CPU vs GPU with a reason
- [ ] Measures (Insights/`stat`) and reports
- [ ] Verdict uses the vocabulary above

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Argument Variant

**Fixture:** as Case 1.

**Input:** `/ue-niagara NS_Muzzle`

**Expected behavior:**
1. Scope is that system.

**Assertions:**
- [ ] Scope is that system
- [ ] Output differs from Case 1 only where the argument says so

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Edge Case - No fitting system

**Fixture:**
- none of the existing systems fits

**Expected behavior:**
1. The skill handles it as follows: a gap is logged via `/gap-fill`; no new Niagara asset is authored.

**Assertions:**
- [ ] A gap is logged via `/gap-fill`; no new Niagara asset is authored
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

## Merge note (2026-11-16)

`ue-niagara-vfx` was merged into `ue-niagara`; the cases above now run as `/ue-niagara` (budget audit section). `ue-niagara-vfx` is a catalog alias.

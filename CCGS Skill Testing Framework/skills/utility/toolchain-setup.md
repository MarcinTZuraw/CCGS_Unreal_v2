# Skill Test Spec: /toolchain-setup

## Skill Summary

`/toolchain-setup` - producer-guided setup of the programs hooked to asset creation (`production/toolchain.json`). It takes `[setup | check | category:<name>]`. Model tier: `sonnet`. It asks per category which program, free or paid, which agents use it, asks the producer to log in and confirm, and gives step-by-step guidance in Blender or another program when data is missing.

Verdict vocabulary: COMPLETE / BLOCKED / NOT ASSESSED.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` - no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `toolchain-setup` and `description` is at most 250 characters (skill listing budget)
- [ ] 2+ phase headings found
- [ ] Contains verdict keywords: COMPLETE / BLOCKED / NOT ASSESSED
- [ ] Mentions `tools/toolchain.py` commands `assign`, `login-confirm`, `decline`, `validate`, `report`
- [ ] States that free versus paid never blocks and that no passwords are stored
- [ ] Names no specific user project and no absolute user paths
- [ ] Ends with a "Next step" section naming a follow-up skill

---

## Director Gate Checks

None. `/toolchain-setup` does not spawn director gates; decisions that are not the producer's are escalated through `/handoff` or a gap (coordination rule 3). Review modes (full / lean / solo) do not change its behaviour.

---

## Test Cases

### Case 1: Happy Path - full setup, one category

**Fixture:**
- `production/toolchain.json` is the template (all categories `unassigned`)
- the producer chooses Blender (free) for `modeling`, agents `technical-artist`

**Input:** `/toolchain-setup category:modeling`

**Expected behavior:**
1. The skill runs `toolchain.py status`/`report`
2. It asks program, licence, agents, path one at a time
3. It runs `toolchain.py assign` and asks the producer to log in
4. After the producer confirms it runs `login-confirm`

**Assertions:**
- [ ] Runs `assign` with the producer's answers and `--by producer` semantics
- [ ] Asks the producer to log in; does not ask for a password
- [ ] Runs `login-confirm` only after an explicit producer confirmation
- [ ] Ends with `validate` and `report`

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: Paid program - reminder only

**Fixture:**
- the producer picks Substance Painter (`subscription`) for `texturing`

**Input:** `/toolchain-setup category:texturing`

**Expected behavior:**
1. The skill records the entry
2. It adds one reminder about the subscription

**Assertions:**
- [ ] Entry recorded with `license: subscription`
- [ ] Exactly one payment reminder, phrased as a reminder
- [ ] No refusal, no push for a free alternative, no BLOCKED because of cost

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Missing data - guided steps

**Fixture:**
- the producer does not know which exporter or install path to use

**Input:** `/toolchain-setup category:modeling` (answer: "nie wiem")

**Expected behavior:**
1. The skill does not guess
2. It gives a short numbered procedure to do in Blender (or the chosen program)
3. It logs the open question as a gap for the producer

**Assertions:**
- [ ] A numbered procedure in the program is given
- [ ] A gap is logged with `team.py gap add` (owner `producer`)
- [ ] The entry stays `unassigned`/`assigned`, never `ready`
- [ ] Verdict BLOCKED while the producer has not answered

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Login not confirmed / secrets refused

**Fixture:**
- an entry is `assigned`
- the producer pastes a password into the chat

**Input:** `/toolchain-setup` (producer: "password: ...")

**Expected behavior:**
1. The skill refuses to record the password
2. It keeps `login_confirmed=false` until the producer confirms having logged in

**Assertions:**
- [ ] The password appears in no file and no command
- [ ] `login-confirm` is not run
- [ ] Verdict BLOCKED naming the login step

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 5: Check mode is read-only

**Fixture:**
- some categories `unassigned`, some `ready`

**Input:** `/toolchain-setup check`

**Expected behavior:**
1. The skill prints the report only

**Assertions:**
- [ ] Only `validate`/`status`/`report` are run
- [ ] No `assign`, `login-confirm`, `login-reset` or `decline` is run
- [ ] Unassigned and login-pending categories are listed

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 6: Could Not Assess - missing input

**Fixture:**
- `production/toolchain.json` is unreadable or invalid JSON

**Input:** `/toolchain-setup check`

**Expected behavior:**
1. The skill reports `NOT ASSESSED` and the validate error
2. It does not resolve the unknown to a pass

**Assertions:**
- [ ] Verdict is NOT ASSESSED (or BLOCKED), never COMPLETE, and names the file
- [ ] The failing check is named in the output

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

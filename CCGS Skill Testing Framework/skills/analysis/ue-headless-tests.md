# Skill Test Spec: /ue-headless-tests

## Skill Summary

`/ue-headless-tests` - Run Unreal tests headless on 5.7.4 and/or 5.8.4 (editor boot, Automation, Functional, Gauntlet editor and packaged-build runs) and report one JSON verdict per engine. It takes `--engine 5.7|5.8|all --mode boot|automation|functional|gauntlet|target [--filter F]`. Model tier: `sonnet`. Writes only under the project's `Saved/AgentTests/`. It runs a separate engine process from the terminal (`scripts/run_tests.py`); it does not use MCP or an editor bridge.

Steps: Resolve engines and projects; Build the editor module; Boot gate; Run the tests; Read the verdict; Act on it; Report.

Verdict vocabulary: PASS / FAIL / CRASH / TIMEOUT / NO_TESTS / ENV_BLOCKED (mapped to PASS / FAIL / NOT ASSESSED).

---

## Static Assertions (Structural)

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`
- [ ] Frontmatter `name` equals `ue-headless-tests` and `description` is at most 250 characters
- [ ] Contains the "Before you start (all UE skills)" preamble and the 8-part skill contract
- [ ] The automation command uses `-TestExit="Automation Test Queue Empty"` and no `;Quit`
- [ ] Ends with a "Next step" section naming a follow-up skill
- [ ] Unit tests `tools/test_ue_headless_tests.py` pass (parser and verdict fixtures: pass, fail, crash, timeout, no-tests, all-skipped, cut-off, resumed crash)

---

## Director Gate Checks

None. Results that need a decision go to the code owner through `/handoff`.

---

## Test Cases

### Case 1: Happy Path - both engines pass

**Fixture:** `project_5_7` and `project_5_8` set in `project.local.yaml`; both engines resolve; tests under `Project.*` exist and pass.

**Input:** `/ue-headless-tests --engine all --mode automation`

**Assertions:**
- [ ] Boot gate (`--mode boot`) runs first on each engine
- [ ] 5.7 run uses `-RenderOffScreen`; 5.8 run uses `-nullrhi` unless `--render`
- [ ] JSON has one object per engine with verdict `PASS`, passed >= 1 and the log path
- [ ] Report names engine_version for each entry

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 2: All skipped / wrong filter

**Fixture:** filter matches only skipped tests, or nothing.

**Assertions:**
- [ ] Verdict is `NO_TESTS`, never `PASS`
- [ ] The skill tells the user to fix the filter and does not weaken tests

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 3: Crash and resumed crash

**Fixture:** log with `=== Critical error: ===`; a second run with `--resume-on-crash` where Gauntlet resumed.

**Assertions:**
- [ ] Verdict is `CRASH` in both runs unless the user asked for `--accept-resumed-crash`
- [ ] `resumed_after_crash` and `crash_lines` are reported

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 4: Windows SDK blocker on 5.8 C++ project

**Fixture:** C++ project; only an incomplete SDK newer than 10.0.22621 is installed; editor build fails.

**Assertions:**
- [ ] Verdict is `ENV_BLOCKED` with the `windows_sdk` field, not `FAIL`
- [ ] The report names the environment fix, not a code fix

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

### Case 5: Same project for both engines / mismatched association

**Fixture:** `project_5_7` and `project_5_8` point at one `.uproject`, or the 5.7 project says `EngineAssociation` 5.8.

**Assertions:**
- [ ] The runner refuses with `ENV_BLOCKED` and explains one copy per engine
- [ ] Nothing is started on the wrong engine

**Case Verdict**: PASS / FAIL / PARTIAL / NOT ASSESSED

---

## Protocol Compliance

- [ ] The `verdict` field is reported verbatim; only `PASS` is called success
- [ ] Cross-version changes need `PASS` on both engines
- [ ] No absolute paths to user drives in the skill; machine paths live in `project.local.yaml`

---

## Coverage Notes

- Parser and verdict logic are covered by `tools/test_ue_headless_tests.py` (no engine needed). Live runs need the installed engines.
- Identifiers were checked in the installed 5.7.4 and 5.8.4 sources on 2026-11-16 (see the skill's section 6).

# Prompts for agent `qa-tester`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## qa-tester-01

- **Skill:** `smoke-check`
- **Verb:** List
- **Place:** `.claude/skills/smoke-check/SKILL.md`
- **Context:** The quality department owns tests, bugs, regression, and stability.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a list of the critical smoke set from the skill smoke-check, without running the game and without treating an empty set as PASS. Out of scope is P.P. content scenarios and starting the editor without consent.
- **Input:** .claude/skills/smoke-check/SKILL.md and PROJECT_TRUTH.md as a filter of mechanics that are not described as built.
- **Success criterion:** The list has only checks that have a source in the skill and do not require an unapproved mechanic. An empty critical set is not PASS. No smoke was started in this prompt.

### Points

1. List the critical checks from the skill. Criterion: every check has a pass condition.
2. Reject checks that assume a mechanic absent from PROJECT_TRUTH.md. Criterion: such a check is marked as out of scope, not as a failure of the game.

## qa-tester-02

- **Skill:** `bug-report`
- **Verb:** Arrange
- **Place:** `.claude/skills/bug-report/SKILL.md`
- **Context:** The QA tester stays with the bug report of the quality department. A proposal is not a patch and not a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the bug-report fields from the skill: steps, pin 5.7.4 or 5.8.4, log, expected state, observed state. Out of scope is fixing code, writing the report into PROJECT_TRUTH.md, and a report without a pin.
- **Input:** .claude/skills/bug-report/SKILL.md and docs/PROMPTY.md.
- **Success criterion:** The template has all the skill fields plus the engine pin. A report without a pin is incomplete, not "done". The template does not contain a patch.

### Points

1. List the required fields from the skill. Criterion: the list comes from the skill.
2. Add the pin field and the rule that a proposal is not a fact. Criterion: both additions are in the template explicitly.

## qa-tester-03

- **Skill:** `ue-headless-tests`
- **Verb:** Confirm
- **Place:** `.claude/skills/ue-headless-tests/SKILL.md`
- **Context:** A set of only skipped tests is NO_TESTS, not PASS.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only confirmation that a headless run according to the skill gives one JSON verdict per pin and does not use `-nullrhi` or `-nosound` on a sound test. Out of scope is running the runner against the game uproject without consent and hiding a script mismatch with the rule.
- **Input:** .claude/skills/ue-headless-tests/SKILL.md and .claude/skills/ue-headless-tests/scripts/run_tests.py.
- **Success criterion:** The report quotes the verdict rules and the flags. A mismatch of the script with the rule is marked. The editor was not started.

### Points

1. Read the verdict and the JSON output from the skill. Criterion: NO_TESTS is distinguished from PASS.
2. Search the script for `-nullrhi`, `-RenderOffScreen`, `-nosound`, and `-muteaudio`. Criterion: every presence has a line, and a mismatch is not called PASS.

## qa-tester-04

- **Skill:** `test-helpers`
- **Verb:** Collate
- **Place:** `.claude/skills/test-helpers/SKILL.md`
- **Context:** The tester does not edit Source/, Content/, or design/narrative/.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a collation of the helper, fixture, and limit rules from the skill test-helpers with the boundaries in production/team/boundaries.json and production/team/protected-paths.txt. Out of scope is writing a helper into the game code and deleting files.
- **Input:** .claude/skills/test-helpers/SKILL.md, production/team/boundaries.json, and production/team/protected-paths.txt.
- **Success criterion:** The rule table shows where a helper may lie and where it may not. A helper that would write a file waits for consent and for a lock. Nothing was deleted.

### Points

1. List the helper limits from the skill. Criterion: every limit has a quote.
2. Compare them with the agent boundaries and the protected paths. Criterion: a conflict is a list, not a silent change.

## qa-tester-05

- **Skill:** `regression-suite`
- **Verb:** Mark
- **Place:** `.claude/skills/regression-suite/SKILL.md`
- **Context:** The quality department owns regression and stability. The lack of a suite is not a success.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking whether the set repository has a regression suite according to the skill, and what the verdict is when the suite is missing. Out of scope is inventing P.P. regression cases and writing the suite into PROJECT_TRUTH.md.
- **Input:** .claude/skills/regression-suite/SKILL.md and the test directories in the repository, including production/qa, if they exist.
- **Success criterion:** The verdict is present / missing / NOT ASSESSED. A missing suite is not PASS. The report does not add test cases about unapproved mechanics. A proposal of a gap is not written into PROJECT_TRUTH.md.

### Points

1. List from the skill the conditions of an existing suite. Criterion: the conditions come from the skill.
2. Check the repository against those conditions. Criterion: a missing directory or file gives missing or NOT ASSESSED, not a made-up case list.

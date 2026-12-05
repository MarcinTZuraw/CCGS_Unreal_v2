# Prompts for agent `qa-lead`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## qa-lead-01

- **Skill:** `ue-headless-tests`
- **Verb:** Collate
- **Place:** `tools/test_ue_headless_tests.py`
- **Context:** A set of only skipped tests is NO_TESTS, not PASS.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only a collation of the verdicts PASS, FAIL, CRASH, TIMEOUT, and NO_TESTS from the skill and from tools/test_ue_headless_tests.py, together with the flags `-RenderOffScreen` and `-muteaudio`. Out of scope is starting the editor without consent and treating all_skipped or cut_off as PASS.
- **Input:** tools/test_ue_headless_tests.py, .claude/skills/ue-headless-tests/SKILL.md, and the fixtures in .claude/skills/ue-headless-tests/tests/fixtures, if they exist.
- **Success criterion:** The verdict table quotes the source of each status. NO_TESTS is separate from PASS. The start flags do not contain `-nullrhi` or `-nosound` on a sound test. This prompt does not start the editor.

### Points

1. List the verdicts and the conditions all_skipped and cut_off. Criterion: every condition has a quote from the script or from the skill.
2. Check the flags in the skill description. Criterion: a mismatch with the windowless rule is marked, not hidden.

## qa-lead-02

- **Skill:** `ue-automation-tests`
- **Verb:** List
- **Place:** `.claude/skills/ue-automation-tests/SKILL.md`
- **Context:** The packs UE_QA_TESTER and UE_RELEASE_ENGINEER load the procedure when the task concerns it. They do not add a fact. Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only a list of test types from the skill, including Automation Spec, a simple test, CQTest, Functional, and Gauntlet, and the gate conditions. Out of scope is writing tests into the game project and starting the automation without consent.
- **Input:** .claude/skills/ue-automation-tests/SKILL.md, docs/TASK-CARD.md, and PROJECT_TRUTH.md.
- **Success criterion:** Every test type has a place and an input. A missing card gives an example of a link, not a fact about the game. Starting a test waits for consent and for the flag `-RenderOffScreen`.

### Points

1. List the test types and their artifacts. Criterion: the list comes from the skill.
2. Mark the start steps as waiting for consent. Criterion: those steps stay unexecuted in this prompt.

## qa-lead-03

- **Skill:** `test-flakiness`
- **Verb:** Arrange
- **Place:** `.claude/skills/test-flakiness/SKILL.md`
- **Context:** A set of only skipped tests is NO_TESTS, not PASS. Lack of logs gives NOT ASSESSED, not FAIL and not a quarantine of an empty set.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the quarantine procedure for flaky tests described in the skill, based on existing logs. Out of scope is inventing a failure, marking CI in this run, and quarantining tests that have no logs.
- **Input:** .claude/skills/test-flakiness/SKILL.md and existing test logs in the set repository, if they are there.
- **Success criterion:** The procedure requires a log or a report. A missing log gives NOT ASSESSED. No test was quarantined in this prompt without a source.

### Points

1. List the quarantine conditions from the skill. Criterion: every condition requires evidence.
2. Record the rule for a missing log. Criterion: the verdict is NOT ASSESSED, not FAIL from a guess.

## qa-lead-04

- **Skill:** `soak-test`
- **Verb:** Mark
- **Place:** `.claude/skills/soak-test/SKILL.md`
- **Context:** Frame cost comes from a .utrace file. A prompt about a profile does not set a budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only marking the soak-test inputs: build, time, metrics, and the engine pin, and the conclusion that a missing approved budget gives NOT ASSESSED. Out of scope is starting a long session without consent and filling a missing budget with the default 60 frames.
- **Input:** .claude/skills/soak-test/SKILL.md, tools/PERF_CSV_CHECK.md, and PROJECT_TRUTH.md.
- **Success criterion:** Every metric has a source or the status unapproved. The soak start steps wait for consent and for `-RenderOffScreen`. 60 frames is not recorded as the project budget.

### Points

1. List from the skill the required inputs and the success metrics. Criterion: every metric has a quote.
2. Mark metrics without an approved value as NOT ASSESSED. Criterion: the report does not invent a number.

## qa-lead-05

- **Skill:** `qa-plan`
- **Verb:** Draft
- **Place:** `.claude/skills/qa-plan/SKILL.md`
- **Context:** The quality department owns tests, bugs, regression, and stability.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a skeleton of a quality plan from the skill qa-plan for both pins 5.7.4 and 5.8.4: a smoke gate, regression, soak, and the condition of consent for a script. Out of scope is writing the plan into PROJECT_TRUTH.md, P.P. asset scenarios, and starting tests.
- **Input:** .claude/skills/qa-plan/SKILL.md, docs/PROMPTY.md, and PROJECT_TRUTH.md.
- **Success criterion:** The skeleton has gates and criteria, and no new game facts. The plan stays a working document of the skill, not a record in the project truth. No test was started.

### Points

1. List the plan sections required by the skill. Criterion: every section has a quote.
2. Add the condition of consent for a script and both pins. Criterion: a section without a pin or without consent is incomplete.

# Prompts for agent `devops-engineer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## devops-engineer-01

- **Skill:** `ue-headless-tests`
- **Verb:** Verify
- **Place:** `.claude/skills/ue-headless-tests/scripts/run_tests.py`
- **Context:** The headless skill record says that -nullrhi crashes the 5.7.4 editor with the message Null assigned to TNotNull, even on an empty project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the flags in the script run_tests.py and in the skill ue-headless-tests: whether both lines 5.7.4 and 5.8.4 get `-RenderOffScreen`, whether `-nullrhi` remains anywhere, and whether a sound test gets `-nosound` instead of `-muteaudio`. Out of scope is starting the editor, changing the script in the Desktop repository, and using `-nullrhi` "just to try".
- **Input:** The file run_tests.py, .claude/skills/ue-headless-tests/SKILL.md, and tools/test_ue_headless_tests.py. The engine does not start.
- **Success criterion:** The report quotes every line with `-nullrhi`, `-RenderOffScreen`, `-nosound`, and `-muteaudio`. For 5.7.4 and 5.8.4 it states whether the flag agrees with the rule. A mismatch is marked as a concern; it is not quietly fixed in this prompt in the Desktop copy.

### Points

1. Search the script and the skill for the flags `-nullrhi` and `-RenderOffScreen`. Criterion: every presence has a path and a line number, or a quote.
2. Check the 5.8 branch without `--render`. Criterion: if the script still chooses `-nullrhi`, the verdict is CONCERNS or FAIL against the rule, not PASS.
3. Check `-nosound` and `-muteaudio`. Criterion: on a sound test, a missing `-muteaudio` or the presence of `-nosound` is marked.

## devops-engineer-02

- **Skill:** `toolchain-check`
- **Verb:** Draft
- **Place:** `production/toolchain.json`
- **Context:** Engine install paths are not recorded in the repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a read of the toolchain configuration and a report of gaps: unassigned categories, unconfirmed logins, agents without a program. Out of scope is installing programs, confirming a login for the user, and writing engine paths into the repository.
- **Input:** production/toolchain.json, docs/TOOLCHAIN.md, tools/toolchain.py, and the toolchain-check skill. Entries from outside the repository are not guessed.
- **Success criterion:** The report has a category list with a verdict complete / missing / NOT ASSESSED. No installer was started. An engine path does not land in a file in the repository.

### Points

1. Read production/toolchain.json and compare it with the categories described in docs/TOOLCHAIN.md. Criterion: every category has a verdict and a source.
2. Mark entries that cannot be confirmed without a login or without the user's machine. Criterion: such an entry is NOT ASSESSED, not FAIL from a guess.

## devops-engineer-03

- **Skill:** `ue-build-package`
- **Verb:** List
- **Place:** `.claude/skills/ue-build-package/SKILL.md`
- **Context:** Scripts and Live Coding compilation ask the user. Auto-approve stays off.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the list of UBT commands, UAT BuildCookRun, pak/IoStore packaging, and incremental cook from the skill, with the points where a start waits for consent for a script, separately for pin 5.7.4 and 5.8.4. Out of scope is starting a build, a cook, packaging, and Live Coding.
- **Input:** The ue-build-package skill, tools/ue_engine_path.py, and project.yaml (the engine line, without an install path).
- **Success criterion:** The command list is assigned to a pin. For each command it is clear: it waits for consent, or it is only a read. No build command was executed.

### Points

1. List from the skill the build, cook, and package steps. Criterion: every step has a tool name (UBT or UAT) and a pin.
2. Mark the steps that start an engine process or Live Coding. Criterion: those steps have a consent condition and stay unexecuted in this prompt.
3. Add the windowless flags if the skill describes starting the editor or a commandlet. Criterion: the description has `-RenderOffScreen`, and not `-nullrhi`.

## devops-engineer-04

- **Skill:** `safe-delete`
- **Verb:** Confirm
- **Place:** `.claude/skills/safe-delete/SKILL.md`
- **Context:** A delete alarm is not executed.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the safe-delete skill procedure: a move to _DO_USUNIECIA/ with a manifest, without permanent deletion and without the recycle bin. Out of scope is deleting files, emptying a directory, and executing a step for which there is no consent.
- **Input:** The safe-delete skill and whether the directory _DO_USUNIECIA/ exists at all in the working copy. This prompt deletes nothing from it.
- **Success criterion:** The verdict confirms that the skill moves instead of deleting, and that permanent deletion stays only on the user's side. No file was deleted in this run.

### Points

1. Read from the skill the destination path and the manifest requirement. Criterion: the quote contains _DO_USUNIECIA/ and a manifest.
2. List what the skill leaves to the user (the recycle bin, permanent deletion). Criterion: those steps are marked as forbidden for the agent.
3. Stop before every move if there was no consent. Criterion: lack of consent remains no change on disk.

## devops-engineer-05

- **Skill:** `ue-source-control`
- **Verb:** Check
- **Place:** `.gitignore`
- **Context:** There are no binaries in this set repository, and a 1:1 copy does not lie in this repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a read of .gitignore and .gitattributes for Git LFS rules, ignoring Unreal binaries, and the typical engine directories described in the skill ue-source-control. Out of scope is changing hooks, a push, a commit, and Perforce configuration.
- **Input:** .gitignore, .gitattributes, and .claude/skills/ue-source-control/SKILL.md.
- **Success criterion:** The report collates the rules expected by the skill with the lines that are already in both files. Gaps are a list, not a silent edit. No commit and no push was created.

### Points

1. List from the skill the required ignore and LFS patterns. Criterion: the list comes from the skill.
2. Compare them with .gitignore and .gitattributes. Criterion: every pattern has a status present / missing / does not apply.

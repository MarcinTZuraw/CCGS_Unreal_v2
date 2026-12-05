---
licence: wlasny_PP
agent: release-manager
zrodlo: wlasny_PP
---

# Prompts for agent `release-manager`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-release-manager-01 — Review of the list before releasing one candidate

- **Agent:** `release-manager`
- **Skill:** `release-checklist` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing pre-release list and an indicated existing release candidate, plus existing evidence of the build, certification, or store metadata, if any exist.
- **Place:** An existing list file indicated in the task, for example `docs/RELEASE-READINESS.md`, if that is the one indicated.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Mark
- **Scope:** Only the indicated candidate and the existing list: build verification, certification requirements, store metadata, launch readiness, insofar as the items are on the list. Out of scope: packaging itself, publication, a new platform.
- **Criterion:** Every list item has a state met / undocumented / does not apply, with a source. The list is not changed without confirmation.
- **Large task:**
  1. List the list items that concern the indicated candidate. **Point criterion:** The list comes from the list.
     A failed point starts over. The next point waits.
  2. Mark the state of each item from existing evidence. **Point criterion:** A lack of evidence gives "undocumented".
     A failed point starts over. The next point waits.
  3. Record the marks for review, without changing the list and without publication. **Point criterion:** The list file stays untouched. No store is used.
     A failed point starts over. The next point waits.

## P-release-manager-02 — Drafting the changelog of one release from existing sources

- **Agent:** `release-manager`
- **Skill:** `changelog` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing commits, sprint histories, or bug entries indicated for one release or milestone.
- **Place:** An existing changelog-source record indicated in the task.
- **Context:** An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated release. An internal version and, if the task asks for it, a player draft from the same source. Out of scope: publication, store notes, changes outside the source.
- **Criterion:** The changelog contains only items from the input. The draft waits for confirmation before it is written to the release file.
- **Large task:**
  1. Collect the items of the indicated release from the existing sources. **Point criterion:** The set is closed on the input.
     A failed point starts over. The next point waits.
  2. Record the internal changelog and, on request, a player draft as well, without new facts. **Point criterion:** Every item has a source.
     A failed point starts over. The next point waits.
  3. Hand the draft to review, without publication and without overwriting the file without confirmation. **Point criterion:** Existing release files stay untouched until confirmation.
     A failed point starts over. The next point waits.

## P-release-manager-03 — Preparation of a player note from the release changelog

- **Agent:** `release-manager`
- **Skill:** `patch-notes` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing internal changelog of one release, indicated in the task.
- **Place:** An existing changelog indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Restate
- **Scope:** Only the indicated release, player language, facts from the changelog. Out of scope: marketing without a source, a crisis, publication.
- **Criterion:** Every point of the note has a counterpart in the changelog. The note is not published in this run.
- **Large task:**
  1. List the facts from the changelog of the indicated release. **Point criterion:** The list comes from the changelog.
     A failed point starts over. The next point waits.
  2. Restate them in player language, without adding benefits. **Point criterion:** Every sentence traces back to a source entry.
     A failed point starts over. The next point waits.
  3. Hand the draft to review, without publication. **Point criterion:** No external channel is used.
     A failed point starts over. The next point waits.

## P-release-manager-04 — Check of an existing build, cook, or package run

- **Agent:** `release-manager`
- **Skill:** `ue-build-package` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing record of one build, cook, or package run (a log, a command, a report) for the indicated pin 5.7.4 or 5.8.4, and information about consent for a script.
- **Place:** An existing log indicated in the task, or a record of a UBT / UAT command.
- **Context:** Lack of consent for a script remains lack of consent. Compilation waits for the choice of an engine line and for consent for a script.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only the indicated run: a build, Live Coding, a cook, or a package from the command lines described in the skill (UBT, UAT BuildCookRun, pak/IoStore, incremental cook with Zen). Out of scope: a new run without consent, publication, a new platform.
- **Criterion:** The verdict confirms the result of the existing run, or states that the run must not be started without consent or without a chosen engine line. No new command starts by itself.
- **Large task:**
  1. Read the log or the command record and determine the engine pin and the run type. **Point criterion:** The pin is 5.7.4 or 5.8.4, or the verdict is that no line was chosen.
     A failed point starts over. The next point waits.
  2. Verify the result against the skill, without starting a new build if there is no consent. **Point criterion:** Lack of consent stops the script. The result is not guessed.
     A failed point starts over. The next point waits.
  3. Record the verdict and any errors from the log, without fixing the project. **Point criterion:** The project and the pipelines stay untouched in this run.
     A failed point starts over. The next point waits.

## P-release-manager-05 — Check of the settings of one target platform

- **Agent:** `release-manager`
- **Skill:** `ue-platform-targets` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing platform or an existing device profile, and existing project settings or an SDK record, if any exist.
- **Place:** An existing device-profile file, platform-settings file, or SDK note indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated platform: device profiles, memory ranges, AutoSDK, and `UE_SDKS_ROOT`, insofar as they are in the skill and in the input. Windows ARM64/ARM64EC targets are marked ONLY 5.8.4 and enter only when the task indicates 5.8.4. Out of scope: a new platform without a record, packaging, inventing guides outside the skill.
- **Criterion:** The report confirms the existing settings of the indicated platform or marks gaps. No platform is added. ARM64 is described only on pin 5.8.4.
- **Large task:**
  1. Record the existing settings of the indicated platform and the engine pin. **Point criterion:** The source is a file. A missing record is explicit.
     A failed point starts over. The next point waits.
  2. Check them against the skill. If ARM64 appears, mark it ONLY 5.8.4. **Point criterion:** No platforms appear outside the skill and the input.
     A failed point starts over. The next point waits.
  3. Record the report, without changing project settings. **Point criterion:** The settings stay untouched until confirmation.
     A failed point starts over. The next point waits.

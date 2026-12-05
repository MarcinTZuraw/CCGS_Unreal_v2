# Prompts for agent `technical-director`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## technical-director-01

- **Skill:** `setup-engine`
- **Verb:** Verify
- **Place:** `project.yaml`
- **Context:** The two fully supported engines are Unreal Engine 5.7.4 and Unreal Engine 5.8.4. The project picks one line in project.yaml. Engine install paths are not recorded in the repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the consistency of project.yaml, docs/engine-reference/unreal/VERSION.md, and the skill setup-engine: one chosen line 5.7 or 5.8, both pins supported, no install path in the repository. Out of scope is changing the pin, writing a path into the repository, and approving PROJECT_TRUTH.md.
- **Input:** project.yaml, docs/engine-reference/unreal/VERSION.md, docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md, tools/ue_engine_path.py, and .claude/skills/setup-engine/SKILL.md.
- **Success criterion:** The report quotes engine.version, both pins, and the ban on a path in the repository. A mismatch between files is a list. No install path is written into a repository file, and the project truth is not approved.

### Points

1. Read engine.version and the pin comments in project.yaml and in VERSION.md. Criterion: the values are quoted.
2. Confirm that tools/ue_engine_path.py does not require a path in the repository. Criterion: that conclusion has a source in the file or in a project.yaml comment.

## technical-director-02

- **Skill:** `architecture-review`
- **Verb:** Draft
- **Place:** `.claude/skills/architecture-review/SKILL.md`
- **Context:** Only the directorate edits PROJECT_TRUTH.md and production/truth/. Agents do not approve the project truth.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the architecture-review criteria from the skill architecture-review, without approving PROJECT_TRUTH.md and without writing the review result as a project fact. Out of scope is changing approval.json and announcing the game architecture as built.
- **Input:** .claude/skills/architecture-review/SKILL.md, PROJECT_TRUTH.md, and production/truth/README.md.
- **Success criterion:** The criterion list has verdicts PASS, CONCERNS, FAIL, NOT ASSESSED. The result does not change the project truth or the summary. Missing game architecture in the set gives NOT ASSESSED, not PASS.

### Points

1. List the review axes from the skill. Criterion: every axis has a criterion.
2. Record the ban on approving the project truth with this review. Criterion: the ban is explicit and approval.json stays untouched.

## technical-director-03

- **Skill:** `architecture-decision`
- **Verb:** List
- **Place:** `.claude/skills/architecture-decision/SKILL.md`
- **Context:** A journal, a report, and a proposal in a gap are not truth until the directorate writes them into PROJECT_TRUTH.md and approves the summary.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the architecture-decision format from the skill architecture-decision and the place it is recorded, without moving the decision into PROJECT_TRUTH.md. Out of scope is approving the summary and changing the engine pin with this document.
- **Input:** .claude/skills/architecture-decision/SKILL.md, production/gaps/_TEMPLATE.md, and PROJECT_TRUTH.md.
- **Success criterion:** The decision template has the skill fields and the sentence that a decision does not become project truth without the directorate. This prompt does not edit PROJECT_TRUTH.md or approval.json.

### Points

1. List the ADR or decision-card fields from the skill. Criterion: the list comes from the skill.
2. Mark the project-truth boundary. Criterion: that sentence is in the template and is not omitted.

## technical-director-04

- **Skill:** `create-architecture`
- **Verb:** Mark
- **Place:** `.claude/skills/create-architecture/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision. None of the gameplay-department mechanics is described as built.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking, in the skill create-architecture, the steps that would present plugins, GAS, Iris, Python in the editor, or game mechanics as already built or already enabled. Out of scope is drawing the full game architecture and adding facts.
- **Input:** .claude/skills/create-architecture/SKILL.md, project.yaml, and PROJECT_TRUTH.md.
- **Success criterion:** Every skill step has a note: free in the current state / blocked by an empty plugin list / would need a fact that does not exist. An architecture document does not come into being in this prompt as a project fact.

### Points

1. List the skill steps. Criterion: the list is complete relative to the file.
2. Mark the steps that conflict with empty plugin lists or with unapproved mechanics. Criterion: those steps are not recommended for execution now.

## technical-director-05

- **Skill:** `ue-platform-targets`
- **Verb:** Compare
- **Place:** `.claude/skills/ue-platform-targets/SKILL.md`
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. The project picks one line in project.yaml.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a comparison of the platform requirements and device profiles from the skill ue-platform-targets, including the record about Windows ARM64 or ARM64EC targets on 5.8, with the pin documentation. Out of scope is adding a platform to the project, setting up AutoSDK, and writing SDK paths into the repository.
- **Input:** .claude/skills/ue-platform-targets/SKILL.md, docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md, and docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md.
- **Success criterion:** The platform table has a pin and a source or NOT SOURCEABLE. No platform is added. An SDK path does not enter the repository.

### Points

1. List the platforms and profiles from the skill. Criterion: every entry has a pin.
2. Mark items only for 5.8.4 that must not be assumed on the 5.7 line. Criterion: such an item is separated in the table.

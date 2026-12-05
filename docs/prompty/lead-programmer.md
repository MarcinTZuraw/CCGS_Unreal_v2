# Prompts for agent `lead-programmer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## lead-programmer-01

- **Skill:** `story-done`
- **Verb:** Verify
- **Place:** `.claude/skills/story-done/SKILL.md`
- **Context:** The only approved version of the project state is in PROJECT_TRUTH.md, until the directorate writes a change here and approves the summary.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the procedure for closing a story in the skill story-done: acceptance criteria, deviations, code review, and a status change. Out of scope is treating a story as finished, editing PROJECT_TRUTH.md, and merging changes.
- **Input:** The story-done skill, docs/TASK-CARD.md if the file exists, and whether a concrete card lies in production/tasks/. A missing card gives NOT ASSESSED, not PASS.
- **Success criterion:** The report confirms that the status "done" waits for met criteria and for a review. This prompt does not close a story and does not change the project truth.

### Points

1. List the skill steps in order. Criterion: every step has a pass condition.
2. Mark what happens when the card is missing or the criteria are missing. Criterion: then the verdict is NOT ASSESSED or a stop, not a close.

## lead-programmer-02

- **Skill:** `code-review`
- **Verb:** Arrange
- **Place:** `.claude/skills/code-review/SKILL.md`
- **Context:** A change waits for confirmation. The review step is before the write, not after it.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the review checklist for C++ and tools from the skill code-review: conventions, testability, API pins 5.7.4 and 5.8.4, no invented names. Out of scope is the merge itself, approving the project truth, and a review of P.P. game code outside the repository as PASS.
- **Input:** .claude/skills/code-review/SKILL.md, .claude/skills/ue-cpp-conventions/SKILL.md, and docs/PROMPTY.md.
- **Success criterion:** The checklist is finite and measurable. Every point has a criterion PASS, CONCERNS, FAIL, or NOT ASSESSED. The list is not used for a merge in this prompt.

### Points

1. List the review axes from the skill. Criterion: every axis has a quote.
2. Add a point about API anchors and the ban on invented names. Criterion: the point refers to pins 5.7.4 and 5.8.4.

## lead-programmer-03

- **Skill:** `ue-cpp-conventions`
- **Verb:** Compare
- **Place:** `.claude/skills/ue-cpp-conventions/SKILL.md`
- **Context:** The UE5_CPP_PROGRAMMER pack loads the procedure when the task concerns it. It does not add a fact. Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a comparison of the UCLASS, UPROPERTY, UFUNCTION, and GC-safe pointer conventions from the skill with the pin documentation. Out of scope is rewriting game code and changing the naming convention in project.yaml.
- **Input:** .claude/skills/ue-cpp-conventions/SKILL.md, .claude/skills/ue5-cpp-programmer/SKILL.md, and docs/engine-reference/unreal/VERSION.md.
- **Success criterion:** Mismatches are a list with quotes. A lack of confirmation in the pin source gives NOT SOURCEABLE. No project source file was changed.

### Points

1. List the reflection-macro rules from the conventions skill. Criterion: every rule has a quote.
2. Mark rules that the pin documentation does not confirm. Criterion: they are not recommended for enforcement as an engine fact.

## lead-programmer-04

- **Skill:** `tech-debt`
- **Verb:** List
- **Place:** `.claude/skills/tech-debt/SKILL.md`
- **Context:** A journal, a three-level report, a chat, and a proposal in a gap are not truth until the directorate writes them into PROJECT_TRUTH.md and approves the summary.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the way of marking technical debt according to the skill tech-debt, without writing it into PROJECT_TRUTH.md. Out of scope is approving the project truth, deleting code, and silent "cleanup" without consent.
- **Input:** .claude/skills/tech-debt/SKILL.md, production/gaps/_TEMPLATE.md, and PROJECT_TRUTH.md as the fact boundary.
- **Success criterion:** The procedure records debt as a gap or a skill entry, not as a new fact in PROJECT_TRUTH.md. This prompt does not edit the project truth and deletes nothing.

### Points

1. List the fields the skill requires when recording debt. Criterion: the list comes from the skill.
2. Confirm that such a record does not change PROJECT_TRUTH.md. Criterion: the report contains that ban and points to a gap or the journal as the working place.

## lead-programmer-05

- **Skill:** `ue5-cpp-programmer`
- **Verb:** Confirm
- **Place:** `docs/PROMPTY.md`
- **Context:** Scripts and Live Coding compilation ask the user. Auto-approve stays off.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation that the UE5_CPP_PROGRAMMER procedure and the record in docs/PROMPTY.md hold C++ compilation until the choice of engine line 5.7.4 or 5.8.4 and until consent for a script. Out of scope is starting UBT, Live Coding, and moving a Blueprint.
- **Input:** docs/PROMPTY.md, .claude/skills/ue5-cpp-programmer/SKILL.md, and PROJECT_TRUTH.md.
- **Success criterion:** The verdict quotes the hold on compilation and auto-approve being off. No build was started in this run.

### Points

1. Collate the sentences about consent for a script from PROMPTY.md and from the project truth. Criterion: both sources are quoted.
2. Mark in the skill the steps that would start compilation. Criterion: those steps stay unexecuted without consent.

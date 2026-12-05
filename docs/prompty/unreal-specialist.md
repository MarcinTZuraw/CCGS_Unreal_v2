# Prompts for agent `unreal-specialist`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## unreal-specialist-01

- **Skill:** `ue-cpp-project-context`
- **Verb:** Arrange
- **Place:** `.claude/skills/ue-cpp-project-context/SKILL.md`
- **Context:** The only approved version of the project state is in PROJECT_TRUTH.md. The prompt does not add sectors, text, or assets of the P.P. game.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the scope of the project-context document described in the skill ue-cpp-project-context, composed only of facts that already stand in PROJECT_TRUTH.md and in project.yaml, without scanning the P.P. game and without adding sectors. Out of scope is creating facts, a read from outside the set as project truth, and approving the summary.
- **Input:** .claude/skills/ue-cpp-project-context/SKILL.md, PROJECT_TRUTH.md, project.yaml, and docs/engine-reference/unreal/VERSION.md.
- **Success criterion:** The context outline has only fields that can be filled with existing sentences. Empty fields are a gap or NOT ASSESSED. The document is not announced as project truth and does not contain an engine install path.

### Points

1. List the context fields required by the skill. Criterion: the list comes from the skill.
2. For each field, indicate the source sentence or the lack of one. Criterion: a field without a source is not filled with a guess.

## unreal-specialist-02

- **Skill:** `ue5-cpp-programmer`
- **Verb:** Verify
- **Place:** `docs/PROMPTY.md`
- **Context:** When a plan moves to C++, the Blueprint stays untouched. What cannot be moved is marked. Compilation waits for the choice of engine line and for consent for a script. Consent stays off.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the procedure for moving a plan to C++ in the skill ue5-cpp-programmer against the records in docs/PROMPTY.md. Out of scope is editing a Blueprint, starting UBT, and moving the whole project with one command.
- **Input:** docs/PROMPTY.md, .claude/skills/ue5-cpp-programmer/SKILL.md, and .claude/skills/ue-bp-cpp-boundary/SKILL.md as a read of the boundary, without an edit.
- **Success criterion:** The procedure repeats three rules: the Blueprint untouched, the rest marked, compilation waits. In this run nothing was compiled and the graph was not changed.

### Points

1. Collate the skill steps with the three rules from PROMPTY.md. Criterion: every rule has a quote and a counterpart in the procedure, or a marked lack.
2. Mark the compilation steps as unexecuted without consent and without the choice of line 5.7.4 or 5.8.4. Criterion: those steps do not start.

## unreal-specialist-03

- **Skill:** `setup-engine`
- **Verb:** Confirm
- **Place:** `docs/engine-reference/unreal/VERSION.md`
- **Context:** The two fully supported engines are Unreal Engine 5.7.4 and Unreal Engine 5.8.4. The project picks one line. Engine install paths are not recorded in the repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation of the pins and of the place where the line is chosen in VERSION.md, ENGINE-COMPATIBILITY.md, and project.yaml, and that the engine root is indicated by UE_ROOT, UE_ROOT_5_7, UE_ROOT_5_8, --ue-root, or a local file, without writing it into the repository. Out of scope is writing a path into project.yaml and changing the chosen line.
- **Input:** docs/engine-reference/unreal/VERSION.md, docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md, project.yaml, tools/ue_engine_path.py, and .claude/skills/setup-engine/SKILL.md.
- **Success criterion:** The verdict quotes both pins and one chosen line. The report does not contain a new install path written into the repository. project.yaml is not changed.

### Points

1. Quote the pins and the field engine.version. Criterion: the values agree or the mismatch is named.
2. List the allowed ways to indicate the engine root from tools/ue_engine_path.py or from a project.yaml comment, without quoting the user's local path. Criterion: no concrete disk path enters the report as a new repository fact.

## unreal-specialist-04

- **Skill:** `ue-build-package`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-build-package/SKILL.md`
- **Context:** Scripts and Live Coding compilation ask the user. Auto-approve stays off. Binaries are absent.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only marking, in the skill ue-build-package, the Live Coding, cook, and packaging steps that start a process and therefore ask for consent. Out of scope is starting those processes, packaging the game, and using `-nullrhi`.
- **Input:** .claude/skills/ue-build-package/SKILL.md and docs/PROMPTY.md.
- **Success criterion:** Every step that starts UBT, UAT, Live Coding, or the editor is marked as waiting for consent. In this run none of them starts. If a step is windowless, the note has `-RenderOffScreen`.

### Points

1. List the skill steps that start an engine process. Criterion: the list has quotes.
2. Mark auto-approve as off. Criterion: no step is described as self-starting.

## unreal-specialist-05

- **Skill:** `ue-navigating-engine-source`
- **Verb:** Locate
- **Place:** `docs/engine-reference/unreal/deprecated-apis.md`
- **Context:** An API name that is absent from the pin documentation and that the engine headers do not confirm stays NOT SOURCEABLE and does not come from memory.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the way to locate confirmation of an API name, first in docs/engine-reference, including deprecated-apis.md, and then — after consent — in the headers of both pins 5.7.4 and 5.8.4. Out of scope is guessing from memory, copying engine sources into the repository, and compilation.
- **Input:** docs/engine-reference/unreal/deprecated-apis.md, docs/engine-reference/unreal/VERSION.md, .claude/skills/ue-navigating-engine-source/SKILL.md, and tools/ue_engine_path.py.
- **Success criterion:** The procedure has a source order and the verdicts CONFIRMED, obsolete, NOT SOURCEABLE, or NOT ASSESSED when there is no consent for the headers. An install path is not written into the repository. No name is invented.

### Points

1. List the search order from the skill and from deprecated-apis.md. Criterion: the set documentation comes before the headers, and the headers come before memory.
2. Describe the verdict when a name is only on one pin. Criterion: that case is not described as shared by both lines.

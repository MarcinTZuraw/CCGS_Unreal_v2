# Prompts for agent `network-programmer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## network-programmer-01

- **Skill:** `ue-iris-replication`
- **Verb:** Verify
- **Place:** `.claude/skills/ue-iris-replication/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the description of enabling Iris from the skill, including SetupIrisSupport, bUseIris, and net.Iris.UseIrisReplication, and the conclusion that Iris is on the engine_plugins list, and that enabling it in the game project is a change of .uproject and of configuration with a lock and consent. Out of scope is enabling the plugin, changing .uproject, and a network-movement test.
- **Input:** .claude/skills/ue-iris-replication/SKILL.md, project.yaml, docs/engine-reference/unreal/modules/networking.md, and docs/engine-reference/unreal/PLUGINS.md.
- **Success criterion:** Every identifier has a source or NOT SOURCEABLE on both pins. The report states that Iris does not stand on the allowed-plugin list. No plugin was enabled.

### Points

1. List from the skill the Iris activation steps and the API and console names. Criterion: every name has a quote.
2. Compare them with the engine_plugins list. Criterion: every activation step has an entry that Iris is on the list, and a change of .uproject and of the configuration files waits for a lock and consent.

## network-programmer-02

- **Skill:** `ue-replication-audit`
- **Verb:** Arrange
- **Place:** `.claude/skills/ue-replication-audit/SKILL.md`
- **Context:** Multiplayer from the notes about prompts is not a project mechanic. A live test of the P.P. game takes place outside this repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the network-side audit checklist: actor ownership, authority, RPC rules, relevancy, and dormancy, without an OnRep property card and without treating the lack of game code in this repository as PASS. Out of scope is writing exploits, a penetration test, and an audit of code outside the repository as a success.
- **Input:** .claude/skills/ue-replication-audit/SKILL.md, docs/engine-reference/unreal/modules/networking.md, and the statement from the project truth that this game is not in this repository.
- **Success criterion:** The checklist is measurable. When the game Source/ is missing, the set verdict is NOT ASSESSED, not PASS. The report does not contain an attack procedure.

### Points

1. List the audit axes from the skill. Criterion: every axis has a question and a criterion.
2. Record the missing-code rule: a missing game Source/ tree gives NOT ASSESSED. Criterion: that rule is in the list and is not skipped.

## network-programmer-03

- **Skill:** `ue-mover`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-mover/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking the status of the Mover plugin or system described in the skill (including experimental character, if the skill or the pin documentation says so) and the conclusion that Mover is not enabled and is not an approved mechanic. Out of scope is enabling the plugin and integrating character movement.
- **Input:** .claude/skills/ue-mover/SKILL.md, project.yaml, docs/engine-reference/unreal/PLUGINS.md, and docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md.
- **Success criterion:** The report quotes the status from an existing source or gives NOT SOURCEABLE. Mover is not presented as a project mechanic. The plugin list was not changed.

### Points

1. Read the Mover status in the skill and in the pin documentation. Criterion: the status has a quote or NOT SOURCEABLE separately for 5.7.4 and 5.8.4.
2. Mark the skill steps that require an enabled plugin. Criterion: every such step has a plugin name and a status: on the engine_plugins list (Mover is on the list) or blocked pending a user decision.

## network-programmer-04

- **Skill:** `ue-debugging-techniques`
- **Verb:** List
- **Place:** `docs/engine-reference/unreal/modules/networking.md`
- **Context:** The HTTP server of the UnrealClaude plugin is http://localhost:3000 and works with the editor open, when the plugin is in the project; its sources are not in the set now. This is not a multiplayer mechanic of the project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the network and replication diagnosis tools available in the skill ue-debugging-techniques and in modules/networking.md, without starting the editor without consent and without tests on machines outside the agreed local environment. Out of scope is scanning foreign hosts and attack procedures.
- **Input:** docs/engine-reference/unreal/modules/networking.md and .claude/skills/ue-debugging-techniques/SKILL.md.
- **Success criterion:** The list of commands and logs comes from the sources. Every editor start waits for consent and uses `-RenderOffScreen`. The report does not contain exploit steps.

### Points

1. List from both files the means of diagnosing replication and the network. Criterion: every name has a quote or NOT SOURCEABLE.
2. Separate a read from a run. Criterion: a run stays unexecuted without consent.

## network-programmer-05

- **Skill:** `security-audit`
- **Verb:** Collate
- **Place:** `.claude/skills/security-audit/SKILL.md`
- **Context:** CCGS is a local development tool. Multiplayer from the notes about prompts is not a project mechanic.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the defensive checklist from the skill security-audit in the network part: RPC authority, input validation, data exposure. Out of scope are attack procedures, PoCs, exploits, and testing systems that the user did not indicate as their own.
- **Input:** .claude/skills/security-audit/SKILL.md and SECURITY.md (in scope and out of scope).
- **Success criterion:** The list is defensive: a question, an expected state, a criterion. There are no attack-reproduction steps. When network code is missing, the verdict is NOT ASSESSED.

### Points

1. List from the skill the vectors related to the network, the save, and input. Criterion: every vector has the form of a check, not the form of an attack.
2. Reject anything that looks like an exploit instruction. Criterion: such steps are not in the report.

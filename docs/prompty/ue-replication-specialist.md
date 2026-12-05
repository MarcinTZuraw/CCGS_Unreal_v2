# Prompts for agent `ue-replication-specialist`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## ue-replication-specialist-01

- **Skill:** `ue-replication-audit`
- **Verb:** Draft
- **Place:** `.claude/skills/ue-replication-audit/SKILL.md`
- **Context:** This game is not in this repository. The live test happens on that computer. This file does not receive sectors or assets from that game.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the replicated-property control card from the skill ue-replication-audit: DOREPLIFETIME or the pin equivalent, OnRep functions, replication conditions, and the property type, without the RPC and relevancy axes written up separately and without treating missing game code as PASS. Out of scope are exploits, enabling Iris, and copying the P.P. game into this repository.
- **Input:** .claude/skills/ue-replication-audit/SKILL.md, docs/engine-reference/unreal/modules/networking.md, and PROJECT_TRUTH.md.
- **Success criterion:** The control list is measurable. The set verdict when the game Source/ is missing is NOT ASSESSED. The report does not contain an attack procedure and does not enable plugins.

### Points

1. List the audit axes from the skill. Criterion: every axis has a question and a criterion.
2. Record the rule for missing game code in the set. Criterion: it is not omitted and it does not give PASS.

## ue-replication-specialist-02

- **Skill:** `ue-replication-audit`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-replication-audit/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision. Iris is on the list.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking, in the skill ue-replication-audit, the places that assume Iris is enabled, the push model, or another network condition that is not entered on the plugin list. Out of scope is enabling Iris and changing .uproject.
- **Input:** .claude/skills/ue-replication-audit/SKILL.md, .claude/skills/ue-iris-replication/SKILL.md, and project.yaml.
- **Success criterion:** Every step that depends on a plugin outside the engine_plugins list is marked as blocked, and an Iris step has an entry that a .uproject change waits for a lock and consent. The engine_plugins list was not changed.

### Points

1. Search the skill for mentions of Iris, the push model, and required plugins. Criterion: every hit has a quote.
2. Assign them the status blocked when the list is empty. Criterion: no such step is recommended for execution now.

## ue-replication-specialist-03

- **Skill:** `ue-iris-replication`
- **Verb:** Compare
- **Place:** `docs/engine-reference/unreal/modules/networking.md`
- **Context:** The Iris skill gives Beta on 5.7 and production readiness for licensees according to the 5.8 notes. The project plugin lists are empty.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a comparison of the Iris status on pin 5.7.4 and on pin 5.8.4 in the skill ue-iris-replication and in modules/networking.md, without enabling the plugin. Out of scope is SetupIrisSupport in the project and a movement test.
- **Input:** docs/engine-reference/unreal/modules/networking.md, .claude/skills/ue-iris-replication/SKILL.md, docs/engine-reference/unreal/PLUGINS.md, and docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md.
- **Success criterion:** The status table has a source or NOT SOURCEABLE for both pins. The conclusion does not enable Iris. A mismatch between the skill and the documentation is a list.

### Points

1. List the claims about the Iris status from each source. Criterion: each has a pin and a quote.
2. Stop before the activation steps. Criterion: those steps are blocked by an empty plugin list.

## ue-replication-specialist-04

- **Skill:** `ue-iris-replication`
- **Verb:** Verify
- **Place:** `.claude/skills/ue-iris-replication/SKILL.md`
- **Context:** An API or a console variable that cannot be confirmed in the pin documentation or in the engine headers stays NOT SOURCEABLE and does not come from memory.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only verification of the identifiers SetupIrisSupport, bUseIris, and net.Iris.UseIrisReplication in the set documentation and, after consent, in the engine headers. Out of scope is enabling Iris, guessing flags, and writing the engine path into the repository.
- **Input:** .claude/skills/ue-iris-replication/SKILL.md, docs/engine-reference/unreal/modules/networking.md, and tools/ue_engine_path.py, without starting the editor.
- **Success criterion:** Each of the three identifiers has CONFIRMED or NOT SOURCEABLE on 5.7.4 and on 5.8.4. Lack of consent to read the headers is not replaced by memory. Iris is not enabled.

### Points

1. Search for the three identifiers in the set documentation. Criterion: every search has the result found or not found.
2. If the documentation is not enough and there is no consent for the headers, record NOT ASSESSED or NOT SOURCEABLE. Criterion: a confident verdict from memory does not appear.

## ue-replication-specialist-05

- **Skill:** `ue-replication-audit`
- **Verb:** List
- **Place:** `PROJECT_TRUTH.md`
- **Context:** P.P. is that game. It lies only on the user's computer. That project is not in this repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the replication-audit verdict rule when the set repository has neither Source/ nor Content/ of that game: how to record NOT ASSESSED and what not to carry over from the user's computer. Out of scope is copying the P.P. game into this repository and a live audit pretending to be PASS.
- **Input:** PROJECT_TRUTH.md, docs/PROMPTY.md, and .claude/skills/ue-replication-audit/SKILL.md.
- **Success criterion:** The rule text is unambiguous: a missing game tree in the set gives NOT ASSESSED. The prompt does not copy P.P. files and does not announce the audit as passed.

### Points

1. Quote the sentences about where the game is from PROJECT_TRUTH.md. Criterion: the quote must not contain data from outside the set.
2. Record the form of the audit verdict when code is missing. Criterion: it is NOT ASSESSED and not PASS.

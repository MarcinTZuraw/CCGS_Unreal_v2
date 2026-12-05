# Prompts for agent `security-engineer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## security-engineer-01

- **Skill:** `security-audit`
- **Verb:** Search
- **Place:** `SECURITY.md`
- **Context:** High weight covers hooks that run malicious or undisclosed shell commands on the user's machine, and undisclosed network calls.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a read of the scripts in .claude/hooks for undocumented commands and network calls, according to SECURITY.md and the skill security-audit. Out of scope is changing hooks, disabling safeguards, exploits, and testing foreign hosts.
- **Input:** SECURITY.md, the directory .claude/hooks, and .claude/skills/security-audit/SKILL.md.
- **Success criterion:** Every hook has a short description of what it does and a verdict: documented, needs explanation, or NOT ASSESSED when the file cannot be read. No hook was changed. The report does not contain an attack instruction.

### Points

1. List the files in .claude/hooks. Criterion: the list is complete relative to the directory.
2. Mark network calls and commands that are not described in a comment or in SECURITY.md. Criterion: every such fragment has a path and a quote, without a "fix" in this prompt.

## security-engineer-02

- **Skill:** `security-audit`
- **Verb:** Mark
- **Place:** `SECURITY.md`
- **Context:** High weight covers skills or agents that exfiltrate environment variables, API keys, or secrets.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking, in skill and agent definitions, the places that read environment variables, keys, or secrets, or that tell someone to write them into the repository. Out of scope is printing secret values, copying keys, and bypassing an access refusal.
- **Input:** SECURITY.md, and selected files in .claude/skills and .claude/agents indicated as the audit scope, without reading the contents of the user's secret files.
- **Success criterion:** The hit list quotes a path and a data kind, not a secret value. The verdict does not contain keys. No secret file was copied into the report.

### Points

1. Search the set's definition files for references to keys, tokens, and environment variables. Criterion: every hit has a path, without a secret value.
2. Mark places that would tell someone to write a key into the repository or into a log. Criterion: those places have the status concerns and are not "fixed" by writing an example key.

## security-engineer-03

- **Skill:** `security-audit`
- **Verb:** Verify
- **Place:** `SECURITY.md`
- **Context:** Vulnerability reports must not be published through public GitHub issues. The document still has a contact placeholder that must be filled before sale.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the consistency of SECURITY.md: the ban on public issues, the expected response times, the High and Medium scope, out of scope, and whether the contact is still a placeholder. Out of scope is publishing a report, changing the policy without a decision, and testing a vulnerability live.
- **Input:** SECURITY.md and .claude/skills/security-audit/SKILL.md.
- **Success criterion:** The report quotes the ban on public issues and marks the contact placeholder as a documentation gap, not as an address. The High and Medium scope is summarized without adding new attack classes.

### Points

1. List the report path and the times from the document. Criterion: every number and every ban has a quote.
2. Mark an unfilled contact. Criterion: no address is invented and none is reported publicly.

## security-engineer-04

- **Skill:** `security-audit`
- **Verb:** List
- **Place:** `.claude/skills/security-audit/SKILL.md`
- **Context:** Multiplayer from the notes about prompts is not a project mechanic. CCGS is a local development tool.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a defensive list of save, RPC, authority, and input-validation controls before any multiplayer, according to the skill security-audit. Out of scope are attack procedures, PoCs, exploits, and tests on systems that are not the user's indicated project.
- **Input:** .claude/skills/security-audit/SKILL.md, SECURITY.md, and docs/engine-reference/unreal/modules/networking.md.
- **Success criterion:** The list has the form of a question and an expected state. It does not contain attack-reproduction steps. When network code is missing in this repository, the set verdict is NOT ASSESSED.

### Points

1. List the defensive controls from the skill in the save and network part. Criterion: every control has a success criterion.
2. Remove from the report every formulated attack step, if one appeared in a draft. Criterion: the final version has no exploit procedure.

## security-engineer-05

- **Skill:** `security-audit`
- **Verb:** Compare
- **Place:** `.claude/security/protected-paths.txt`
- **Context:** The responsibility boundaries in boundaries.json say what must not be touched alone. Every attempt, including a stopped one, lands on the impact board.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a comparison of the protected-path lists in .claude/security/protected-paths.txt, production/team/protected-paths.txt, and the rules in production/team/boundaries.json. Out of scope is changing those lists, bypassing blocks, and editing protected paths.
- **Input:** .claude/security/protected-paths.txt, production/team/protected-paths.txt, and production/team/boundaries.json.
- **Success criterion:** The path table shows: present in both lists, only in one, or follows from boundaries.json. Mismatches are a list, not a silent sync. No protected path was changed.

### Points

1. Read both lists and the paths from the boundaries.json rules. Criterion: the sources are quoted separately.
2. List the mismatches. Criterion: every mismatch has both sides and is not "fixed" in this prompt.

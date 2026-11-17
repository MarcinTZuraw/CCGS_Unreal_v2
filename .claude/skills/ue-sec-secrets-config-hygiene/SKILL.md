---
name: ue-sec-secrets-config-hygiene
description: "MUST use when a service credential (online backend, analytics key, HTTP token, plugin API key) is needed by the game or tools: environment variables or untracked local files, placeholders in committed ini, secret scans before commit."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [security-engineer, devops-engineer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [build/devops]
  content_kinds: [config]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["secrets", "API key", "DefaultEngine.ini", "environment variable", "project.local.yaml", "secret scan"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Security: keeping API keys and service secrets out of config, logs and the repository

Unreal config files are committed and packaged, so anything written in `Config/Default*.ini` ends up in git and in the shipped build. Credentials belong in places that are neither.

## Engine facts used (checked on both pins)

- `FPlatformMisc::GetEnvironmentVariable` reads environment variables (both pins).
- Ini layering: `Config/Default*.ini` (committed, packaged) vs `Saved/Config` (per machine).
- CCGS pattern: `project.local.yaml` for machine-local values (untracked).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A plugin or service asks for a key.
- A key is found in a diff, log or packaged ini.

## When not to use

pak keys (`ue-sec-pak-signing-encryption`), EOS settings specifics (`ue-onlgeo-eos-setup`).

## Workflow

1. Classify the value: public identifier (may ship) or secret (must not ship or be committed).
2. For secrets, read them at runtime or build time from an environment variable or an untracked local file; commit only a placeholder such as `<SERVICE_API_KEY>`.
3. Make sure logs never print the value; mask it in any log statement.
4. Run a secret scan over the diff and the packaged `Config` folder before commit and before release.
5. If a secret leaked, revoke and rotate it first, then clean up; history rewrite needs approval.

## Verify

- Secret-scan output with zero findings for the diff and the packaged config.
- A run log showing the service works with the value from the environment.

## Gotchas

- Values in `Default*.ini` are packaged into the build.
- Crash reports and logs may include command lines with secrets.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `security-audit`
- `ue-onlgeo-eos-setup`
- `vsc-ue-descriptors-json-yaml-ini`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a service credential is needed or found in the project. Do NOT use it for: pak keys (`ue-sec-pak-signing-encryption`), EOS settings specifics (`ue-onlgeo-eos-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Classify each value.
3. Load secrets from env or untracked files; placeholders in git.
4. Mask in logs.
5. Scan diff and packaged config.
6. Revoke and rotate leaks first.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit real secrets, even temporarily.
- NEVER pass secrets on the command line of shipped builds.
- NEVER print secrets in logs or evidence lines.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the classification list, the scan output, and the env-based run log (value masked).
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Values classified
- [ ] Placeholders only in git
- [ ] Logs masked
- [ ] Scan clean
- [ ] Leak procedure known

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: not pin-specific; check plugin settings classes for fields that save into Default ini.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

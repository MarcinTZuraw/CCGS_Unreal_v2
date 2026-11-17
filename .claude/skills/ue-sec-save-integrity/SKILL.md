---
name: ue-sec-save-integrity
description: "MUST use when save files must resist editing or corruption: USaveGame via SaveGameToMemory, a checksum or keyed hash (FSHA1/FSHA256Signature), version fields, safe failure, and server authority for anything competitive."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [security-engineer, gameplay-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "own CCGS role skill for UE 5.7.4 and 5.8.4; written from scratch, identifiers checked on both pins"
license: "wlasny_PP"
metadata:
  source_plugins: []
  plugin_licence: nie_dotyczy
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [cpp]
  engine_574: "identifiers checked on 5.7.4; workflow NOT ASSESSED until run"
  engine_584: "identifiers checked on 5.8.4; workflow NOT ASSESSED until run"
  trigger_keywords: ["save game", "tampering", "SaveGameToMemory", "checksum", "FSHA1", "save integrity"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Security: detecting tampered save games (checksums, versioning, server authority)

Local saves can always be edited by the player. A checksum detects corruption and casual edits; anything that matters competitively must live on a server. This skill sets that boundary and the checks.

## Engine facts used (checked on both pins)

- `UGameplayStatics::SaveGameToMemory` / `LoadGameFromMemory` / `SaveGameToSlot` and `USaveGame` (both pins).
- `FSHA1::HashBuffer` and `FSHA256Signature` in Core (both pins).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A single-player save must detect corruption.
- A leaderboard or economy value is stored locally.

## When not to use

save system design (`ue-cpp-savegames`, `disc-save-systems`), network cheats (`ue-sec-server-rpc-validation`).

## Workflow

1. Decide which values are authoritative on a server (currency, ranked progress) and keep them out of local saves.
2. Serialise the `USaveGame` to memory, add a version field and a hash of the bytes, then write.
3. On load, check version and hash; on mismatch, keep the old file, report a clear error and offer a backup; never crash.
4. Write tests: edited byte, truncated file, older version.

## Verify

- Test log with the three tamper cases detected and handled.

## Gotchas

- A key compiled into the game can be extracted; a hash only raises the effort.
- Changing the save struct without a version breaks old saves.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `security-audit`
- `plugin-narrativeinventory-save-load`
- `ue-sec-server-rpc-validation`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when save files must detect tampering or corruption. Do NOT use it for: save system design (`ue-cpp-savegames`, `disc-save-systems`), network cheats (`ue-sec-server-rpc-validation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Mark server-authoritative values.
3. Serialise with version and hash.
4. Verify on load and fail safely.
5. Test edit, truncation and old version.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat local save checks as protection for competitive data.
- NEVER delete a player save on a failed check.
- NEVER crash on a malformed save.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the test log of the tamper cases on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Authority boundary set
- [ ] Version and hash written
- [ ] Safe failure
- [ ] Tamper tests

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `SaveGameToMemory` output format can change between engine versions; keep the version field and test loading saves from the other pin.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

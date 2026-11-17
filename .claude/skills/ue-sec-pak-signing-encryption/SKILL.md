---
name: ue-sec-pak-signing-encryption
description: "MUST use when shipping builds need pak/IoStore signing or encryption: UCryptoKeysSettings (bEnablePakSigning, bEncryptPakIndex, bEncryptUAssetFiles, bEncryptAllAssetFiles), key storage outside git, and verifying the packaged output."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [security-engineer, devops-engineer, release-manager]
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
  trigger_keywords: ["pak signing", "pak encryption", "Crypto.ini", "UCryptoKeysSettings", "bEnablePakSigning", "bEncryptPakIndex", "IoStore"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS role skill (`wlasny_PP`), written from scratch on 2026-11-17 for UE 5.7.4 and 5.8.4. Every engine identifier named below was checked in the C++/config sources of both installed engines (identifier check 2026-11-17, not a live run). Topic list only from the project's agent roster; no third-party text copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Security: pak/IoStore signing and encryption keys (Crypto settings) without leaking keys

Signing detects modified pak files; encryption makes casual extraction harder. Neither is anti-cheat. The keys are secrets, so the main work is keeping them out of the repository while the build machine can still use them.

## Engine facts used (checked on both pins)

- `UCryptoKeysSettings` (CryptoKeys plugin, both pins): `EncryptionKey`, `bEncryptPakIndex`, `bEncryptUAssetFiles`, `bEncryptAllAssetFiles`, `bEnablePakSigning`, signing key fields (`SigningPublicExponent`, ...).
- Settings are stored in the project `Config/DefaultCrypto.ini` by the Project Settings > Crypto page.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

## When to use

- A release build must be signed or encrypted.
- A key may have been committed.

## When not to use

packaging basics (`ue-build-package`), secrets in other config (`ue-sec-secrets-config-hygiene`), anti-cheat services.

## Workflow

1. Decide what is needed: signing (tamper detection) and/or encryption (index, uasset, all assets); record why.
2. Generate keys on the build machine through the Crypto settings page; keep the resulting crypto ini out of git (ignore it or keep it in a secure store) and inject it in CI.
3. Enable the chosen flags and package a Shipping build with the active pin.
4. Verify the output: the packaging log reports signing/encryption, and the build refuses a modified pak in a test copy.
5. Rotate keys if they ever reached git history; history rewrite needs the project owner's approval.

## Verify

- Packaging log lines showing signing/encryption on the active pin.
- Tamper test result on a copy of the build.
- `git log -- Config/DefaultCrypto.ini` shows no key content.

## Gotchas

- Encryption keys ship inside the executable; they slow extraction but do not stop a determined attacker.
- Encrypting all assets increases load time.
- Different keys per platform need separate config layers.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References


## Related skills

- `ue-build-package`
- `security-audit`
- `ue-sec-secrets-config-hygiene`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when pak/IoStore signing or encryption is configured or reviewed. Do NOT use it for: packaging basics (`ue-build-package`), secrets in other config (`ue-sec-secrets-config-hygiene`), anti-cheat services.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record the signing/encryption decision.
3. Generate keys and keep the crypto ini out of git.
4. Enable flags and package Shipping.
5. Verify log and tamper test.
6. Rotate leaked keys with approval.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); cite the engine source path or a versioned Epic doc, or report NOT SOURCEABLE.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit encryption or signing keys.
- NEVER describe pak encryption as anti-cheat.
- NEVER rewrite git history to remove a key without explicit approval.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the packaging log, the tamper test, and proof the key file is not tracked.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Decision recorded
- [ ] Keys out of git
- [ ] Shipping build packaged
- [ ] Log and tamper verified
- [ ] Rotation plan

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Identifiers used here were found in the installed 5.7.4 source tree (identifier check 2026-11-17). The workflow has not been run in a project yet: result NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Same identifiers found in the installed 5.8.4 source tree (identifier check 2026-11-17); workflow NOT ASSESSED until run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: IoStore containers (`.utoc/.ucas`) are signed/encrypted through the same settings; verify both pak and container files.
- 5.8.4: no difference found for the identifiers used here; re-check after engine hotfixes.

### 8. Sources

- Own CCGS role skill, provenance `wlasny_PP`; written from scratch. Identifiers checked in the installed 5.7.4 and 5.8.4 engine source trees (2026-11-17).
<!-- skill-contract:end -->

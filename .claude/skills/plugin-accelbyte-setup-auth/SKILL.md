---
name: plugin-accelbyte-setup-auth
description: "Use when a 5.7 project uses AccelByte Gaming Services: BaseUrl/Namespace per environment, game-client credentials vs server ClientSecret (server only), ABServerOauth2 LoginWithClientCredentials on servers, keys outside the repo."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, security-engineer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AccelByteUe4Sdk (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AccelByteUe4Sdk]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, devops]
  content_kinds: [config, cpp]
  engine_574: "plugin installed (28.5.2); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["AccelByte", "AGS", "ClientSecret", "namespace", "IAM login", "server credentials"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AccelByteUe4Sdk`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AccelByte SDK: environment config, client vs server credentials and login

AccelByte separates game clients from servers. Client builds use public client IDs; the server client secret lives only on servers and in CI secrets.

## What the plugin contains (read-only analysis)

- Settings fields `ClientId`, `ClientSecret`, `Namespace`, `PublisherNamespace`, `BaseUrl`; `ABServerOauth2` (`LoginWithClientCredentials`, `ForgetAllCredentials`, `GetJwks`); `ABServerDSM` (`RegisterServerToDSM`, `SendShutdownToDSM`).
- Module `AccelByteUe4Sdk` (Win64, Linux). Settings classes `AccelByteBaseSettings`, `AccelByteSettings`, `AccelByteServerSettings` with `ClientId`, `ClientSecret`, `Namespace`, `PublisherNamespace`, `BaseUrl`. Blueprint wrappers `Blueprints/AB*.h` (client) and `ABServer*.h` (server). Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | AccelByte Unreal Engine SDK 28.5.2 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: AccelByte Unreal Engine SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- A project uses AccelByte for backend services.

## When not to use

gameplay services (`plugin-accelbyte-services`), EOS (`ue-onlgeo-eos-setup`).

## Workflow

1. Create one environment block per stage (dev, cert, prod) with placeholders `<AB_CLIENT_ID>`, `<AB_SERVER_SECRET>`.
2. Use a public/confidential split: no `ClientSecret` in client builds.
3. Load server secrets from environment variables on dedicated servers.
4. Log in servers with client credentials and register with DSM.
5. Grep packaged client builds for the secret name.

## Verify

- Grep log, server login log.

## Gotchas found in the plugin

- Mixing server settings into client ini leaks secrets.
- Wrong namespace silently targets another environment.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1/` (read-only; never copied into the project)

## Related skills

- `ue-sec-secrets-config-hygiene`
- `plugin-accelbyte-services`
- `ue-onlgeo-oss-vs-online-services`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AccelByte is configured. Do NOT use it for: gameplay services (`plugin-accelbyte-services`), EOS (`ue-onlgeo-eos-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Create one environment block per stage (dev, cert, prod) with placeholders `<AB_CLIENT_ID>`, `<AB_SERVER_SECRET>`.
3. Use a public/confidential split.
4. Load server secrets from environment variables on dedicated servers.
5. Log in servers with client credentials and register with DSM.
6. Grep packaged client builds for the secret name.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); AccelByte Unreal Engine SDK is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship `ClientSecret` in client builds.
- NEVER commit environment secrets.
- NEVER point dev builds at prod namespaces.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: grep and login logs on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Environment blocks
- [ ] Client/server split
- [ ] Server env secrets
- [ ] DSM registration
- [ ] Release grep

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | AccelByte Unreal Engine SDK 28.5.2 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Untitledc3f779657accV1/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: AccelByte Unreal Engine SDK is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: AccelByte SDK 28.5.2 installed.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AccelByteUe4Sdk tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

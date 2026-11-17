---
name: ue-onlgeo-auth-crossplay
description: "MUST use when identity/auth or cross-play flags must be proven with a CCGS_ONLGEO AUTH line: IOnlineIdentity / IAuth and sourced flags (bAllowCrossplay, EOS SteamTokenType). Never invent CommonUser or bUseCrossplay; never embed secrets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [security-engineer, network-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking / security (official identity and sourced cross-play identifiers). Complements `ue-onlgeo-eos-setup` (plugin/settings) and `ue-onlgeo-null-testing` (store-free login).

# Auth and official cross-play flags

EOS plugin enablement stays in `ue-onlgeo-eos-setup`. Store-free Null/Developer login stays in `ue-onlgeo-null-testing`. This skill proves official auth and sourced cross-play identifiers.

Official auth on both pins:

- OSS: `IOnlineIdentity`, `AutoLogin`, `Login`, `FOnlineAccountCredentials`, `ELoginStatus`
- Online Services: `IAuth`, and EOS translations in `EOSAuthLoginOptionsCommon` (`LoginCredentialsType::Developer`, `AccountPortal`, `PersistentAuth`, `ExchangeCode`, `ExternalAuth`, `Password` mapping to `EOS_ELoginCredentialType` / `EOS_LCT_*`)

Official cross-play identifiers (do not invent `bUseCrossplay`):

- `bAllowCrossplay`, `ECrossplayPreference`, `FPartyBeaconCrossplayPlatformMapping`, `ReservationDenied_CrossPlayRestriction` (OnlineSubsystemUtils party beacons / OnlineFramework party types)
- EOS settings category Crossplay Settings: `SteamTokenType`, `NintendoTokenType` on `UEOSSettings`

`UCommonUserSubsystem`, `UCommonUserInfo` and `ECommonUserLoginType` are absent from both official engine trees. Do not invent them. Do not confuse them with CommonUI `UCommonUserWidget`.

Never write real tokens, refresh tokens, ClientSecret or encryption keys into examples or logs. Placeholders only. `secrets_in_examples` must be 0.

Proof line:

`CCGS_ONLGEO AUTH pin=<5.7.4|5.8.4> login=<ok|fail> crossplay_flags=<int> secrets_in_examples=<0|1>`

FAIL if the line is missing, if `login` is `fail` when a login was required, if `secrets_in_examples` is not 0, or if CommonUser / `bUseCrossplay` was invented.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, perform IOnlineIdentity AutoLogin/Login or IAuth login (placeholders only) and record any sourced cross-play flags (bAllowCrossplay, ECrossplayPreference, SteamTokenType, NintendoTokenType). Emit CCGS_ONLGEO AUTH login=<ok|fail> crossplay_flags=<int> secrets_in_examples=0 and FAIL if a required login failed, secrets were written, or CommonUser / bUseCrossplay was invented.`
2. `Do not treat UCommonUserWidget as CommonUser.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official identity/auth or sourced cross-play flags must be proven with `CCGS_ONLGEO AUTH`. Do NOT use it for: EOS plugin enablement (`ue-onlgeo-eos-setup`), store-free Null/Developer hosts (`ue-onlgeo-null-testing`), or inventing CommonUser.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the active stack, the official auth interface, whether a login must succeed, and which sourced cross-play flags (if any) must be recorded.
3. Confirm `IOnlineIdentity` / `IAuth` and only sourced cross-play identifiers (`bAllowCrossplay`, `ECrossplayPreference`, `SteamTokenType`, `NintendoTokenType`, party-beacon cross-play types). Treat `bUseCrossplay` and CommonUser types as absent.
4. After a lock and "May I write this to [paths]?", perform the login or flag configuration with placeholders only. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO AUTH`. FAIL if a required login failed, if secrets were written into examples, or if CommonUser / `bUseCrossplay` was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UCommonUserSubsystem`, `ECommonUserLoginType` or `bUseCrossplay`.
- NEVER write real auth tokens, ClientSecret or encryption keys into examples, commits or logs.
- NEVER treat CommonUI `UCommonUserWidget` as CommonUser.
- NEVER pass `-nullrhi` when an editor/PIE host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the official auth interface, login result, sourced cross-play flag names (not secret values), `secrets_in_examples=0`, and a `CCGS_ONLGEO AUTH pin=... login=<ok|fail> crossplay_flags=... secrets_in_examples=0` line.
- FAIL if the line is missing, `login` is `fail` when a login was required, `secrets_in_examples` is not 0, or CommonUser / `bUseCrossplay` was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Auth used `IOnlineIdentity` or `IAuth`
- [ ] Cross-play work used only sourced identifiers (`bAllowCrossplay`, `ECrossplayPreference`, `SteamTokenType`, `NintendoTokenType`, or party-beacon types)
- [ ] `bUseCrossplay` and CommonUser types were not invented
- [ ] `secrets_in_examples=0`
- [ ] Required `login=ok` when a login was planned
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO AUTH` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `IOnlineIdentity`, `IAuth`, `bAllowCrossplay`, `ECrossplayPreference` and EOS `SteamTokenType` / `NintendoTokenType` were found. CommonUser types and `bUseCrossplay` were not found. A live store login was not executed in this staging pass, and no secret values were written into this skill. |
| 5.8.4 | The same auth and sourced cross-play identifiers are present. CommonUser remains absent. A live store login was not executed in this staging pass, and no secret values were written into this skill. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Developer/Null logins belong in `ue-onlgeo-null-testing` but may be the login used here if the plan says so.
- Both pins: never paste a refresh token into the proof line.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `IOnlineIdentity`, `FOnlineAccountCredentials`; `IAuth` / `EOSAuthLoginOptionsCommon`; `bAllowCrossplay`, `UEOSSettings` Crossplay Settings.

<!-- skill-contract:end -->

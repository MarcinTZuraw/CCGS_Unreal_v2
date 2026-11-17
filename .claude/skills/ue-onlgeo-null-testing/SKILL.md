---
name: ue-onlgeo-null-testing
description: "MUST use when online flows are tested without store accounts with a CCGS_ONLGEO NULLTEST line: OnlineSubsystemNull / OnlineServicesNull AutoLogin or EOS_LCT_Developer. Never require a store login; never embed secrets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, network-programmer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / networking (official Null services and Developer credential type). Complements `ue-onlgeo-eos-setup` and `ue-onlgeo-auth-crossplay`.

# Store-free online testing (Null and Developer auth)

This skill is the store-free test host. Official paths on both pins:

- Plugin `OnlineSubsystemNull` (`EnabledByDefault` true). Identity `AutoLogin` / `Login` on `OnlineIdentityNull` (`IOnlineIdentity`).
- Plugin `OnlineServicesNull` (`EnabledByDefault` false). `EOnlineServices::Null` with `GetServices`.
- For EOS without a store account: `EOS_ELoginCredentialType::EOS_LCT_Developer` and `LoginCredentialsType::Developer` (Developer Auth Tool). Official siblings include `EOS_LCT_AccountPortal`, `EOS_LCT_PersistentAuth`, `EOS_LCT_ExchangeCode`, `EOS_LCT_Password`, `EOS_LCT_ExternalAuth`. `EOS_LCT_DeviceCode` was not found; do not invent it.

Set `DefaultPlatformService=Null` or `DefaultServices` to Null as appropriate for the active stack. `store_account` must be 0: do not require Steam, Epic store, or console store credentials for this proof. Never write Dev Auth tool passwords, ClientSecret or tokens into examples. Placeholders only (`<DEV_AUTH_HOST>`, `<DEV_AUTH_ID>`).

Plugin `CommonUser` is absent; do not invent a CommonUser auto-login path.

Proof line:

`CCGS_ONLGEO NULLTEST pin=<5.7.4|5.8.4> subsystem=<Null|Developer> logins=<int> store_account=<0|1> secrets_in_examples=<0|1>`

FAIL if the line is missing, if `logins` is 0, if `store_account` is not 0, if `secrets_in_examples` is not 0, or if the unsupported `EOS_LCT_DeviceCode` or CommonUser was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, AutoLogin through OnlineSubsystemNull (or GetServices(EOnlineServices::Null), or EOS_LCT_Developer with placeholders <DEV_AUTH_HOST> / <DEV_AUTH_ID>). Emit CCGS_ONLGEO NULLTEST subsystem=<Null|Developer> logins=<int> store_account=0 secrets_in_examples=0 and FAIL if logins is 0, a store account was required, or secrets were written. Do not invent EOS_LCT_DeviceCode or CommonUser.`
2. `Do not use this run as a production EOS artifact proof.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when online flows must be tested without store accounts and emit `CCGS_ONLGEO NULLTEST`. Do NOT use it for: production EOS artifact setup (`ue-onlgeo-eos-setup`) or requiring a Steam/Epic store login.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: Null OSS, Null Online Services, or EOS Developer credentials, and the login count required without a store account.
3. Confirm `OnlineSubsystemNull` / `OnlineServicesNull` / `AutoLogin` and, if EOS Developer is used, `EOS_LCT_Developer` / `LoginCredentialsType::Developer`. Treat CommonUser as absent and `EOS_LCT_DeviceCode` as unusable (`EOS_LCT_DeviceCode` exists in the bundled EOS SDK header (`Engine/Source/ThirdParty/EOSSDK/SDK/Include/eos_auth_types.h`, both pins) but is documented there as "Not supported. Superseded by EOS_LCT_ExternalAuth").
4. After a lock and "May I write this to [paths]?", run the login with placeholders only. Do not require a store account. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO NULLTEST`. FAIL if `logins` is 0, if a store account was required, if secrets were written, or if absent types were invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER require a Steam, Epic store or console store account for this proof (`store_account` must be 0).
- NEVER use `EOS_LCT_DeviceCode` (present in the SDK header but marked not supported) or invent CommonUser auto-login.
- NEVER write Dev Auth passwords, ClientSecret or tokens into examples.
- NEVER pass `-nullrhi` when an editor/PIE host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the Null or Developer path used, login count, `store_account=0`, `secrets_in_examples=0`, and a `CCGS_ONLGEO NULLTEST pin=... subsystem=<Null|Developer> logins=... store_account=0 secrets_in_examples=0` line.
- FAIL if the line is missing, `logins` is 0, `store_account` is not 0, `secrets_in_examples` is not 0, or the unsupported `EOS_LCT_DeviceCode` or CommonUser was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Path was `OnlineSubsystemNull`, `OnlineServicesNull`, or `EOS_LCT_Developer` / `LoginCredentialsType::Developer`
- [ ] `logins>=1` and `store_account=0`
- [ ] `secrets_in_examples=0`
- [ ] `EOS_LCT_DeviceCode` (not supported) and CommonUser were not used
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO NULLTEST` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `OnlineSubsystemNull` (EBD true) exposes `AutoLogin`. `OnlineServicesNull` and `EOS_LCT_Developer` were found. CommonUser was not found; `EOS_LCT_DeviceCode` is in the EOS SDK header but marked not supported. A live Null login was not executed in this staging pass, and no secret values were written into this skill. |
| 5.8.4 | The same Null and Developer paths are present. CommonUser remains absent; `EOS_LCT_DeviceCode` stays marked not supported in the SDK header. A live Null login was not executed in this staging pass, and no secret values were written into this skill. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Developer Auth still must not embed the tool password in the repo.
- Both pins: this proof is not a production EOS go-live.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `OnlineIdentityNull.h` (`AutoLogin`); plugin `OnlineServicesNull`; `EOS_LCT_Developer` in `UserManagerEOS.cpp` / `EOSAuthLoginOptionsCommon.cpp`.

<!-- skill-contract:end -->

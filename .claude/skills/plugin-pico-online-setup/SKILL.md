---
name: plugin-pico-online-setup
description: "Use when a VR game targets PICO: enabling OnlineSubsystemPico as default OSS for Android, app ID from local config, user login and entitlement check at start, compliance text filtering, and testing on device."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, release-manager, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin OnlineSubsystemPico (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [OnlineSubsystemPico]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, devops]
  content_kinds: [config, cpp]
  engine_574: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["PICO", "OnlineSubsystemPico", "entitlement check", "PICO user", "XR store"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `OnlineSubsystemPico`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# OnlineSubsystemPICO: platform setup, login and entitlement checks for PICO headsets

PICO store builds must verify entitlement and use the PICO user. The OSS plugs into the standard interfaces, but IDs and the entitlement flow are platform specific.

## What the plugin contains (read-only analysis)

- Module `OnlineSubsystemPico` (Win64, Android); depends on OnlineSubsystem and OnlineSubsystemUtils. Blueprint libraries `UOnlinePicoUserFunction`, `UOnlinePicoIAPFunction`, `UOnlinePicoAchievementsFunction`, `UOnlinePicoLeaderboardsFunction`, `UOnlinePicoRoomFunction`, `UOnlinePicoMatchmakingFunction`, `UOnlinePicoComplianceFunction`; `UPICOPlatformSubsystem`, `UPicoNetDriver`; settings `UOnlinePicoSettings`. App IDs and keys come from the PICO developer console and stay out of the repo.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | OnlineSubsystemPICO 2.4.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | OnlineSubsystemPICO 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/OnlineSu68c326d912aeV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A VR title ships on the PICO store.

## When not to use

OpenXR setup (`ue-xr-openxr`), rooms and IAP (`plugin-pico-rooms-iap`), EOS (`ue-onlgeo-eos-setup`).

## Workflow

1. Set PICO as default OSS for the Android/PICO platform config only.
2. Keep the app ID in platform config generated from an untracked source; use placeholders in shared files.
3. Check entitlement at startup and handle failure per store rules.
4. Filter player-entered text with the compliance functions where required.
5. Test on a headset with a test account.

## Verify

- Device test log: login, entitlement, compliance call.

## Gotchas found in the plugin

- Entitlement checks fail in editor; test on device.
- Wrong default OSS on PC breaks Steam builds.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7/` (read-only; never copied into the project)

## Related skills

- `ue-xr-openxr`
- `plugin-pico-rooms-iap`
- `ue-onlgeo-oss-vs-online-services`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a game targets the PICO platform. Do NOT use it for: OpenXR setup (`ue-xr-openxr`), rooms and IAP (`plugin-pico-rooms-iap`), EOS (`ue-onlgeo-eos-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Set PICO as default OSS for the Android/PICO platform config only.
3. Keep the app ID in platform config generated from an untracked source.
4. Check entitlement at startup and handle failure per store rules.
5. Filter player-entered text with the compliance functions where required.
6. Test on a headset with a test account.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); OnlineSubsystemPICO is installed for both pins (2.4.0 on 5.7.4, 2.4.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship without the entitlement check.
- NEVER commit console keys.
- NEVER set PICO as default OSS for non-PICO platforms.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: device test log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Per-platform OSS
- [ ] IDs outside git
- [ ] Entitlement
- [ ] Compliance
- [ ] Device test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | OnlineSubsystemPICO 2.4.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/OnlineSu72b96909256bV7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | OnlineSubsystemPICO 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/OnlineSu68c326d912aeV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: PICO OSS 2.4.0.
- 5.8.4: PICO OSS 2.4.0; same headers.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) OnlineSubsystemPico tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->

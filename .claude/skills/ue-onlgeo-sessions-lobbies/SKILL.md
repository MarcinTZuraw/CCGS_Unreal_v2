---
name: ue-onlgeo-sessions-lobbies
description: "MUST use when official sessions or lobbies must be created, found or joined and a CCGS_ONLGEO SESSION proof is required. Use IOnlineSession and Online Services ISessions/ILobbies; do not invent IOnlineLobby."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, gameplay-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking (official session and lobby interfaces). Complements `ue-onlgeo-oss-vs-online-services` (which stack is active) and `ue-onlgeo-auth-crossplay`.

# Sessions and lobbies (OSS and Online Services)

The active stack is chosen in `ue-onlgeo-oss-vs-online-services`. This skill proves session or lobby operations on that stack.

Official OSS types on both pins (plugin `OnlineSubsystemUtils`):

- `IOnlineSession`, `FOnlineSessionSettings`
- Blueprint proxies `UCreateSessionCallbackProxy`, `UFindSessionsCallbackProxy`, `UJoinSessionCallbackProxy`

Official Online Services interfaces on both pins (`UE::Online`): `ISessions`, `ISession`, `ISessionInvite`, `ILobbies`.

Optional Online Framework lobby beacons (plugin `OnlineFramework`, `EnabledByDefault` false): `ALobbyBeaconHost`, `ALobbyBeaconClient`, `ALobbyBeaconState`. These are official but not required if `ILobbies` or `IOnlineSession` already satisfies the plan.

Do not invent `IOnlineLobby` or `FCreateSessionSettings`. Steam-only `OnlineSessionAsyncLobbySteam` must not be required as the generic lobby API. Do not require 5.8-only Xbox plugins on 5.7.4.

Proof line:

`CCGS_ONLGEO SESSION pin=<5.7.4|5.8.4> sessions=<int> lobbies=<int>`

FAIL if the line is missing, if `sessions + lobbies` is 0, or if `IOnlineLobby` was invented.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, create or find a session via IOnlineSession / UCreateSessionCallbackProxy (OSS) or UE::Online::ISessions (Online Services). If a lobby is required, use ILobbies (or official lobby beacons). Emit CCGS_ONLGEO SESSION sessions=<int> lobbies=<int> and FAIL if sessions+lobbies is 0. Do not invent IOnlineLobby.`
2. `Do not require Steam-only lobby files as the generic API.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official sessions or lobbies must be created, found or joined and emit `CCGS_ONLGEO SESSION`. Do NOT use it for: stack selection (`ue-onlgeo-oss-vs-online-services`) or inventing `IOnlineLobby`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the active stack, whether the work is a session and/or a lobby, and the official interface (`IOnlineSession` or `ISessions` / `ILobbies`, optionally lobby beacons).
3. Confirm those types on this pin. Treat `IOnlineLobby` and `FCreateSessionSettings` as absent. Do not require Steam-only lobby files as the generic API.
4. After a lock and "May I write this to [paths]?", create, find or join at least one session or lobby. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO SESSION`. FAIL if `sessions + lobbies` is 0 or `IOnlineLobby` was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `IOnlineLobby` or `FCreateSessionSettings`.
- NEVER require Steam-only `OnlineSessionAsyncLobbySteam` as the generic lobby API.
- NEVER require 5.8-only Xbox/GDK plugins on 5.7.4.
- NEVER pass `-nullrhi` when an editor/PIE host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the active stack, the official session/lobby types used, counts, and a `CCGS_ONLGEO SESSION pin=... sessions=... lobbies=...` line.
- FAIL if the line is missing, `sessions + lobbies` is 0, or `IOnlineLobby` was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Work used `IOnlineSession` / proxies or Online Services `ISessions` / `ILobbies` (beacons only if planned)
- [ ] `sessions+lobbies>=1`
- [ ] `IOnlineLobby` was not invented
- [ ] Steam-only lobby files were not required as the generic API
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO SESSION` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `IOnlineSession`, session proxies, `ISessions` and `ILobbies` were found. `IOnlineLobby` was not used as an official generic interface. A live create/join pass was not executed in this staging pass. |
| 5.8.4 | The same session and lobby interfaces are present. A live create/join pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Online Framework beacons are optional, not a substitute for inventing `IOnlineLobby`.
- Both pins: a Null subsystem session still counts if `IOnlineSession` or `ISessions` was used.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `OnlineSessionClient.h` / session callback proxies; `UE::Online::ISessions` / `ILobbies`; optional `LobbyBeaconHost.h`.

<!-- skill-contract:end -->

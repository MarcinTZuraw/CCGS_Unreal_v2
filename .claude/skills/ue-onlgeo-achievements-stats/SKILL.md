---
name: ue-onlgeo-achievements-stats
description: "MUST use when official achievements or stats must be queried or written and a CCGS_ONLGEO ACHIEVE proof is required. Use IOnlineAchievements / IOnlineStats or Online Services IAchievements / IStats; do not invent WriteAchievementProgress."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, qa-lead, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / networking (official achievement and stats interfaces). Complements `ue-onlgeo-oss-vs-online-services` and `wf-steam-publish` (store publish is out of scope for Steamworks achievement APIs).

# Achievements and stats

Store publishing stays in `wf-steam-publish` (which explicitly leaves Steamworks achievement APIs out of scope). This skill proves official achievement or stats interfaces.

Official OSS types on both pins:

- `IOnlineAchievements`, `IOnlineStats`, `FOnlineAchievementsWrite`
- Proxies `UAchievementQueryCallbackProxy`, `UAchievementWriteCallbackProxy`

Official Online Services interfaces on both pins: `IAchievements`, `IStats` (in the Online Services headers; do not invent the qualifier `UE::Online::IAchievements` as a distinct type name if the header declares `IAchievements`).

Do not invent `WriteAchievementProgress`. Writing still requires a backend configured for the active stack; for store-free tests prefer Null (`ue-onlgeo-null-testing`) and record that the interface was exercised without a store account.

Proof line:

`CCGS_ONLGEO ACHIEVE pin=<5.7.4|5.8.4> achievements=<int> stats=<int>`

FAIL if the line is missing, if `achievements + stats` is 0, or if `WriteAchievementProgress` was invented.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, query or write achievements/stats via IOnlineAchievements / IOnlineStats (or IAchievements / IStats). Emit CCGS_ONLGEO ACHIEVE achievements=<int> stats=<int> and FAIL if the sum is 0. Do not invent WriteAchievementProgress. Do not commit secret keys.`
2. `Store-free runs may use Null (see ue-onlgeo-null-testing).`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official achievements or stats must be queried or written and emit `CCGS_ONLGEO ACHIEVE`. Do NOT use it for: Steamworks store publish (`wf-steam-publish`) or inventing `WriteAchievementProgress`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the active stack, whether achievements and/or stats are in scope, and the official interfaces (`IOnlineAchievements` / `IOnlineStats` or `IAchievements` / `IStats`).
3. Confirm those types and the official write/query proxies on this pin. Treat `WriteAchievementProgress` as absent.
4. After a lock and "May I write this to [paths]?", query or write at least one achievement or stat. Do not embed store secrets. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO ACHIEVE`. FAIL if `achievements + stats` is 0 or an unsourced write function was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `WriteAchievementProgress`.
- NEVER treat a Steamworks publish checklist as this proof (`wf-steam-publish` is out of scope for those APIs).
- NEVER commit platform achievement secret keys.
- NEVER pass `-nullrhi` when an editor/PIE host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the official interfaces used, query/write counts, and a `CCGS_ONLGEO ACHIEVE pin=... achievements=... stats=...` line.
- FAIL if the line is missing, `achievements + stats` is 0, or `WriteAchievementProgress` was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Work used `IOnlineAchievements` / `IOnlineStats` or Online Services `IAchievements` / `IStats`
- [ ] `achievements+stats>=1`
- [ ] `WriteAchievementProgress` was not invented
- [ ] No secret keys were committed
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO ACHIEVE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | OSS achievement/stats interfaces and Online Services `IAchievements` / `IStats` were found. `WriteAchievementProgress` was not found. A live write against a store backend was not executed in this staging pass. |
| 5.8.4 | The same achievement and stats interfaces are present. A live write against a store backend was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: a Null-stack query still counts if the official interface was used.
- Both pins: do not paste achievement API keys into the skill or the project commit.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `IOnlineAchievements`, `IOnlineStats`, `FOnlineAchievementsWrite`, achievement callback proxies; Online Services `IAchievements`, `IStats`.

<!-- skill-contract:end -->

---
name: ue-cook-iteration
description: "Incremental Cooking (Beta 5.7/5.8) against Zen Server; 5.8 Zenserver as Cooked Output Store default, Zen.AutoLaunch LimitProcessLifetime=false, RemoteNetworkService values. MUST use when cook times or cook iteration must be improved."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, release-manager, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** devops-engineer, release-manager, tools-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Incremental cooking and Zen cooked output

Incremental cooking analyses asset changes against output stored in Zen Server and only cooks what changed, shortening device iteration.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Incremental Cooking Beta; default compiler MSVC 14.44. |
| UE 5.8.4 | Incremental Cooking Beta (better determinism); Zenserver as Cooked Output Store enabled by default for projects not opted out. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| (engine build/cook tooling - no plugin) | - | 5.7.4 and 5.8.4 | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Speeding up `/ue-build-package` iteration; CI cook setup.

## When not to use

Shipping/release cooks where Beta is not accepted - full cook.

## Workflow

1. Treat incremental cooks as iteration builds; keep full cooks for release candidates (Beta).
2. 5.8: projects that disabled the Zen store in project settings do not use it as cooked output until re-enabled.
3. Professional setups: in DefaultEngine.ini `[Zen.AutoLaunch]` set `LimitProcessLifetime=false` (Epic) - lock + ask.
4. 5.8 renamed `AllowRemoteNetworkService` to `RemoteNetworkService` with values `None`, `Unsecured`, `GeneratedStaticKey` (default); read Epic's page before choosing - never expose Zen to untrusted networks.

## Verify

- Compare cook time full vs incremental and diff packaged outputs on a test map.

## Gotchas

- Beta: verify determinism before trusting incremental output for QA builds.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Incremental Cooking](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#incrementalcooking(beta))
- [UE 5.8 release notes - Zenserver as Cooked Output Store](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#zenserverascookedoutputstore)

## Related skills

- `ue-build-package`
- `ue-packaging`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when cook times or cook iteration must be improved. Do NOT use it for: Shipping/release cooks where Beta is not accepted - full cook.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Treat incremental cooks as iteration builds; keep full cooks for release candidates (Beta).
3. 5.8: projects that disabled the Zen store in project settings do not use it as cooked output until re-enabled.
4. Professional setups: in DefaultEngine.ini `[Zen.AutoLaunch]` set `LimitProcessLifetime=false` (Epic) - lock + ask.
5. 5.8 renamed `AllowRemoteNetworkService` to `RemoteNetworkService` with values `None`, `Unsecured`, `GeneratedStaticKey` (default); read Epic's page ...
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER compare cook times from different machines or configurations.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: cook logs with timings before and after.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Cook timing is measured with the same command
- [ ] Incremental behaviour is verified
- [ ] Cook warnings do not increase
- [ ] Compare cook time full vs incremental and diff packaged outputs on a test map.
- [ ] Beta: verify determinism before trusting incremental output for QA builds.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Incremental Cooking Beta; default compiler MSVC 14.44. |
| 5.8.4 | Incremental Cooking Beta (better determinism); Zenserver as Cooked Output Store enabled by default for projects not opted out. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#incrementalcooking(beta)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#zenserverascookedoutputstore
<!-- skill-contract:end -->

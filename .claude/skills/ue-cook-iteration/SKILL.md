---
name: ue-cook-iteration
description: "Incremental Cooking (Beta 5.7/5.8) against Zen Server; 5.8 Zenserver as Cooked Output Store default, Zen.AutoLaunch LimitProcessLifetime=false, RemoteNetworkService values; MSVC 14.44 default on 5.7."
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

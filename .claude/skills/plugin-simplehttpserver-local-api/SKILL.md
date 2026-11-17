---
name: plugin-simplehttpserver-local-api
description: "Serve HTTP from Unreal with SimpleHttpServer: StartServer(port), BindRoute/BindRoutes event, MakeResponse, request fields; StopServer stops ALL engine HTTP listeners. Use when tools or tests drive a running game over HTTP."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, network-programmer, security-engineer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin SimpleHttpServer (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [SimpleHttpServer]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [tools-programmer, security, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["HTTP server", "REST endpoint", "USimpleHttpServer", "BindRoute", "HTTPServer module", "test automation API"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `SimpleHttpServer`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/SimpleHttpServer`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# SimpleHttpServer: a local HTTP API inside the game or editor (routes, responses, safety)

SimpleHttpServer exposes the engine HTTPServer module to Blueprint through one object, so a running game can answer REST calls from test scripts, dashboards or companion apps. It is excellent for automation and dangerous anywhere else: there is no auth, and stopping it stops every HTTP listener in the process.

## What the plugin contains (read-only analysis)

- `Source/SimpleHttpServer/Public/SimpleHttpServer.h` (`USimpleHttpServer`): `StartServer(Port)`, `StopServer`, `IsServerStarted`, `BindRoute(Path, Verbs, Delegate)`, `MakeResponse(Text, ContentType = "application/json", Code = 200)`, Blueprint event `BindRoutes` (`ReceiveBindRoutes`); request struct fields `RelativePath`, `Verb`, `Headers`, `QueryParams`, `PathParams`, `Body`; verbs GET, POST, PUT, PATCH, DELETE, OPTIONS (bit flags).
- `Public/HttpServerSubsystem.h`: `UHttpServerSubsystem : UGameInstanceSubsystem` holding one `Singleton` server, `GetSimpleHttpServer`.
- `Private/SimpleHttpServer.cpp`: `StartServer` rejects port <= 0, gets the router for the port, binds routes, calls `FHttpServerModule::StartAllListeners`; `StopServer` calls `StopAllListeners` (all ports, all systems) and unbinds its handles - the code comment notes a crash on PIE restart if routes are left bound; route delegates are stored per path, so binding the same path twice with different verbs replaces the delegate.
- Request handling runs the Blueprint delegate synchronously and completes the response immediately. Allow list: Win64, Linux.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `SimpleHttpServer` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Linux. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A test harness or dashboard must query or command a running game/editor.
- A local companion app needs an endpoint.

## When not to use

Talking to an external server as a client (`plugin-tcpclient-binary-protocol`, engine HTTP requests), broker messaging (`plugin-stomp-websockets-client`).

## Workflow

1. Limit the scope: development and test builds only; guard `StartServer` with a build or config flag that is off in shipping.
2. Pick a fixed, documented port and check that no other engine system uses it (Remote Control and others also use the HTTPServer module).
3. Bind every route in the `BindRoutes` event; one path, one delegate - branch on `Verb` inside the delegate if a path needs several verbs.
4. Return JSON with `MakeResponse` and correct codes (400 on bad input, 404 unknown id); validate `Body` and `QueryParams` before acting.
5. Keep handlers short: they run synchronously on the request; long work should be started and polled via a status route.
6. Call `StopServer` on teardown, and remember it stops all HTTP listeners in the process; restart other listeners if the project relies on them.
7. Prove it from the terminal: start the game headless with the flag, call each route with curl, keep the responses and the log line "Web server started on port = N".

## Verify

- curl transcript for every route (status code and body) from a headless run.
- A shipping-config build has the server disabled (log has no start line).

## Gotchas found in the plugin

- `StopServer` stops every HTTP listener in the process, not only this one.
- Binding the same path twice with different verbs keeps only the last delegate.
- No authentication: anything that can reach the port can call it.
- Leaving routes bound across PIE sessions can crash the editor (noted in the source).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/SimpleHttpServer/` (read-only; never copied into the project)

## Related skills

- `plugin-tcpclient-binary-protocol`
- `ue-automation-tests`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a running Unreal game or editor must answer HTTP requests through SimpleHttpServer. Do NOT use it for: Talking to an external server as a client (`plugin-tcpclient-binary-protocol`, engine HTTP requests), broker messaging (`plugin-stomp-websockets-client`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Gate the server behind a non-shipping flag.
3. Document the port and check for conflicts with other HTTPServer users.
4. Bind routes once per path and branch on Verb.
5. Validate inputs and return explicit status codes.
6. Run headless and record curl responses plus the start/stop log lines.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER enable this server in shipping or public builds.
- NEVER bind routes that change game state without input validation.
- NEVER expose the port beyond localhost or a test network.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the curl transcript per route, the Unreal log with start and stop lines, and proof that the shipping configuration does not start the server.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Server gated to non-shipping builds
- [ ] Port documented and conflict-checked
- [ ] One delegate per path
- [ ] Inputs validated with explicit codes
- [ ] curl transcript archived

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `SimpleHttpServer` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Linux. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the 5.4+ code path (`FHttpRequestHandler::CreateLambda`) is used; earlier-style lambdas will not compile.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) SimpleHttpServer tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

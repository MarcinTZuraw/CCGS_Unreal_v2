---
name: plugin-stomp-websockets-client
description: "Use STOMPWebSockets (engine Stomp + WebSockets modules) from Blueprint: component or object client, SetUrl/SetAuthToken, Connect headers, Subscribe/Unsubscribe, Ack/Nack, SendString/Binary. Use when a game listens to a STOMP broker."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, gameplay-programmer, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin STOMPWebSockets (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [STOMPWebSockets]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [network-programmer, security]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["STOMP", "WebSocket", "message broker", "subscribe", "USTOMPWebSocketClient", "AuthToken"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `STOMPWebSockets`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/STOMPWebSockets`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# STOMPWebSockets: subscribing to a STOMP message broker over WebSockets from Blueprint

The engine ships a STOMP client module that is not exposed to Blueprint; this plugin wraps it in an actor component and a plain UObject. It suits live-event feeds, backoffice commands or tool dashboards that already run a STOMP broker (RabbitMQ, ActiveMQ, Spring). The security-relevant details are the token handling and the fact that messages arrive as raw strings.

## What the plugin contains (read-only analysis)

- `Source/STOMPWebSockets/Public/STOMPWebSocketClient.h` (`USTOMPWebSocketClient : UActorComponent`) and `STOMPWebSocketClientObject.h` (`USTOMPWebSocketClientObject : UObject`): `SetUrl`, `SetAuthToken`, `BuildClient` / `Initialize`, `Connect(Header map)`, `Disconnect`, `IsConnected`, `Subscribe(Destination, EventCallback, CompletionCallback)` returning a subscription id, `Unsubscribe`, `SendString`, `SendBinary`; events `OnConnected`, `OnConnectionError`, `OnError`, `OnClosed`.
- `Private/STOMPWebSocketClient.cpp`: `IStompModule::CreateClient(Url, AuthToken)`; changing URL or token requires rebuilding the client.
- `Public/STOMPWebSocketMessage.h`: `Ack`, `Nack`, `GetHeader`, `GetBodyAsString`, `GetRawBody`, `GetRawBodyLength`, `GetSubscriptionId`, `GetDestination`, `GetMessageId`, `GetAckId`.
- `STOMPWebSockets.Build.cs`: depends on engine modules `Stomp` and `WebSockets`; loading phase PreDefault; allow list Win64, Mac, Linux.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `STOMPWebSockets` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, Linux. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A game or tool must react to messages from a STOMP broker.
- Broker auth or reconnect behaviour is reviewed.

## When not to use

Raw TCP (`plugin-tcpclient-binary-protocol`), serving HTTP (`plugin-simplehttpserver-local-api`).

## Workflow

1. Choose the owner: the component for actor-bound listeners (dies with the actor), the UObject for game-instance level feeds kept alive by a strong reference.
2. Use `wss://` URLs only; load the token at runtime from a secure source and set it with `SetAuthToken` before `BuildClient`/`Initialize` - never type it into a placed component or a config committed to the repo.
3. Connect with the broker headers it needs (for example `host`, heart-beat) through the `Connect` header map; bind `OnConnected`, `OnConnectionError`, `OnClosed` first.
4. Subscribe after `OnConnected`; store each subscription id and unsubscribe on teardown.
5. Parse bodies defensively (`GetBodyAsString` then JSON parse with validation); `Ack` only after the message was handled when the broker uses client acknowledgement.
6. Implement capped reconnect on `OnClosed`/`OnConnectionError` and resubscribe after reconnect.
7. Test against a local broker container and keep its log next to the Unreal log.

## Verify

- Local broker log shows CONNECT, SUBSCRIBE and ACK frames matching the Unreal log.
- Killing the broker and restarting it results in reconnect and resubscribe within the cap.

## Gotchas found in the plugin

- A token typed into a placed component is saved in the level asset.
- Changing the URL after building the client has no effect until rebuilt.
- An unreferenced client object is garbage-collected and the subscription silently stops.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/STOMPWebSockets/` (read-only; never copied into the project)

## Related skills

- `plugin-tcpclient-binary-protocol`
- `plugin-simplehttpserver-local-api`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a game or tool subscribes to or sends messages through a STOMP broker using STOMPWebSockets. Do NOT use it for: Raw TCP (`plugin-tcpclient-binary-protocol`), serving HTTP (`plugin-simplehttpserver-local-api`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pick component or object ownership and keep a strong reference.
3. Use wss and inject the token at runtime only.
4. Bind connection events before Connect and subscribe after OnConnected.
5. Validate message bodies and Ack after handling.
6. Implement capped reconnect with resubscribe and test against a local broker.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER store broker tokens in assets, ini files or source control.
- NEVER use plain `ws://` outside a local test.
- NEVER trust message bodies without validation.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: broker and Unreal logs from a local test showing connect, subscribe, message, ack and a forced reconnect, plus the place the token is loaded from.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Ownership chosen and referenced
- [ ] wss URL and runtime token
- [ ] Events bound before Connect
- [ ] Bodies validated
- [ ] Reconnect with resubscribe tested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `STOMPWebSockets` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, Linux. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the engine Stomp module must be available in the target; missing it breaks module load at PreDefault.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) STOMPWebSockets tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

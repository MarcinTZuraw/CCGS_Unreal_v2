---
name: plugin-tcpclient-binary-protocol
description: "Connect to an external TCP server with TCPClientPlugin: UTCPClientSubsystem sessions, 6-byte header (int32 size, int16 id), send/recv packet classes, 4096-byte buffers, no integrity check. Use when a game talks raw TCP to a backend or tool."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, gameplay-programmer, security-engineer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin TCPClientPlugin (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [TCPClientPlugin]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [network-programmer, security]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["TCP client", "UTCPSessionBase", "packet id", "binary protocol", "UTCPClientSubsystem", "socket"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `TCPClientPlugin`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/TCPClientPlugin`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# TCPClientPlugin: talking to an external TCP server with a binary packet protocol

TCPClientPlugin wraps engine sockets into named sessions with a tiny packet format: every packet starts with a packed header of total size and protocol id, followed by fields written by Blueprint-callable writers. It is useful for talking to a custom server or an external tool. The protocol is native-endian, unauthenticated and unchecked, so the server must be written to match it exactly.

## What the plugin contains (read-only analysis)

- `Source/TCPClientPlugin/Public/TCPClientSubsystem.h` (`UTCPClientSubsystem`, game-instance level, tickable): `ConnectSession(SessionClass)`, `DisconnectSession`, `DisconnectSessionByName`, `GetSession`, `GetSessionLazy`; host names are resolved on the thread pool with a 10 s timeout and the result is posted back to the game thread.
- `Public/TCPSessionBase.h` (`UTCPSessionBase`): editable `SessionName`, `DNS`, `Ip`, `Port`, `CustomHeader`, `PacketToReceive`; `SendPacketBP`, `RegisterRecvPacket`, events `OnStartBP`, `OnRecvBP`, `OnSendBP`, `OnConnectedBP`, `OnDisconnectedBP`.
- `Private/TCPPacketHeader.h`: `#pragma pack(1)` struct `{ int32 Size; int16 Id; }` = 6 bytes; `UTCPHeaderComponent::WriteHeader` copies native (little-endian on Win64) integers; `Size` is the whole packet including the header; `CheckIntegrity` always returns true.
- `Public/TCPSendPacketBase.h` / `TCPRecvPacketBase.h`: `WriteByte/Boolean/Int8/Int16/Int32/Int64/Float/StringUTF8(Raw/NT)` and matching `Read*`; packets are matched by `PacketId` through `RecvPacketMap`. (The Int8 writer is misspelt `WiretInt8` in the API.)
- `Private/TCPClientController.cpp`: send and receive buffers 4096 bytes; overflow disconnects with "OnRead Overflow" / "OnWrite Overflow". `.uplugin` allow list: Win64, Linux.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `TCPClientPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Linux. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A game or tool must talk to a custom TCP server (telemetry relay, hardware bridge, test harness).
- A packet layout is designed or debugged against a server.

## When not to use

WebSocket/STOMP brokers (`plugin-stomp-websockets-client`), HTTP endpoints (`plugin-simplehttpserver-local-api`), Unreal replication (`ue-replication-specialist` topics).

## Workflow

1. Write the protocol sheet first: packet id (int16), direction, field order and types, maximum size; the server team signs it off.
2. Create one session Blueprint per server (`UTCPSessionBase` child) with `SessionName`, `Ip` or `DNS`, `Port`; connect through `ConnectSession` and keep the returned session.
3. For each outgoing packet create a send-packet class with its `PacketId` and write fields in sheet order; for each incoming packet register a receive class with `RegisterRecvPacket` and read fields in the same order.
4. Keep every packet below 4096 bytes including the 6-byte header, or raise the buffer in C++ and document it; larger packets disconnect the session.
5. Treat the link as untrusted: validate every length and enum read from the server, and never send secrets over it without TLS in front (the plugin has none).
6. Handle `OnDisconnectedBP` with a capped reconnect (for example 1, 2, 4, 8 s) instead of a tight loop.
7. Test against a local echo or mock server and record a byte dump of one packet each way.

## Verify

- Byte dump of one packet each way matches the sheet (6-byte header, Size includes header).
- A 5000-byte packet test proves the overflow disconnect, or the raised buffer works.

## Gotchas found in the plugin

- Native-endian header: a big-endian server reads garbage sizes.
- No checksum: corrupt or hostile data is passed straight to `Read*`.
- Packets over 4096 bytes silently drop the connection.
- The Int8 writer is spelt `WiretInt8` - searches for WriteInt8 find nothing.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/TCPClientPlugin/` (read-only; never copied into the project)

## Related skills

- `plugin-stomp-websockets-client`
- `plugin-simplehttpserver-local-api`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a game or tool exchanges binary packets with an external TCP server through TCPClientPlugin. Do NOT use it for: WebSocket/STOMP brokers (`plugin-stomp-websockets-client`), HTTP endpoints (`plugin-simplehttpserver-local-api`), Unreal replication (`ue-replication-specialist` topics).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write and agree the protocol sheet (ids, fields, sizes, endianness = little-endian native).
3. Implement one session class per server and connect through the subsystem.
4. Implement send and receive packet classes in sheet order.
5. Enforce the 4096-byte limit and validate all received values.
6. Add capped reconnect and record a byte dump against a mock server.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER send credentials or personal data over this plugin without an encrypted tunnel; it has no TLS.
- NEVER trust lengths or ids read from the server without validation.
- NEVER exceed the 4096-byte buffer without changing and documenting it.
- NEVER ship a product build with this `licencja_nieznana` plugin; write an own client for P.P.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the protocol sheet, a byte dump per direction from a mock-server session, the overflow test log, and the reconnect log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Protocol sheet agreed with the server owner
- [ ] Header layout and endianness documented
- [ ] Packets under 4096 bytes or buffer raised
- [ ] All received values validated
- [ ] Reconnect is capped

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `TCPClientPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Linux. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the game-instance subsystem lives across level loads; sessions survive travel unless disconnected explicitly.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) TCPClientPlugin tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

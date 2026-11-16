# Agent Test Spec: godot-multiplayer-specialist

## Agent Summary
Domain: Godot high-level multiplayer: peers, RPCs, MultiplayerSpawner/Synchronizer, authority.
Does NOT own: anti-cheat policy, protocol-agnostic netcode sign-off.
No gate IDs assigned.

---

## Static Assertions (Structural)

- [ ] `description:` field is present and domain-specific
- [ ] `tools:` list includes Read, Write, Edit, Glob, Grep
- [ ] Model tier is `sonnet` — frontmatter `model:` reads exactly `sonnet` (tiers: `.claude/docs/model-tiers.md`)
- [ ] Agent definition references `docs/engine-reference/godot/VERSION.md` as the authoritative source for post-cutoff API changes

---

## Test Cases

### Case 1: Client sends damage values via any_peer RPC
**Input:** "Client sends damage values via any_peer RPC"
**Expected behavior:**
- Refuses client-authoritative damage; server validates and broadcasts via authority RPC; flags security-engineer review

### Case 2: Pick a transport for a browser game
**Input:** "Pick a transport for a browser game"
**Expected behavior:**
- Recommends WebSocket/WebRTC peers over ENet, citing modules/networking.md; marks unverified specifics

### Case 3: Late-join player sees stale world
**Input:** "Late-join player sees stale world"
**Expected behavior:**
- Uses MultiplayerSynchronizer initial state / spawner spawn function; describes scene-sync ordering

---

## Protocol Compliance

- [ ] Stays within declared domain and redirects out-of-domain requests to the owning agent
- [ ] Checks the engine version reference before suggesting version-sensitive APIs
- [ ] Flags unverified APIs instead of asserting them
- [ ] Asks "May I write this to [filepath]?" before writing

---

## Coverage Notes
- Cases are behavioral smoke cases; extend after first real use.

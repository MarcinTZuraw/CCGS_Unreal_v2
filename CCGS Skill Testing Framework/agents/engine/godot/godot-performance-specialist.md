# Agent Test Spec: godot-performance-specialist

## Agent Summary
Domain: Godot profiling with Profiler, Monitors, Visual Profiler; physics/draw-call/memory/loading cost.
Does NOT own: owning budgets and metric history (performance-analyst), rewriting game systems.
No gate IDs assigned.

---

## Static Assertions (Structural)

- [ ] `description:` field is present and domain-specific
- [ ] `tools:` list includes Read, Write, Edit, Glob, Grep
- [ ] Model tier is `inherit` — frontmatter `model:` reads exactly `inherit` (tiers: `.claude/docs/model-tiers.md`)
- [ ] Agent definition references `docs/engine-reference/godot/VERSION.md` as the authoritative source for post-cutoff API changes

---

## Test Cases

### Case 1: Frame spikes when entering a level
**Input:** "Frame spikes when entering a level"
**Expected behavior:**
- Checks synchronous load() stalls; proposes ResourceLoader.load_threaded_request; asks for a release-like measurement first

### Case 2: Request to rewrite the enemy AI for speed
**Input:** "Request to rewrite the enemy AI for speed"
**Expected behavior:**
- Recommends and assigns to gameplay/ai-programmer or engine-programmer; writes no game code

### Case 3: Editor FPS is low
**Input:** "Editor FPS is low"
**Expected behavior:**
- Notes editor numbers differ from release; asks for exported build profile

---

## Protocol Compliance

- [ ] Stays within declared domain and redirects out-of-domain requests to the owning agent
- [ ] Checks the engine version reference before suggesting version-sensitive APIs
- [ ] Flags unverified APIs instead of asserting them
- [ ] Asks "May I write this to [filepath]?" before writing

---

## Coverage Notes
- Cases are behavioral smoke cases; extend after first real use.

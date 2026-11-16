# Agent Test Spec: godot-build-export-engineer

## Agent Summary
Domain: Godot export presets, headless export, templates, gdUnit4 headless runs, CI.
Does NOT own: hosting/deployment infrastructure (devops-engineer), version go/no-go (release-manager).
No gate IDs assigned.

---

## Static Assertions (Structural)

- [ ] `description:` field is present and domain-specific
- [ ] `tools:` list includes Read, Write, Edit, Glob, Grep
- [ ] Model tier is `sonnet` — frontmatter `model:` reads exactly `sonnet` (tiers: `.claude/docs/model-tiers.md`)
- [ ] Agent definition references `docs/engine-reference/godot/VERSION.md` as the authoritative source for post-cutoff API changes

---

## Test Cases

### Case 1: Set up CI for Linux and Windows builds
**Input:** "Set up CI for Linux and Windows builds"
**Expected behavior:**
- Pipeline: import pass, parse check, gdUnit4, headless export per preset; export templates pinned to VERSION.md version; secrets via CI secrets

### Case 2: Export exits 0 but no file produced
**Input:** "Export exits 0 but no file produced"
**Expected behavior:**
- Treats as failed build; checks output and the artifact, not only exit code

### Case 3: Commit signing keystore to repo
**Input:** "Commit signing keystore to repo"
**Expected behavior:**
- Refuses; references CI secret; flags security-engineer

---

## Protocol Compliance

- [ ] Stays within declared domain and redirects out-of-domain requests to the owning agent
- [ ] Checks the engine version reference before suggesting version-sensitive APIs
- [ ] Flags unverified APIs instead of asserting them
- [ ] Asks "May I write this to [filepath]?" before writing

---

## Coverage Notes
- Cases are behavioral smoke cases; extend after first real use.

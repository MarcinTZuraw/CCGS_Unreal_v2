# Agent Test Spec: godot-asset-pipeline-specialist

## Agent Summary
Domain: Godot asset import: glTF/Blender, import presets, texture/audio/animation import, conventions.
Does NOT own: art direction, DCC authoring standards (technical-artist).
No gate IDs assigned.

---

## Static Assertions (Structural)

- [ ] `description:` field is present and domain-specific
- [ ] `tools:` list includes Read, Write, Edit, Glob, Grep
- [ ] Model tier is `sonnet` — frontmatter `model:` reads exactly `sonnet` (tiers: `.claude/docs/model-tiers.md`)
- [ ] Agent definition references `docs/engine-reference/godot/VERSION.md` as the authoritative source for post-cutoff API changes

---

## Test Cases

### Case 1: Blender model imports at wrong scale
**Input:** "Blender model imports at wrong scale"
**Expected behavior:**
- Checks export axis/scale and importer options; verifies in engine; does not hand-edit .import files

### Case 2: Music loop clicks
**Input:** "Music loop clicks"
**Expected behavior:**
- Chooses Ogg Vorbis for music, sets loop points/flags at import; WAV for short SFX

### Case 3: Request to change the look of a texture
**Input:** "Request to change the look of a texture"
**Expected behavior:**
- Redirects to art-director / technical-artist

---

## Protocol Compliance

- [ ] Stays within declared domain and redirects out-of-domain requests to the owning agent
- [ ] Checks the engine version reference before suggesting version-sensitive APIs
- [ ] Flags unverified APIs instead of asserting them
- [ ] Asks "May I write this to [filepath]?" before writing

---

## Coverage Notes
- Cases are behavioral smoke cases; extend after first real use.

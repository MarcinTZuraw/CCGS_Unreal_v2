# Agent Test Spec: godot-ui-specialist

## Agent Summary
Domain: Godot Control nodes, containers/anchors, Theme resources, focus and gamepad navigation, UI localization/accessibility.
Does NOT own: gameplay logic, UX flow design, visual direction.
No gate IDs assigned.

---

## Static Assertions (Structural)

- [ ] `description:` field is present and domain-specific
- [ ] `tools:` list includes Read, Write, Edit, Glob, Grep
- [ ] Model tier is `sonnet` — frontmatter `model:` reads exactly `sonnet` (tiers: `.claude/docs/model-tiers.md`)
- [ ] Agent definition references `docs/engine-reference/godot/VERSION.md` as the authoritative source for post-cutoff API changes

---

## Test Cases

### Case 1: Gamepad navigation for a settings menu
**Input:** "Gamepad navigation for a settings menu"
**Expected behavior:**
- Uses input actions (ui_*), sets focus neighbors and grab_focus on open, never raw keycodes; notes 4.6 dual-focus (mouse vs keyboard/gamepad) after reading modules/ui.md

### Case 2: Hard-coded colors in many scenes
**Input:** "Hard-coded colors in many scenes"
**Expected behavior:**
- Proposes one project Theme with type variations; overrides only for exceptions; does not restyle without art-director input

### Case 3: Request to change game state from a button
**Input:** "Request to change game state from a button"
**Expected behavior:**
- Routes via signal to game state owner / gameplay-programmer; UI never mutates state directly

---

## Protocol Compliance

- [ ] Stays within declared domain and redirects out-of-domain requests to the owning agent
- [ ] Checks the engine version reference before suggesting version-sensitive APIs
- [ ] Flags unverified APIs instead of asserting them
- [ ] Asks "May I write this to [filepath]?" before writing

---

## Coverage Notes
- Cases are behavioral smoke cases; extend after first real use.

# /setup-engine — Section 2: Guided Mode

> Part of `/setup-engine`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 2. Guided Mode (No Arguments)

**In this file:**

- Check for existing game concept
- Ask the Godot project-shape questions (platform, 2D/3D, language)
- Confirm the Godot setup

This is the Godot-only edition: the engine is always Godot 4. Guided mode does not
recommend an engine; it collects the project-shape inputs Godot setup needs:

### Check for existing game concept
Read the design artifact for the resolved tier (see **Tier awareness** above):
- **`standard` / `full`**: read `design/gdd/game-concept.md` if it exists —
  extract genre, scope, platform targets, art style and team size from `/brainstorm`.
- **`minimal`**: read `design/game-brief.md` if it exists — extract genre,
  scope, platform, and art direction from its fields. Its absence is **expected**
  at `minimal` (the brief is authored *after* engine setup in the minimal path), so
  do not treat a missing brief as a gap — proceed straight to guided selection.
- If no concept **or** brief exists, inform the user:
  > "No game concept found. Consider running `/brainstorm` first to discover what
  > you want to build. Or tell me about your game and I can set up Godot for it."

  (At `minimal` this is optional, not a prerequisite — you can set up Godot now
  and write the brief next.)

### Ask the project-shape questions (in this order, via `AskUserQuestion`)

**Question 1 — Target platform** (always — it decides the renderer and web viability):
- Prompt: "What platforms are you targeting for this game?"
- Options: `PC (Steam / Epic)` / `Mobile (iOS / Android)` / `Console` / `Web / Browser` / `Multiple platforms`
- Godot notes that feed the answer: PC is the strongest target; mobile is viable for
  simple to mid-scope games (Mobile renderer); web exports through the Compatibility
  renderer (no compute shaders); console export needs third-party publishers or
  significant extra work — say so plainly.

**Question 2 — Game shape:** 2D, 3D, or both? (Feeds `rendering` and `physics`: see Section 5.5.)

**Question 3 — Language** (asked again in Section 4 if skipped): GDScript, C#, or both.

**Question 4 — Primary input** (keyboard/mouse, gamepad, touch, mixed) and **Question 5 — team size
and experience** (solo beginner / solo experienced / small team).

If the answers reveal a poor fit for Godot (e.g. a large seamless open-world 3D game, or
console-first with no publisher plan), state the honest limitation and the mitigation
(scope, GDExtension for hot paths, publisher porting services), then continue — the
engine stays Godot in this edition.

**Godot 4 honest tradeoffs** (use them when answering):
- Strengths: 2D (best in class), stylized/indie 3D, rapid iteration, free forever (MIT), open source, gentle learning curve, full control for solo devs
- Limitations: thinner 3D ecosystem (fewer tutorials, assets, community answers); large open-world 3D is hard and largely untested; console export requires third-party publishers or extra work; smaller professional job market
- Licensing: no fees or revenue thresholds; MIT means you own everything
- Best fit: 2D games of any scope; stylized/atmospheric 3D; contained 3D worlds; first projects where learning curve matters

**Confirm:** use `AskUserQuestion`: "Does this Godot setup sound right (platform, 2D/3D, language)?"
- Options: `Yes, continue` / `Adjust an answer` / `Explore further`

**If the user picks "Explore further":** generate deep-dive options from their actual concept (never generic), including at minimum Godot's limits for this concept, language choice impact, and any concept-specific technical concern (adaptive audio, streaming, multiplayer netcode). Answer each selected topic in depth before returning to the confirmation question.

---

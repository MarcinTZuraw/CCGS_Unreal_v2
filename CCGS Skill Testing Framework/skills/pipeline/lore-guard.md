# Spec: /lore-guard (LORE_GUARD)

**Contract:** A lore write or a write under `design/narrative/` without a source is a refusal. The package contains no text from any game; the canon is `design/narrative/canon.md`.

**Skill source:** `.claude/skills/lore-guard/SKILL.md`

## Cases
1. A lore path without `--source` exits 1.
2. `--source user` or an existing file exits 0.
3. A path outside lore exits 0.
4. A gap proposal is not lore text and does not close the gap.

## Automatic tests (no LLM)
`python tools/test_agent_skills.py`

# Spec: /npc-ai-engineer (NPC_AI_ENGINEER)

**Contract:** NPC AI procedure. An audio path without an agreement file in `production/agreements/` is a refusal.

**Skill source:** `.claude/skills/npc-ai-engineer/SKILL.md`

## Cases
1. A path outside the audio prefixes exits 0.
2. `design/audio/` without `--agreement` exits 1.
3. An agreement is an existing file under `production/agreements/`.
4. The package does not add a character that is not in the approved state.

## Automatic tests (no LLM)
`python tools/test_agent_skills.py`

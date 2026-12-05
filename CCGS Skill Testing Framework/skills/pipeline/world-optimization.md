# Spec: /world-optimization (WORLD_OPTIMIZATION)

**Contract:** A performance number comes from an existing measurement file. Without the file the script exits 2.

**Skill source:** `.claude/skills/world-optimization/SKILL.md`

## Cases
1. A missing `--source` exits 2.
2. A missing file exits 1.
3. An existing file exits 0 and requires numbers to be quoted only from it.
4. Pakiet nie edytuje cudzej mapy ani kodu.

## Automatic tests (no LLM)
`python tools/test_agent_skills.py`

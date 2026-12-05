# Spec: /ue5-blueprint-specialist (UE5_BLUEPRINT_SPECIALIST)

**Contract:** Blueprint graph procedure. It does not create an asset without a source. `bAutoApproveScripts` stays `false`.

**Skill source:** `.claude/skills/ue5-blueprint-specialist/SKILL.md`

## Cases
1. `scripts/consent.py` exits 0 when auto-approve is off.
2. A graph change waits for the user's consent.
3. Klasa C++ potrzebna grafowi idzie do pakietu UE5_CPP_PROGRAMMER.

## Automatic tests (no LLM)
`python tools/test_agent_skills.py`

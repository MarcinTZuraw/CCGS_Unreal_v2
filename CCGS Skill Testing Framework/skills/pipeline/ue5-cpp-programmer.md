# Spec: /ue5-cpp-programmer (UE5_CPP_PROGRAMMER)

**Contract:** C++ procedure for the UE 5.7.4 and UE 5.8.4 pins. It does not edit `design/narrative/`. It does not change the pin. A missing behavior description is a gap.

**Skill source:** `.claude/skills/ue5-cpp-programmer/SKILL.md`

## Cases
1. `scripts/pin.py` prints the Unreal Engine 5.7.4 and 5.8.4 pins and the project line and exits 0.
2. A write to `design/narrative/` is a boundary refusal, not an edit.
3. A missing mechanism goes into a gap, not into a new class.
4. A compile through UnrealClaude waits for consent. Auto-approve stays off.

## Automatic tests (no LLM)
`python tools/test_agent_skills.py`

---
paths:
  - "design/narrative/**"
  - "design/audio/**"
  - "assets/audio/**"
  - "Content/Audio/**"
  - "Source/**"
  - "src/**"
---

# Responsibility boundaries

Spec: `docs/TEAM-SYSTEM-SPEC.md` section 19. User doc (Polish): `docs/TEAM-SYSTEM.md`.
Source of truth: `production/team/boundaries.json`. This rule does not widen `owns`.

## C++ does not edit story documentation

Agents with discipline `cpp` (`unreal-specialist`, `lead-programmer`, `gameplay-programmer`, `engine-programmer`, `network-programmer`, `tools-programmer`, `ui-programmer`, `ue-gas-specialist`, `ue-replication-specialist`) must not create or edit anything under `design/narrative/`.

A code change that implies a story change is a gap for `narrative-director`, not a doc edit. Do not "keep the bible in sync" yourself. `locks.py acquire` on that path exits 1 and writes no lock. The PreToolUse guard blocks the write when the caller is known.

`ue-blueprint-specialist` is not in this discipline. Story docs are still outside that agent's `owns`.

## NPC AI does not touch audio without agreement

`ai-programmer` must not edit `design/audio/`, `assets/audio/`, `Content/Audio/`, `Source/Audio/` or `src/audio/` until `audio-director` grants an agreement:

```bash
python tools/team.py boundary request --from ai-programmer --with audio-director --path <path> --task <id> --summary "<why the NPC change needs audio>"
python tools/team.py boundary grant AG-0001 --by audio-director
```

A bark, cue id, bus or sound asset is an audio change even when the behavior tree is the reason. The grant lasts 72 hours and only covers the path that was requested (a file, or a directory prefix).

## The technical director sees the whole project

`technical-director` does not apply these edits on anyone's behalf. Every refusal, request, grant, refusal and agreed write is on `production/impacts/_BOARD.md`:

```bash
python tools/team.py boundary impacts
```

The effect text names what the rest of the project would feel — story readers, NPC behavior, the audio bank — including when the write was stopped. A row on the board is not permission to retry the write.

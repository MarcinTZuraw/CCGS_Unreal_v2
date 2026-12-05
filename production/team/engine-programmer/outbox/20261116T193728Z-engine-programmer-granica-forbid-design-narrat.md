---
from: engine-programmer
to: technical-director,narrative-director
subject: Boundary forbid design/narrative/x.md
kind: boundary
ref: IM-0001
created: 2026-11-16 19:37
status: unread
---

Verdict: forbid
Path: design/narrative/x.md
Task: -
Rule: cpp-no-story-docs

A C++ agent does not change story documentation on their own. The meaning of the story stays with narrative-director. A code change that moves that meaning goes in as a gap, not as a document edit.

Effect on the whole project:
The story document stays untouched, so dialogue, lore, and the systems that read it do not change with this write. C++ code can still change behavior that the story does not describe — the technical director sees the divergence, and narrative-director fills the gap, not the C++ agent.

Board: production/impacts/_BOARD.md

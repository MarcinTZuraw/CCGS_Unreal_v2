---
id: {{id}}
from: {{from}}
to: {{to}}
task: {{task}}
status: open
created: {{created}}
locks_held: {{locks}}
---

# Handoff {{id}}

> A handoff is a COMPLETE task transfer. The receiver must be able to continue without asking the sender anything.
> Created with `python tools/team.py handoff new`; status flow: open -> accepted -> done (or rejected with a reason).

## Goal
(One paragraph: what must exist when this task is finished, and why.)

## Context
(Decisions already taken, links to GDD/ADR/story, what was tried, constraints, engine version.)

## Files
(Every file touched or to be touched, with state: done / in progress / untouched. Repo-relative paths.)

## Locks held
(Locks the sender holds on those files. Sender: release them. Receiver: acquire your own with your agent name:
`python tools/locks.py acquire <path> --owner <you> --task <task-id>`.)

## Acceptance criteria
- [ ] (testable criterion 1)
- [ ] (testable criterion 2)

## Open questions
(Anything unresolved; who can answer. Missing data -> also log with `/gap-fill`.)

## Next owner
{{to}} (supervising: the sender's reviewer, see production/team/hierarchy.json)

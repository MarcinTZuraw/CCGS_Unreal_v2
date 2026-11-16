---
id: {{id}}
subject: {{subject}}
author: {{author}}
reviewer: {{reviewer}}
peer_reviewer: {{peer}}
status: pending
created: {{created}}
---

# Review {{id}}

Two checks per deliverable: `reviewer` (hierarchy sign-off) and `peer_reviewer` (lateral supervision).
Set the outcome with `python tools/team.py review set <id> approved|changes-requested`.

## Checklist
- [ ] Acceptance criteria / story definition met
- [ ] Work stayed inside the author's owned paths (or a handoff authorises the rest)
- [ ] Files were locked while edited; no stale locks left
- [ ] Engine conventions respected (project rules in .claude/rules/, the project's asset policy for Content/ and SourceArt/)
- [ ] Tests / validation evidence attached or referenced
- [ ] Journal entry written, previous-day memory will be accurate
- [ ] Missing data logged in production/gaps/ instead of guessed

## Findings
(Reviewer: findings with file:line. Peer reviewer: findings.)

## Verdict
(approved / changes-requested + reason)

# Team memory

Three levels for the next session. `python tools/team.py briefing <agent>` generates them into `production/memory/briefing/<agent>.md` (the directory is in `.gitignore`, the file is created anew).

| Level | Durable notes | What else the report reads |
|---|---|---|
| 1. Personal | `notes/personal/<agent>.jsonl` | role and skills from `production/team/hierarchy.json`, this agent's journal |
| 2. Team | `notes/team/<department>.jsonl` | department members, open handoffs inside the department |
| 3. Central | `notes/project.jsonl` | `project.yaml`, `docs/architecture` (if present), open gaps, director decisions |

Note: `python tools/team.py note personal|team|project --agent <agent> --kind <kind> --text "..."`.

`previous-day.md` is a separate English digest of the journal. It stays.

The report does not invent architecture or files. No entry means no record.

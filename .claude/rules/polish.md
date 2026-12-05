---
paths:
  - "**/*"
---

# Language and encoding

- **Conversation with the owner:** Polish.
- **CCGS content:** English only. Documents, prompts, skills, agent text, and skill-index keywords are English. Do not add a Polish copy of the same text. A second language spends tokens, and the models match English terms more reliably.
- **Code:** identifiers, file names, and technical comments in English. File and directory names are ASCII, with no spaces in paths that enter an engine (`res://` or `/Game/`).
- **Encoding:** UTF-8 (no BOM) for `.md`, `.gd`, `.json`, `.yaml`, `.tscn`, `.tres`. Save PowerShell 5.1 scripts as UTF-8 **with** BOM; in PowerShell sessions set `[Console]::OutputEncoding=[Text.UTF8Encoding]::new()`.
- **Shipped game text:** through the engine localization system, never hardcoded in scripts. The kit itself stays English.

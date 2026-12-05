# Tasks

Each task has an owner, a reviewer, and acceptance criteria. `TK-*.json` files are created through `python tools/team.py task new`.

Closing (`task finish`) refuses when any dependency in `depends_on` is not `done`, or when the reviewer has not yet accepted the task. Closing a task that others wait on unblocks those whose dependencies are already met.

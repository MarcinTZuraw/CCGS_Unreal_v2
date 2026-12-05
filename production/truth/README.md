# Project truth

`PROJECT_TRUTH.md` in the kit directory is the only approved version of the state. `approval.json` holds the SHA-256 digest of that file.

`python tools/team.py truth check` exits with code 1 when the file and the digest diverge. A directorate member or `user` approves: `python tools/team.py truth approve --by producer`.

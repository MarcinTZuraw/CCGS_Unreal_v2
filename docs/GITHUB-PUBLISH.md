# CCGS_Unreal_v2 — description, operator manual, GitHub publish

Kit English. Not legal advice. Agents do not add a GitHub remote, commit, or push
unless the owner asks in that session.

## 1. What this kit is

**CCGS_Unreal_v2** is a local Unreal Engine 5.7.4 / 5.8.4 studio kit: 39 agents,
557 skills, team locks/handoffs, toolchain gate, WGL allowlisted sync, and a
desk UI. It is derived from Claude Code Game Studios (MIT) and extended in this
edition (`wlasny_PP` original work).

Unreal Engine, Claude Code, and a local WGL tree are **not** in the GitHub
upload. Bind them per machine in gitignored `project.local.yaml`.

### GitHub repository name

Use **`CCGS_Unreal_v2`**. Do **not** name the public repository
`Claude-Code-Game-Studios` or any title that embeds Anthropic’s “Claude” mark.
`docs/RELEASE-READINESS.md` (trademark section) records the risk: accurate
plain-text “works with Claude Code” is allowed; using Claude in a product or
repository brand can look like affiliation. This is not a DMCA finding; it is
a naming choice to stay inside Anthropic’s public trademark guidance.

## 2. Dual MIT copyright

`LICENSE` (required notice in every copy or substantial portion):

```text
MIT License

Copyright (c) 2026 CCGS (Claude Code Game Studios framework)
Copyright (c) 2026 DCSTUDIOGAM3 (this edition)
```

The second line is the copyright for this edition, signed **DCSTUDIOGAM3**.
Keep the full MIT permission text unchanged.

Also ship:

| File | Role |
|---|---|
| `LICENSE` | Dual MIT copyright + permission text |
| `NOTICE` | Short attribution for this edition |
| `THIRD_PARTY_NOTICES.md` | Adopted MIT/Apache copies |
| `docs/third-party-licenses/` | Full third-party licence files |
| `LICENSE-COMMERCIAL-TEMPLATE.md` | Optional extra terms; does not replace MIT |

## 3. Sanitize tool — `tools/sanitize_for_github.py`

Two modes. Scan does not rewrite files. Rewrite is owner-gated.

| Mode | Command | Who | Effect |
|---|---|---|---|
| Scan (default) | `python tools/sanitize_for_github.py --mode tracked --json` | Agents or owner | Read-only leak scan (paths, tokens, local config, `.gitignore`) |
| Rewrite dry-run | `python tools/sanitize_for_github.py --by user --dry-run` | Owner only | Print redactions; write nothing |
| Rewrite | `python tools/sanitize_for_github.py --by user` | Owner only | Redact personal paths in text files; log `production/session-state/sanitize-log.json` |

Exit codes: **0** OK, **1** scan findings, **2** usage, **3** ENV_BLOCKED / kit root / git missing.

`--by` must be exactly `user`. Any other value (or `--dry-run` without `--by user`)
exits **3** (`ENV_BLOCKED`). Agents must not pass `--by user`.

Rewrite redactions (order: more specific first):

- `C:\Users\<name>` → `C:\Users\<REDACTED_USER>`
- `/home/<name>` and `/Users/<name>` → `/home/<REDACTED_USER>` or `/Users/<REDACTED_USER>`
- `D:\`…`Z:\` paths (except `?:\Users\`) → `<drive>:\<REDACTED_PATH>`
- the string `project.local.yaml` in file **bodies** → `project.local.yaml (gitignored)`

Skipped: `.git`, `__pycache__`, `node_modules`, `_DO_USUNIECIA`,
`project.local.yaml` itself, binaries, and the sanitizer / its tests
(so sample strings in tests stay intact).

The kit tree was already cleaned of personal home paths in tracked docs.
Prefer **scan** before every publish. Use **rewrite** only if scan still
reports profile paths you want auto-redacted. Review `--dry-run` first:
the `D:`–`Z:` rule is broad and can touch examples.

## 4. Step-by-step (owner)

From the kit root (`CCGS_Unreal_v2`).

```text
python -m unittest tools.test_sanitize tools.test_sanitize_for_github -v
python tests/lint/test_no_personal_refs.py
python tools/sanitize_for_github.py --mode tracked --json
```

Owner-only rewrite preview (do not run as an agent):

```text
python tools/sanitize_for_github.py --by user --dry-run
```

If the dry-run list is acceptable:

```text
python tools/sanitize_for_github.py --by user
```

Inspect the log (gitignored session state):

```text
python -c "print(open('production/session-state/sanitize-log.json', encoding='utf-8').read())"
```

Confirm `LICENSE` still has both copyright lines.

Commit and push **only if you ask**. Suggested local commit (no remote):

```text
git add LICENSE NOTICE README.md docs/GITHUB-PUBLISH.md tools/sanitize_for_github.py tools/test_sanitize.py tools/test_sanitize_for_github.py
git commit -m "chore: dual MIT copyright and GitHub sanitize operator docs"
```

Optional archive of HEAD (still not a GitHub upload):

```text
git archive --format=zip --output=ccgs_public_release.zip HEAD
```

Create an **empty** GitHub repository named `CCGS_Unreal_v2`. Then, only when
you instruct an agent:

```text
git remote add origin https://github.com/<account>/CCGS_Unreal_v2.git
git push -u origin HEAD
```

Never commit `project.local.yaml`, `.env`, keys, `production/session-state/`,
engine binaries, or `_DO_USUNIECIA/`. Do not force-push `main`. After a public
push, rotate any secret that slipped through; do not rewrite history to hide it.

Fill `<set before sale>` in `README.md`, `SECURITY.md`, `SUPPORT.md`,
`CODE_OF_CONDUCT.md`, and `.github/FUNDING.yml` once the URL exists.

## 5. Test results (2026-12-05)

Run from the kit root after the dual-copyright lines and sanitizer merge.
Host: Windows. Interpreter: project Python on PATH.

### 5.1 Unit tests — rewrite helpers and leak scan

Command:

```text
python -m unittest tools.test_sanitize tools.test_sanitize_for_github -v
```

Result: **16 tests, 0 failures, 0.549 s, OK.**

| Test | Result |
|---|---|
| `TestSanitize.test_windows_user_path` | ok |
| `TestSanitize.test_unix_home_path` | ok |
| `TestSanitize.test_drive_letter_path` | ok |
| `TestSanitize.test_skip_git_dir` | ok |
| `TestSanitize.test_skip_local_config` | ok |
| `TestSanitize.test_no_false_positives` | ok |
| `TestSanitize.test_rewrite_blocked_without_user` | ok (exit 3 unless `--by user`) |
| `SanitizeForGithub.test_clean_tree_is_exit_0` | ok |
| `SanitizeForGithub.test_openai_key_is_finding` | ok |
| `SanitizeForGithub.test_user_profile_path_is_finding` | ok |
| `SanitizeForGithub.test_placeholder_assign_is_clean` | ok |
| `SanitizeForGithub.test_tracked_local_yaml_is_finding` | ok |
| `SanitizeForGithub.test_missing_gitignore_pattern_is_finding` | ok |
| `SanitizeForGithub.test_missing_root_is_exit_3` | ok |
| `SanitizeForGithub.test_rewrite_requires_by_user` | ok |
| `SanitizeForGithub.test_scanner_samples_match_integrity` | ok |

`--by agent --dry-run --json` returns code **3** (`ENV_BLOCKED`). `--dry-run` without `--by user` also returns **3**.

### 5.2 Personal-path lint (tracked files)

Command:

```text
python -W ignore tests/lint/test_no_personal_refs.py
```

Result: **3 tests, OK** (1.596 s). Gitignored `project.local.yaml` is not scanned.

### 5.3 Tracked leak scan (read-only)

Command:

```text
python tools/sanitize_for_github.py --mode tracked --json
```

Last successful run on this tree (same day, after path cleanup, before this
doc pass): **exit 0**, `files_scanned` **1835**, `findings` **[]**.

Rewrite (`--by user`) was **not** executed in that session. Agents must not
run it. Owner: `--dry-run` first.

### 5.4 LICENSE notice

Both copyright lines are present:

- `Copyright (c) 2026 CCGS (Claude Code Game Studios framework)`
- `Copyright (c) 2026 DCSTUDIOGAM3 (this edition)`

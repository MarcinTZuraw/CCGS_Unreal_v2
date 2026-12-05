# Studio week PRO — CCGS alignment

Refines the useful slices of an external “enterprise on Claude Code” sketch
so they sit on this kit. Functions 1–5 are wired (2026-12-05): `week_desk.py`, `ue_run.py chain`, `shot_baseline.py`, `prod_snapshot.py`, `cost_ledger.py`.

PRO here means: **the same local chain every week as a release**, file-backed,
stdlib-only tools, `--by user` on anything that pins or restores. It does not
mean Jenkins, Chart.js, FAISS, or a dollar dashboard.

Pins: Unreal Engine **5.7.4** and **5.8.4**. Local Git only
(`docs/standards/local-only-vcs.md`). Token budget for agents is
`docs/AGENT-CONTEXT-BUDGET.md` (not this file). Engine API pins are
`docs/UE-API-TRUTH.md`.

Owners: `producer` (week desk, ledger), `qa-lead` (chain verdicts, shot
baselines), `devops-engineer` (snapshot of gitignored production), 
`tools-programmer` (runners), `technical-director` (policy), `performance-analyst`
(CSV/Insights compare — already a skill).

## Already in the kit (do not rebuild)

| Sketch need | Existing surface |
| --- | --- |
| How the sprint is going | `/sprint-status`, `python tools/team.py status`, journals, gaps, `step.py` |
| Local “CI” | `python -m unittest discover -s tools -p "test_*.py"`; `gate_precheck.py phase` |
| Build / test / shot / package | `python tools/ue_run.py build\|test\|shot\|package\|launch` (exit 0/1/2/3) |
| Test verdict ≠ process exit | `run_tests.py` `index.json`; `ue_run.py test` reads it |
| Screenshot capture | `ue_run.py shot --map … --copy-to production/qa/evidence/<story>/…png` |
| Perf regression | skill `ue-perf-regression-compare` (two CSVs or two Insights exports, same pin) |
| Session restore | `production/session-state/active.md`, `/day-start`, `team.py briefing` |
| Park instead of delete | `/safe-delete` → `_DO_USUNIECIA/` |
| BP / data / assets | `ue_bp_compile_report.py`, `ue_data_validation.py`, `asset-audit` |
| Loc | `/localize` |
| Proof on `step.py ok` | `--files`, `--evidence` (SHA-256), or `--verify` |

## Refused (do not adopt)

| Sketch item | Why it fails CCGS PRO |
| --- | --- |
| `production/dashboard.html` + Chart.js | Kit is not a browser product. `studio-gui/` already exists if a panel is needed later |
| `tools/pipeline.py` + `production/pipeline.yaml` | Second orchestrator next to `ue_run` + `gate_precheck` |
| Token hook on `~/.claude/projects/` | Machine/session identity; estimates would STOP work on a lie |
| `BUDGET_EXCEEDED` from estimated tokens | Same |
| RAG / FAISS / MiniLM | Loads more context than `skill_index --top 2`; not stdlib |
| SSIM / OpenCV / scikit-image | New dependency; visual “similarity” is not a kit fact |
| Auto-baseline on first green | Pins are `--by user` only (same rule as script pins and truth) |
| `session-restore.py` | Duplicates `/day-start` |
| `workspace.py` for 2–3 UE games | One pin, one `.uproject` per session |
| `agent-analytics.py` “star agent” | Vanity; fail rate is already `step.py` STOP + gaps |
| Clang-tidy / cppcheck wrapper | UBT is the C++ gate; extra linters only if `toolchain.py` status is `ready` and the owner names them |
| XLIFF pipeline from scratch | Use `/localize` |
| GitHub Actions as the week loop | Template unused by owner decision |

The sketch’s **rules** (exit 0/1/2/3, `--by user`, `production/` + `tools/`, no remote, SHA-256 before editor Python, `tools/test_*.py` first) stay. The tool list above does not satisfy them.

---

## Function 1 — Week desk (observability without a dashboard)

**Intent.** After three weeks the owner can read **one file** and see: open STOP, open gaps, step state, last Unreal command if any, sprint file if any. No Chart.js. No token guesses.

**Binding.**

1. CLI: `python tools/week_desk.py` (optional `--out FILE`). Stdlib. Read-only on the live tree.
2. Sources (skip missing as `NOT ASSESSED`, never invent):
   - `python tools/step.py status --strict` (exit code + JSON if the tool already prints it)
   - `python tools/team.py gap list --status open` (or the equivalent list the CLI already has)
   - `production/STOP` present or absent
   - newest file under `production/sprints/` (name only + mtime)
   - newest `Saved/CCGS/` log **if** `project.local.yaml` names a `.uproject` and that folder exists; else omit
   - `python tools/team.py scenario check` as a line: complete / INCOMPLETE (do not STOP the desk)
3. Output: UTF-8 text, under ~40 lines, English. Default write:
   `production/session-state/week-desk.txt` (already gitignored via `session-state/`).
   `--json` prints `{ok, code, message, data}` like `ask.py`.
4. Exit: 0 always when the report was written (a red project is still a successful desk). 2 usage. 3 only if the kit root cannot be found.
5. Slash: producer may call this from `/sprint-status` as an extra command, or a thin `/week-desk`. Do not add `/metrics-daily` and `/metrics-weekly` as two products.

**Do not.** Parse Claude logs. Count Content/ bytes as a quality metric. Rank agents. Embed HTML.

**PRO bar.** A cold reader can resume the week from this file plus `active.md` checkpoint without opening the chat.

---

## Function 2 — Release-same Unreal chain (not a second pipeline)

**Intent.** “Green” means the **same** commands as a release candidate, not a new YAML of stages.

**Binding.**

1. No `pipeline.yaml`. Add `python tools/ue_run.py chain [--steps kit,build,test,shot] [--map …] [--copy-to …]`.
2. Default steps when a `.uproject` resolves: `kit,build,test`. `shot` only if `--map` is passed. `package` only if `--out` is passed (cook is expensive; not weekly by default).
3. `kit` = `python -m unittest discover -s tools -p "test_*.py" -q` from the kit root. Fail → chain FAIL, do not start Unreal.
4. Later steps call the existing `cmd_build` / `cmd_test` / `cmd_shot` / `cmd_package` functions (same timeouts, UBT guard, test JSON verdict).
5. Stop at the first non-zero. Preserve that command’s exit and verdict (`PASS` / `FAIL` / `USAGE` / `ENV_BLOCKED` / `TIMEOUT`).
6. `--json` is one object: `steps: [{name, code, verdict, message}]`.
7. No `.uproject` / no engine → `kit` still runs; Unreal steps are `ENV_BLOCKED` (3), not a fake PASS.
8. `gate_precheck.py phase` stays the **document** gate. Chain is the **engine** gate. Do not merge them into one script.

**Do not.** Screenshot-baseline inside the chain unless the owner passed `--baseline` (function 3). Do not run MCP. Do not `git commit`.

**PRO bar.** A shipping week and a Tuesday week differ only in whether `--out` / `--map` were passed, not in which tool was used.

---

## Function 3 — Shot baseline (identity, not SSIM)

**Intent.** Know whether this week’s `HighResShot` is the **same file** the owner pinned. Do not claim perceptual quality.

**Binding.**

1. Manifest: `production/qa/baselines/manifest.json` (gitignore this file and `*.png` under that folder, same pattern as `production/qa/truth/*.json`). Schema: `path` (relative to kit root), `sha256`, `width`, `height`, `map`, `engine` (`5.7`|`5.8`), `by: user`, `date`.
2. Pin: `python tools/shot_baseline.py pin --file PNG --map /Game/… --engine 5.7|5.8 --by user`. Agent cannot pin. Overwrite of the same `path` is allowed only `--by user`.
3. Compare: `python tools/shot_baseline.py compare --file PNG`. Read PNG **IHDR** with stdlib `struct` (width/height); SHA-256 of bytes. Do not decode pixels. Do not SSIM.
4. Verdicts:
   - no manifest row → `NOT ASSESSED` (exit 3)
   - SHA match and IHDR match → `PASS` (0)
   - SHA mismatch and/or IHDR mismatch → `FAIL` / `REGRESSION_DETECTED` (1) with both hashes and sizes
   - missing current file → `USAGE` (2)
5. `ue_run.py chain` may call compare **after** shot only when `--baseline` is set. Missing baseline remains NOT ASSESSED and does not paint the chain green.
6. Unrelated: CSV/Insights stay on `ue-perf-regression-compare`. Do not mix a PNG hash with a frame-time table.

**Do not.** Auto-pin. Image libraries. Tolerance percentages (they imply SSIM). Store engine install paths in the manifest.

**PRO bar.** A changed lighting pin is a red hash the owner accepts or rejects, not a 0.92 SSIM that nobody can explain.

---

## Function 4 — Gitignored production snapshot (resilience without restore-as-delete)

**Intent.** Journals, locks, gaps, session-state, truth JSON and baselines can vanish while Git stays clean. Snapshot that tree. Do not snapshot the engine, `Content/`, or `.git`.

**Binding.**

1. CLI: `python tools/prod_snapshot.py snapshot --by user` and `… restore --id STAMP --by user`.
2. Pack (stdlib `tarfile` + SHA-256 of the archive) into `backups/` (gitignore the folder). Include only:
   `production/journal`, `production/locks`, `production/gaps`, `production/handoffs`,
   `production/session-state`, `production/qa/truth`, `production/qa/baselines`,
   `production/questions` if present. Skip `*.lock` contents that are live PIDs if the tar would be empty of those files — still include the directories.
3. Manifest next to the tar: `SHA256  filename` plus included paths. Do not put engine paths in it.
4. Restore **never** writes onto the live tree in one step. It extracts to
   `_DO_USUNIECIA/restore-<STAMP>/` and prints the copy-back commands. The owner copies. Agents do not `shutil.rmtree` live `production/`.
5. Rotation: keep 7 tars in `backups/`. Older tars are **moved** to `_DO_USUNIECIA/backups/` (same as `/safe-delete`), never `Remove-Item`. Move is `--by user` or happens only during `snapshot --by user`.
6. Exit 0 packed/extracted; 1 archive missing/hash mismatch; 2 usage; 3 `--by` not `user`.

**Do not.** `git reset --hard`. Restore that replaces `production/` in place. Snapshot of `UE_ROOT` or the game `Content/`. Duplicate `/day-start`.

**PRO bar.** Loss of a Claude session is “open `week-desk.txt` + last snapshot extract”, not a week of journal gone.

---

## Function 5 — Owner cost ledger (optional; no FinOps hook)

**Intent.** If the owner wants AI cost as a budget line, they **type** the number. The kit does not scrape Claude.

**Binding.**

1. `production/finance/cost-ledger.json` gitignored.
2. `python tools/cost_ledger.py add --usd N --by user --note "…"` / `report`.
3. Read-only report may appear as one line on the week desk when the file exists.
4. No exit-3 STOP on a daily cap. No `project.yaml budget.daily_usd` enforcement until the owner writes a later question and answers it. This function is a notebook, not a gate.

**Do not.** Read `~/.claude`. Estimate tokens from prompt length. Block agents.

---

## Implementation order (deployed 2026-12-05)

1. Function 1 `week_desk.py` + tests (no Unreal).
2. Function 2 `ue_run.py chain` + tests with `--dry-run` and missing engine = 3.
3. Function 3 `shot_baseline.py` + gitignore + tests on a tiny fixture PNG (IHDR + hash).
4. Function 4 `prod_snapshot.py` + gitignore `backups/` + tests in a temp dir (no live `production/` clobber).
5. Function 5 `cost_ledger.py` last, only if the owner still wants the notebook.

Do not start 2–4 until 1 has `tools/test_week_desk.py` green.

## Out of scope

AGENT-CONTEXT-BUDGET (separate spec). UE-API-TRUTH pins. KEEP / PROTEUSZ. Plugin allowlist. Polish conversation / English artefacts. Rewriting 39 agents.

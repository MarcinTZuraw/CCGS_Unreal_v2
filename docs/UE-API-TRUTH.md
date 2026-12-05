# Engine API truth and MCP — CCGS alignment

Refines seven ideas from an external Unreal-MCP sketch so they sit on this kit.
They are **not** implemented by this file. Do not copy a `GameFactory/` tree, FastAPI
gateway, GitHub Actions, or a 5.9 preview track.

Pins: Unreal Engine **5.7.4** and **5.8.4** only (`project.yaml` `engine.version`).
Owners: `technical-director` (policy), `tools-programmer` (runners), `qa-lead` (test
verdicts), `unreal-specialist` (API notes in skills), `producer` (consent). Game facts
stay in `PROJECT_TRUTH.md`. This file is about **engine and tool surface**, not lore.

## Already in the kit (do not rebuild)

| Need | Existing surface |
| --- | --- |
| Headless editor Python with timeout and process-tree kill | `python tools/ue_run.py python --script FILE` (`CCGS_UE_SETUP_TIMEOUT`, default 2700 s) |
| 5.8 MCP client entry, localhost only | `python tools/ue_run.py mcp --port N --write .mcp.json`; `docs/UNREAL-MCP-58.md` |
| 5.7 editor work without built-in MCP | same `ue_run.py python` or `test`; optional UnrealClaude stays optional (`docs/UNREALCLAUDE.md`) |
| Skill pick by pin | `python tools/skill_index.py "<task>" --pin 5.7\|5.8` (default `--top 2`); `--allowlist` uses `engine_plugins` |
| Plugin graph for the pin | `tools/engine_plugin_deps.json` |
| Test verdict not equal to process exit | `.claude/skills/ue-headless-tests/scripts/run_tests.py` `parse_report` (`index.json`) then log lines; `ue_run.py test` reads that JSON |
| MCP write fail-closed | `tools/locks.py` matcher `mcp__.*__(write\|edit\|create\|move\|delete\|remove\|rename).*` |
| Consent and gaps | `python tools/ask.py`, `python tools/step.py`, `python tools/gate_precheck.py` |
| Import channel | `ue-import-interchange`: terminal Interchange only, never MCP |
| Community UnrealMCP / remote `execute_python` | refused (`docs/UNREALMCP.md`) |
| Logging / init / Target.cs per pin | `ue-logging-and-assertions`, `ue-cpp-editor-tools`, `ue-cpp-module-build-system` |

## Point 1 — Pin, guard, consent, run, hash

Map the sketch's `pin.py` / `approve.py` / FastAPI `guard_call` onto the team tools. Do not add a second approval product.

1. **Pin (script identity).** An editor Python file under the repo is identified by path relative to the kit root and SHA-256 of its bytes. The pin list lives in `production/qa/truth/script-pins.json` (local evidence; do not treat it as `PROJECT_TRUTH`). Only the user adds a pin (`--by user` style, same rule as truth approve). An agent does not pin its own script.
2. **Guard (before the editor).** `ue_run.py python` is the only runner. If the script is not pinned, or the hash drifted, the run is **ENV_BLOCKED / FAIL** and does not start Unreal. The message shows on-disk vs pinned SHA-256 and the same owner command (`pin --script FILE --by user`). Guard runs in the Python process **before** `UnrealEditor-Cmd`; it does not sit on the game thread and does not hold `ue_ubt_guard` except for the existing TargetInfo prewarm. Agents never pin.
3. **Consent.** Missing pin or a first-time script is a question through `python tools/ask.py`, not a silent allow. `step.py begin` still wraps the task. Directorate agents do not auto-approve.
4. **Run.** `python tools/ue_run.py python --script <file> --engine 5.7|5.8`. Logs stay under `<project>/Saved/CCGS/`. Timeout kills the tree (`ue_run.run`).
5. **Hash (probe result).** After a successful probe, write `production/qa/truth/api_truth_<5.7|5.8>.json` with `truth_hash` over a canonical copy that **drops** `probed_at`, `built_at`, log paths, URLs, and `truth_hash` itself before hashing. That hash is not `python tools/team.py truth` and does not rewrite `PROJECT_TRUTH.md`.

MCP `call_tool` that would write, import, spawn, delete, or run arbitrary Python stays denied by locks and by point 7. Read-only `list_toolsets` / `describe_toolset` on 5.8 does not need a script pin.

## Point 2 — Commandlet (editor Python) before MCP for Python

Binding:

- **5.7.4:** no official MCP plugin. Probe and scripts = `ue_run.py python` only.
- **5.8.4:** MCP is optional, Experimental, off until the `.uproject` enables `ModelContextProtocol` and `AllToolsets` (owner risk). Python still goes through `ue_run.py python`. MCP is for `list_toolsets`, `describe_toolset`, and an inner `call_tool` only after `describe_toolset` (point 7).
- `PythonScriptPlugin` is on the engine plugin allowlist; it must be **Enabled** in the game `.uproject` or the python command is NOT ASSESSED.
- Sentinel in the editor log (when a probe script is added later): `CCGS_TRUTH_JSON:` followed by one JSON object. Do not use a `GF_` prefix from the sketch.
- Transport timeout: OS-enforced via `ue_run.py` (`Popen.wait` + `kill_tree`). Do not treat an MCP HTTP timeout as a substitute.

## Point 3 — Merged API truth, `confidence: partial` is valid

Four sources, each optional; missing source is listed in `missing_sources`:

| Source | How this kit fills it | When missing |
| --- | --- | --- |
| `mcp_toolsets` | 5.8 only: HTTP `tools/list` / `list_toolsets` against the URL from `ue_run.py mcp` (127.0.0.1). Evidence already recorded 2026-11-27 in `docs/UNREAL-MCP-58.md` | 5.7 always missing; 5.8 if plugins off |
| `python_api` | Probe script run with `ue_run.py python`; parse `CCGS_TRUTH_JSON:` from `editor.log` | plugin off or no sentinel |
| `host_plugins` | Game `.uproject` `Plugins[]` plus `project.yaml` `engine_plugins` for the pin and `tools/engine_plugin_deps.json`. Do **not** `rglob` the whole Engine `*.uplugin` tree by default | no `.uproject` → NOT ASSESSED |
| `cpp_symbols` | Optional later grep of **installed** engine headers for a small allowlist of names already in skills. Cap the walk. | default **missing** → `confidence: partial` |

`confidence` is `full` only when no source is missing **and** both pins the project claims were probed. `partial` is the honest start, not a failure.

Do not invent tool names. Do not store engine install paths in the repo (keep `UE_ROOT_*` / `project.local.yaml`).

## Point 4 — Skill gate on top of `skill_index.py`

Do not replace keyword ranking. After `resolve()`:

| Status | Meaning in CCGS |
| --- | --- |
| `OK` | Skill is in the top hits, pin matches `engine` in the catalog, plugin is `none` or on the allowlist (and not `Enabled: false` in `.uproject` when `--allowlist --uproject` is used) |
| `DEGRADED` | Hit is usable as documentation only: plugin off, or truth `confidence: partial` and the skill lists a Python/MCP symbol in `missing_sources` |
| `UNSUPPORTED` | Catalog `engine` does not include the pin (already dropped today) or inner MCP tool unknown (point 7) |
| `NEEDS_RESTART` | Only if the skill already says the editor must restart; the index does not guess |

Agents still pass `--top 2` and still write `Skills loaded:`. A `DEGRADED` hit is `NOT ASSESSED` for the live API, the SKILL.md may still be read for procedure. No GameFactory skill pack, no nightly 300-skill matrix.

## Point 5 — QA verdicts

`run_tests.py` already:

- prefers `<report>/index.json` (`parse_report`);
- falls back to `Test Completed. Result={...}` lines;
- returns `CRASH` / `TIMEOUT` / `NO_TESTS` / `ENV_BLOCKED`;
- treats only `PASS` as success.

`ue_run.py test` uses that JSON `verdict`, not the raw editor exit code, except boot mode which still uses RunUAT exit.

When implementing this point, **document and test** that rule; do not add a second parser. Map Check and smoke lists stay with `qa-tester` / `tests/smoke/` and `smoke-check`. Perceptual VLM scoring is out of scope.

## Point 6 — Pin-specific API notes stay in existing skills

Do not generate C++ macros or a `ProjectLogging.h` in the game.

| Sketch claim | CCGS fact to keep |
| --- | --- |
| `UE_LOGF` / ConvertUELog.py | 5.8 notes mention `UE_LOGF`; this kit's skill is `UE_LOG` and structured **`UE_LOGFMT`** (`ue-logging-and-assertions`). Do not switch the project to `UE_LOGF` from the sketch. |
| `OnPostEngineInit` | Already: `FCoreDelegates::GetOnPostEngineInit()`; member `OnPostEngineInit` is `UE_DEPRECATED(5.8)` (`ue-cpp-editor-tools`). |
| `BuildSettingsVersion` | `ue_run.py` / `ue-cpp-module-build-system`: **V6 + Unreal5_7** on 5.7.4, **V7 + Unreal5_8** on 5.8.4. Never `Latest`. |

A later `cpp_symbols` probe may only **confirm** these names in the installed tree. If the probe disagrees with the skill, log a gap; do not invent a third logging API.

## Point 7 — Fail closed on unknown MCP tools

On 5.8 the server (tool-search mode) exposes three tools: `list_toolsets`, `describe_toolset(toolset_name)`, `call_tool(toolset_name, tool_name, arguments)`.

Rules for a later client in this repo (stdlib HTTP, no FastAPI):

1. Call `describe_toolset` before any `call_tool`.
2. If the toolset or inner name is absent from that description, return a structured denial (`FAIL_CLOSED_UNKNOWN_TOOL`) with HTTP 200 JSON-RPC error if talking MCP, or a `ue_run`-style FAIL JSON if talking CLI. Do not guess `execute_tool_script`, `script_path`, or CodeFizz names.
3. Inner names matching write/import/spawn/delete/execute Python are denied even if described, unless the user authorized a **separate** `ue_run.py python` pin (point 1) for that work.
4. One editor, serial calls (game thread). No parallel MCP from several agents.

## Out of scope (still refused)

One-prompt factory; in-game LLM NPC tools; `GameFactory/` layout; FastAPI/Uvicorn gateway; GitHub Actions; engine 5.9; scanning drive E; generating meshes/audio in the kit; enabling experimental MCP plugins without an owner decision; replacing `PROJECT_TRUTH.md` with API truth.

## Wired in the kit (2026-12-05)

| Piece | Command |
| --- | --- |
| Pins, merge, extract, capped C++ grep | `python tools/ue_api_truth.py` |
| Editor probe (pin first) | `tools/ccgs_probe_python_truth.py` via `ue_run.py python` |
| Unpinned editor Python | `ue_run.py python` → `ENV_BLOCKED` (dry-run still prepares the command) |
| Skill statuses | `python tools/skill_index.py "<task>" --pin 5.8 --gate production/qa/truth/api_truth_5.8.json` |
| Read-only MCP 5.8 | `python tools/ue_mcp_readonly.py list\|describe\|call` |
| QA verdict | unchanged: `run_tests.py` `index.json` then log; process exit is not enough |

Local JSON under `production/qa/truth/` is gitignored. How to run a probe: `production/qa/truth/README.md`.

## Implementation order (when asked)

1. Probe script + `CCGS_TRUTH_JSON:` + merge writer that uses `ue_run.py python` and existing plugin lists (points 2–3). `confidence: partial` expected.
2. Script pins + refuse unpinned `ue_run.py python` (point 1), wired through `ask.py` / user pin, not a new product.
3. Optional `--gate` on `skill_index.py` (point 4) reading the merge file if present.
4. Tests that `run_tests.py` verdict remains the QA gate (point 5).
5. MCP read-only client fail-closed (point 7), 5.8 only, after plugins are enabled in the game `.uproject`.
6. Optional capped C++ symbol confirm for names already in skills (point 6). Import of assets stays Interchange commandlet, last and only with a KEEP source.

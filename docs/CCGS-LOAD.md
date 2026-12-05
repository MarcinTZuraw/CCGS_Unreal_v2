# CCGS load guard

**Owner:** `technical-director` (policy), desk watchdog (`tools/ccgs_desk.py`).

Unreal project creation (UBT, editor, cook) is supposed to saturate CPU, GPU and RAM. CCGS must **not** add a 39-agent pile-on or a second heavy desk job on top of that.

## What is capped

| Surface | Cap |
|---|---|
| Live `step.py begin` checkpoints | `CCGS_MAX_LIVE_STEPS` (default **3**). A fourth begin exits 3 (`host_busy`). |
| Desk heavy jobs | One at a time: Unreal chain, WGL sync, VS Code + Unreal project files. Second job → HTTP 503 `BUSY`. |
| START / extra agents | `python tools/ccgs_load.py check` — exit 3 on **OVERLOAD** (RAM ≥ 92% or CPU ≥ 93%) or **STALL** (desk heartbeat older than 25 s). |

Unreal Editor and UBT are **not** killed by this guard. Timeouts already exist in `ue_run.py`.

## Commands

```text
python tools/ccgs_load.py probe
python tools/ccgs_load.py check --agent gameplay-programmer
```

GPU is **NOT ASSESSED** unless `nvidia-smi` answers within 2 s. Missing GPU telemetry is not OVERLOAD.

Desk: `GET /api/health`. Heartbeat file (gitignored): `production/session-state/health.json`.

Env: `CCGS_LOAD_GUARD=0` skips the step cap; `CCGS_LOAD_SKIP_CPU=1` skips the CPU sample (tests).

**QA:** `python tools/ccgs_qa_run.py` (integration + smoke). Six-minute sim: `python tools/ccgs_load_sim.py` (2 min at 50%, 2 min at 70%, 2 min at 90%). Kit smoke: `python tools/ccgs_smoke.py` → `production/qa/smoke-YYYY-MM-DD.md`. Desk `/api/health` is a **quick** probe (no nvidia-smi/tasklist) so it stays under 8 s when Unreal saturates the host.

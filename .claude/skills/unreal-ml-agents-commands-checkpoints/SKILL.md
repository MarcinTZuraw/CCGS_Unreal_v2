---
name: unreal-ml-agents-commands-checkpoints
description: "Run and resume UnrealMLAgents training with ue-agents-learn: --run-id, --resume, --initialize-from, --env, --num-envs, --base-port; checkpoint_interval, keep_checkpoints, results/<run-id> .pt/.onnx. Use when training is launched, resumed or archived."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, ai-programmer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; trainer CLI verified in the upstream ueagents package; plugin not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [tools-programmer, devops-engineer]
  content_kinds: [python, config]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["ue-agents-learn", "run-id", "resume", "initialize-from", "checkpoint", "keep_checkpoints"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: trainer commands and checkpoints (ue-agents-learn, run ids, resume, results layout)

The trainer is a separate Python program; the game is either the editor/packaged build it launches (`--env`) or a running instance it connects to on the base port. Checkpoints are trainer files, not Unreal assets. Several commands in the original recipe (`mlagents-inference`, `--runner=ppo`, `--training-steps`, `--lesson`, `--model_path`, `--save-best-only`) do not exist in this trainer and are replaced below. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- Trainer side (verified in the upstream repository, commit 6e09c8d of 2025-09-17, not in the installed plugin folder): Python packages `ueagents` and `ueagents_envs` 1.0.0, Python >=3.10.1 and <=3.10.12, `torch==2.4.1`, `grpcio==1.66.2`, `protobuf==3.20.3`, `onnx==1.15.0`; CLI `ue-agents-learn <config.yaml>` with `--run-id`, `--resume`, `--initialize-from`, `--force`, `--env`, `--base-port`, `--num-envs`, `--no-graphics` (adds `-nullrhi`), `--results-dir`, `--seed`, `--inference`, `--time-scale`, `--target-frame-rate`, `--capture-frame-rate`; the env launcher passes `-mlAgentPort <port>`. NOT installed on this PC (default Python 3.14; no ueagents/torch in `pip list`); nothing was installed.
- Checkpoint settings (upstream `ueagents/trainers/settings.py`): `checkpoint_interval` (default derived from `summary_freq`), `keep_checkpoints` 5, `even_checkpoints`, `max_steps` 500000, `summary_freq` 50000, `init_path`; saver writes `<behavior>-<step>.pt` and an exported `.onnx`, plus `checkpoint.pt` (`model_saver/torch_model_saver.py`).
- Unreal side: `UAcademy` reads `mlAgentPort=` (default 5004) and logs the port; QUIT from the trainer calls `RequestExit(false)`. Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A training run is started, resumed, forked from earlier weights or archived.
- Parallel environments are needed.

## When not to use

Reward design (`unreal-ml-agents-reward-design`), arena logic (`unreal-ml-agents-environment-setup`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. Create a separate Python 3.10 environment for the trainer (approval needed before installing anything); record the package versions in the run notes.
2. Write the YAML config with a `behaviors:` entry whose key equals `BehaviorParameters.BehaviorName` (the game sends `Name?team=<TeamId>`), and set `max_steps`, `summary_freq`, `checkpoint_interval`, `keep_checkpoints`.
3. Start a new run: `ue-agents-learn cfg.yaml --run-id=<unique id> --results-dir=<run root>`; with an editor already in PIE the trainer waits on the base port, with `--env=<packaged exe>` it launches the game (add `--no-graphics` for `-nullrhi`).
4. Resume the same run with `--resume` (same run id); start a new run from old weights with `--initialize-from=<old run id>`; use `--force` only when overwriting a run is intended.
5. Parallelism: `--num-envs=N` with `--base-port` gives each instance its own port; confirm each Unreal log shows its port.
6. "Best model only" is not a trainer option: keep `keep_checkpoints` high enough, pick the best step from the logged mean reward, and copy that `.pt`/`.onnx` into an archive folder with a note.
7. Archive per run: config YAML, CLI line, trainer log, Unreal log, results folder listing.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| tools-programmer | "Train 500k steps, checkpoint every 10k." | YAML `max_steps: 500000`, `checkpoint_interval: 10000`; CLI `ue-agents-learn cfg.yaml --run-id=maze_v1`; files `<behavior>-10000.pt` ... |
| tools-programmer | "Resume after a crash." | same CLI plus `--resume`; log continues from last step |
| devops-engineer | "Keep experiments apart." | `--run-id=<date_name>` under one `--results-dir`; per-run note with config hash |

## Verify

- Results folder contains `<behavior>-<step>.pt` and `.onnx` files at the configured interval and at most `keep_checkpoints` of them.
- A `--resume` run log continues from the last saved step.

## Gotchas found in the plugin

- `mlagents-inference`, `--runner`, `--training-steps`, `--lesson`, `--model_path`, `--save-best-only` do not exist in `ue-agents-learn`.
- A behaviour key that does not match `BehaviorName` falls back to default settings.
- The exported `.onnx` cannot be run by this plugin (no inference).
- Python 3.14 on the PC is outside the supported range.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `unreal-ml-agents-environment-setup`
- `unreal-ml-agents-behavior-training`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an UnrealMLAgents training run is launched, resumed, parallelised or its checkpoints are managed. Do NOT use it for: Reward design (`unreal-ml-agents-reward-design`), arena logic (`unreal-ml-agents-environment-setup`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record trainer environment and package versions.
3. Match the YAML behaviour key to BehaviorName.
4. Launch with a unique run id and archive the exact CLI line.
5. Use --resume or --initialize-from deliberately and note which.
6. Pick the best checkpoint from logged reward and archive it with its step number.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER install the trainer into the shared system Python or without approval.
- NEVER use invented flags; use only flags listed by `ue-agents-learn --help` for the installed version.
- NEVER overwrite a run with `--force` without archiving it first.
- NEVER claim 5.7.4 or 5.8.4 results before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the exact CLI line, the YAML config, the trainer log with step and mean-reward lines, the Unreal log with the port line, and the results-folder listing with checkpoint names.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Trainer environment separate and versions recorded
- [ ] Behaviour key equals BehaviorName
- [ ] Unique run id per experiment
- [ ] Checkpoint files present at the configured interval
- [ ] Best checkpoint chosen from logged reward and archived

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the analysed snapshot is the 5.5.0 build; before any 5.7.4 use the plugin must be ported (API fixes plus third-party library relink) and every step re-run.
- 5.8.4: nothing is built for 5.8.4; port and re-run every step there; UE 5.8 also needs Windows SDK 10.0.22621 or newer.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) UnrealMLAgents tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->

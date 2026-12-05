# Deployment result: CCGS improvements for UE 5.7.4

Status on 2026-11-07, 08:30 (UTC+1). Repository: branch `ccgs-aaa-ue574-20261107`, no commits.

**The important part:** the repo has diagnostic and check tools, and descriptions of how to use them in local skills. They are not certificates of AAA quality, performance, legal correctness, or behavior in UE. No tool was run together with Unreal Engine on this computer. Missing data always means `NOT ASSESSED`, never PASS.

## What is available

| Area | Tool (start: `python -B <file> --help`) | What it actually does | What it does NOT do |
|---|---|---|---|
| 1. Asset validation | `tools/ue_data_validation.py` (`run --dry-run`, `parse --log`, `check-metadata`) | Prepares the DataValidation commandlet command, parses a ready log, checks supplied mesh metadata (names, material slots, skeleton reference) in the `/Game/CCGSTest` range | Does not give PASS for asset quality; the validator is not registered in UE; no calibration on a real project |
| 1b. Metadata export | `tools/ue_metadata_export.py` (an adapter to run inside the UE editor, not a standalone CLI), `tools/mesh_metadata.py` | Reads metadata without changing assets | A real export from UE was not done |
| 2. BP/ABP compile | `tools/ue_bp_compile_report.py` (`parse --log --json`, `run --dry-run --json`) | Compile-log diagnostics | Never returns "compile PASS"; the record count is not the count of compiled assets |
| 3. Performance (CSV) | `tools/perf_csv_check.py --csv … --profile …` | Scores a supplied CSV sample against an explicit profile | No approved project budgets; the example profile is off; no PerfReportTool integration |
| 4. Asset origin | `tools/asset_provenance.py --root …` or `tools/third_party_check.py --root … --assets` | Inventory of `Content/` and `SourceArt/` against `docs/ASSET_PROVENANCE.csv` and evidence | The legal verdict is always `NOT ASSESSED`; the project registry is empty (header only) |
| 5. Import (Interchange) | `tools/ue_import_manifest.py` (`validate`, `plan`, `diff`); libraries `tools/ue_fixture_import.py` and `tools/ue_interchange_adapter.py` (called from the editor, no CLI of their own) | Plans and compares import declarations; an experimental importer only for an isolated static fixture (one glTF mesh, one material) | Does not import skeletal meshes, weights, rigs, ABPs, animations, or LODs; does not start UE; behavior on UE 5.7.4/Windows is unverified |

Usage descriptions are in: `tools/*.md` (tool contracts), the skills `.claude/skills/ue-asset-pipeline`, `smoke-check`, `ue-build-package`, `perf-profile`, `ue-insights-profile`, the new `ue-import-interchange`, and a comment in `project.yaml`. All of these additions are optional and do not create new build/release gates.

## Checked on this computer (CLI only, on synthetic test data)

- `third_party_check.py --assets`: good → 0 PASS (technical), unregistered → 1 FAIL, empty → 3 NOT ASSESSED. Behavior without the flag is the same as before.
- `ue_import_manifest.py`:
  - `--help` → 0;
  - `diff` of identical lists → 0, of changed lists → 1;
  - `validate` → 0 ("DECLARATIONS PREPARED", nothing was executed);
  - `plan` → 3 NOT ASSESSED. The test data contains a path and a time from another environment, so the result matches the expectation. It is not an error and not PASS.
- Unit tests (313) pass in a Linux environment with a UE stub. They were not run on this computer and they are not a Windows/UE certificate.

## Remaining acceptance steps and conditions

The technical work is already covered by the order. UE tests that were not run stay open because of the current limits on access to a separate test environment; they are not replaced by a run on a live project. Budget values need approval, and the license registry needs confirmed sources and evidence.

1. An isolated UE 5.7.4 test project: register the validator and run a positive and a negative DataValidation pass, with a calibration of the count of checked assets.
2. A real CompileAllBlueprints run on the test project (not on `ABP_ExampleHero`) and a comparison with the diagnostics.
3. Settle and approve performance budgets (FPS, ms, draw calls, memory) and the CSV column mapping from a real export.
4. Fill `docs/ASSET_PROVENANCE.csv` with real entries and license evidence. A human makes the legal assessment.
5. Import: on a one-off fixture in UE, check the first import, a repeat with no changes (NOOP), a controlled reimport, and behavior after an error. Only then consider skeletal meshes and LOD.

Full stage 5 and a full AAA deployment stay **NOT FINISHED**.

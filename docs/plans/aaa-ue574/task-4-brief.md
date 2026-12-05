# Stage 4 — Provenance and licenses of Content/ and SourceArt/
> Part of the plan `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (CCGS root). Rules R1–R8 and the isolation from point 1 of the plan apply: work in `<SCRATCH>\CCGS_AAA_20261107\work\`, sync to the desktop only when the SHA matches `BASELINE_MANIFEST.json`, no git add/commit/reset/stash, no integration tool from specification 24, no disks or personal projects of the owner. Verdicts and exit codes: 0 PASS, 1 FAIL, 2 usage error, 3 NOT ASSESSED. Every missing piece of data blocks that specific test; it is never PASS.

## Facts
`tools/third_party_check.py` (66 lines) checks only `Plugins/*` and `Source/ThirdParty/*`. That behavior is NOT changed. A separate mode is added. For CCGS the user's rule applies: offline Daz assets are allowed under Interactive Licence control. The ProPostacie ban is NOT carried over.

## Files
- Change: `tools/third_party_check.py` (new flag `--assets`), `tools/test_third_party_check.py` (new tests; existing ones must pass unchanged).
- Create: `docs/ASSET_PROVENANCE.csv` (header only, no invented entries), a skill pointer in `.claude/skills/ue-asset-pipeline/SKILL.md` (Provenance section).

## Manifest contract `docs/ASSET_PROVENANCE.csv` (UTF-8, commas)
Columns: `path_prefix,source,licence,licence_ref,interactive_licence,notes`
- `path_prefix`: relative, with `/` slashes, for example `Content/Characters/Goliat/`. The longest matching prefix wins.
- `licence`: required, non-empty (for example `own`, `CC0`, `Daz-Standard`, `Daz-Interactive`).
- `licence_ref`: path to a license/invoice file or a URL. Required when licence ≠ `own`.
- `interactive_licence`: `yes`/`no`. When `source` contains `Daz`, it must be `yes`, otherwise FAIL (per the CCGS rule).

## `--assets` behavior
Scans `Content/**/*.uasset`, `Content/**/*.umap`, and every file in `SourceArt/**`. Every file without a matching prefix is a violation. A row with a contract error is a violation. No `Content/` and no `SourceArt/` = OK (nothing to check). No manifest when assets exist = a violation. Codes 0/1/2 as before. Stdlib only.

## Tests (RED, then GREEN; temporary directories through `tempfile`)
1. An asset with no entry gives 1. 2. An asset with an `own` entry gives 0. 3. `licence` ≠ own without `licence_ref` gives 1. 4. `source=Daz` with `interactive_licence=no` gives 1. 5. The longest prefix wins. 6. No manifest when assets exist gives 1. 7. Without the `--assets` flag, behavior is identical to before this stage (old tests green).

## Acceptance
Everything without UE. A run on the real P.P. directories only on a separate order and read-only (a report). License entries are not invented: the user fills them in.

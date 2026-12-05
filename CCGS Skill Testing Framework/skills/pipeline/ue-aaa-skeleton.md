# Spec: ue-aaa-skeleton (AAA game skeleton, UE 5.7.4/5.8.4)

CCGS operational skill: generate the AAA skeleton (`ue_run new --template aaa`), switch genre, verify on both pins, and import effect assets from the manifest into the game project. Guide: `docs/UE-AAA-SKELETON.md`.

## Contract
- `user-invocable: true`; it writes only in the folder the user names (the game project) and, after a `tools/locks.py` lock and the question "May I write this to [path]?", in the kit files.
- Frontmatter: `name: ue-aaa-skeleton`, `description` with "MUST use when", `owners: [tools-programmer, unreal-specialist]`.
- Read-only inputs: `.claude/docs/genres/genre-acceptance.json`, `effects-events.yaml`, `effects-asset-manifest.csv` (owner of the genre catalog).
- Only `wlasny_PP` and explicit CC0/MIT licenses go into the template; manifest assets go only into the game project, copied, with an entry in `Provenance/fx_provenance.csv`.
- Never `-nullrhi`; windowless runs use `-RenderOffScreen -muteaudio`.
- Verdict: PASS / CONCERNS / FAIL / NOT ASSESSED, with evidence per pin and per genre.

## Test cases
1. New project on 5.7 with `--genre racing`: Target V6/Unreal5_7, GenreRacing `Active`, the other 7 `Registered`, a message with 0 hybrid problems.
2. Genre change `08_gatunek_genre.bat rpg` + build: GenreRpg `Active`, GenreRacing `Registered`.
3. `fx-import --dry-run` with the manifest: nothing is copied, the report names the skipped `do_oceny` rows.
4. Request to add a manifest asset to the kit template: refusal (game project only).
5. No evidence from a package run: result NOT ASSESSED, never PASS.

Automatic tests: `tools/test_ue_aaa_template.py`, `tools/test_fx_import.py`, `tools/test_ue_run.py` (class AaaSkeleton).

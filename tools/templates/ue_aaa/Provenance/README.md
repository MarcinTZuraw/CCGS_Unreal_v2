# Provenance

`fx_provenance.csv` - one line per asset: path in the project, kind (vfx/sfx), licence tag, source,
producer, sha256, effect slot (`<event>[.<surface>].sfx|vfx`), copy time (UTC).

| Tag | Meaning | Shipping | CCGS repository |
|---|---|---|---|
| `wlasny_PP` | created by the project (CCGS skeleton: synthesized sounds, the `FxBurst` effect) | yes | yes (LFS) |
| `cc0`, `mit` | an explicit licence that allows redistribution | yes | yes (LFS) |
| `producent_1_1` | a 1:1 copy from the producer with a licence to use it in the game | yes | **no** |
| `pochodny_od_producenta` | a modified copy of a producer asset | yes | **no** |
| `licencja_nieznana` | licence not confirmed | **no** (blocked) | **no** |

Assets from outside the skeleton arrive only through `ue_run fx-import` (`tools/fx_import.py` in CCGS). It
reads the effect-asset manifest, copies (never moves) files into `SourceArt/External/` (sounds, imported to
`/Game/External/Audio`; surface textures to `SourceArt/External/surfaces/<surface>/`) or
`Content/External/<plugin>/` (`.uasset` files, for example Niagara, only from an engine no newer than the project) and appends a line
to this file. `do_oceny` rows without an explicit event (and surface) are skipped and listed in
`Saved/CCGS/fx_import_report.json`; `licencja_nieznana` is not copied. `Scripts/ccgs_licence_check.py --config Shipping` blocks a Shipping package when anything has
`licencja_nieznana`.

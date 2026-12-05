# WGL training database (bridge and sync)

**Owner:** `technical-director`

WGL (local `Szkolenie` folder, bound per machine) holds plugin function cards (Oko), a Fab/engine licence CSV, AAA content-slot prefixes, and a 20-plugin genre card. CCGS **synchronises the allowlisted overlap** into English JSON under `production/wgl-sync/`. It does not copy the WGL tree, restore a parked `wugiel` agent, PDFs, demos, Polish prompts, or Engine/C++ source, and it does not enable plugins off the 39-name allowlist.

## What is in the kit after sync

| Piece | Path | Rule |
|---|---|---|
| Oko identifiers | `production/wgl-sync/oko/<Plugin>.json` | class / function / header only. Polish `prompt` / `gra` / build-order lines stay in WGL. |
| Licences | `production/wgl-sync/licenses.json` | Rows whose `nazwa` is on the CCGS 39. `ai_learn` TAK is not permission to copy Engine source. |
| AAA empty-slot fields | `production/wgl-sync/aaa_fields.json` | Empty names stay empty. |
| Genre overlay | `production/wgl-sync/genre_plugins.json` | Maps WGL genre ids onto `genres.json`. CCGS catalogue and GAS-on remain source of truth. |
| Content prefixes | `tools/wgl_content_slots.json` | 39 plugins. Updated from WGL only when the name is on the allowlist. |
| Manifest | `production/wgl-sync/manifest.json` | Fingerprint of the WGL source files used. |

Off-allowlist Oko cards (`Landmass`, `SignificanceManager`, `GameplayBehaviorSmartObjects`, …) are listed as skipped, not copied. `Landmass` is not `LandscapePatch`. WGLVirtualPlayer C++ is not copied.

## Bind, then sync

Set **one** of:

- Environment: `WGL_SZKOLENIE` = folder that contains `Oko/` and `rejestr_wtyczek_ai.csv`
- `project.local.yaml` (gitignored):

```yaml
wgl:
  szkolenie: "<WGL Szkolenie folder>"
```

```text
python tools/wgl_bridge.py sync
python tools/wgl_bridge.py status
python tools/wgl_bridge.py oko --plugin EnhancedInput [--limit 20]
python tools/wgl_bridge.py license --plugin Niagara
python tools/wgl_bridge.py slots [--plugin EnhancedInput]
```

`status` is `in_sync: true` when the snapshot fingerprint matches the bound WGL tree. After unbind, `oko` / `license` / `status` read the snapshot. Exit `0` ok, `2` usage, `3` NOT ASSESSED.

Desk: `GET /api/wgl`; `POST /api/wgl` with `{"action":"sync"}` (optional `dry_run`).

## Name map (do not treat as the same plugin)

| WGL name | CCGS |
|---|---|
| `StateTree` / `StateTreeModule` | `StateTree` |
| `Landmass` | not `LandscapePatch` — skipped |
| `SignificanceManager` | not on the 39 — skipped |
| `GameplayBehaviorSmartObjects` | not `SmartObjects` — skipped |
| WGL genre `survival` | CCGS `survival_horror` |
| WGL genre `visual-novel` | CCGS `narrative_adventure` |
| WGL genre `card` | CCGS `card_deckbuilder` |
| WGL genre `tower-defense` | no catalogue id — overlay only, `in_catalogue: false` |

WGL may mark GameplayAbilities off. CCGS still lists it on the allowlist.

## Tests

`python tools/test_wgl_bridge.py` uses a tempfile WGL tree. It does not require WGL on disk.

# Third-party software and assets: licenses — PRO standard

Check tool: `python tools/third_party_check.py` (run in CI; test: `tools/test_third_party_check.py`). Registry: `docs/THIRD_PARTY_INVENTORY.md`. Notes on skill sources: `THIRD_PARTY_NOTICES.md`.

## Rules
1. Every plugin in `Plugins/<name>/` and every library in `Source/ThirdParty/<name>/` must have a license file (`LICENSE*`/`COPYING*`/`UNLICENSE*`/`EULA*`) **and** a row in `docs/THIRD_PARTY_INVENTORY.md` (name, version, source URL, license, scope of use, review date).
2. Before adding: `security-engineer` checks the license (compatibility with commercial distribution, attributions, copyleft) and the source; the decision goes in the journal (`--kind decision`). An unknown license means do not add.
3. Assets (art, audio, fonts, models, materials): license and source in the project's asset registry (provenance, `/asset-spec`, `/asset-audit`); no license = a gap (`/gap-fill`), not use. Fab/Marketplace content has a license **per item** — record the link and the license type from the asset card; check the scope of use (for example a limit to UE projects) in its text.
4. The engine itself: you use it under the Unreal Engine license (Epic Games EULA; fees/royalties depend on Epic's current terms) and the licenses of third-party components shipped with the engine (`Engine/Source/ThirdParty`, including license files in the distribution). Check the current terms at the source (https://www.unrealengine.com/eula) — do not treat this document as legal advice or as a source of rates. In a game released publicly, include an attribution screen/file (engine + third-party libraries).
5. Release gate: the `/launch-checklist` item "Third-party license attributions complete" requires a `third_party_check.py` result of OK and an attribution file/screen in the build.
6. Programs for creating assets (Blender, Substance, Maya, DAW...): the program license is the producer's matter; an agent at most reminds about payment (`toolchain.json`, the `license` field) and does not block the choice. The license of the *result* (for example free samples, plugins) can be separate — record it in the asset provenance.

Note: this is not legal advice; escalate disputed licenses to the `producer` / the user's lawyer.

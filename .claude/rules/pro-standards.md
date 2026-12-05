---
paths:
  - "Source/**"
  - "Content/**"
  - "SourceArt/**"
  - "Plugins/**"
  - "tests/**"
  - "docs/**"
  - "production/**"
  - ".github/**"
---

> **Owner decision (2026-12-05):** the kit may be published to GitHub. Agents still must not `git remote add`, `git push`, or `gh` unless the owner asks in that session. Tests stay local: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

# PRO standards (summary binding on agents)

Full documents: `docs/standards/`. The same standards apply to the Godot variant.

- **Done** = evidence, not a declaration (`docs/standards/definition-of-done.md`). No data to judge = NOT ASSESSED + a gap (`/gap-fill`), never a default OK.
- **Performance:** budgets (FPS/ms, draw calls, RAM, VRAM, build size, loading) set before the Pre-Production gate and measured on a packaged build (`docs/standards/performance-budgets.md`, `/ue-insights-profile`).
- **Tests and CI:** Automation/CQTest tests (`/ue-automation-tests`), workflow `.github/workflows/ci.yml`; red CI = no merge (`docs/standards/ci-cd.md`).
- **Dependencies and external assets:** every third-party plugin/library has a license file and a row in `docs/THIRD_PARTY_INVENTORY.md`; `python tools/third_party_check.py` must pass; an unknown license = do not add (`docs/standards/third-party-and-licenses.md`).
- **Assets and programs:** before working on an asset, `python tools/toolchain.py require` (code 3 = do not start; `.claude/rules/toolchain-protocol.md`).
- **Missing data:** the producer routes the gap to the owner per `docs/standards/missing-data-routing.md`; do not guess and do not generate without a source.
- **Secrets:** never in the repo (certificates, platform keys, program passwords).

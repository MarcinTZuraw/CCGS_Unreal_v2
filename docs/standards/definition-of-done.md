# Definitions of "done" (Unreal Engine 5.7 / 5.8) — PRO standard

Condensed from existing skills (source of truth in parentheses); it adds nothing beyond a consistent summary. "Done" without evidence is not "done": evidence = a file, a test result, or a capture, named by path. The same standard applies to the Godot variant.

| Level | Done when | Source / evidence |
|---|---|---|
| **Story** | acceptance criteria met and verified; Automation/CQTest tests green; `/code-review` with no blockers; C++/Blueprint conventions (`/ue-cpp-conventions`, `/ue-bp-cpp-boundary`); no compiler warnings; evidence in `production/qa/evidence/`; assets passed `/asset-audit`; file locks and VCS released (`.uasset/.umap` — `/ue-source-control`); toolchain for assets in the history (`toolchain.py require` = 0); a `done` journal entry | `/story-done`, `/story-readiness`, `/ue-automation-tests`, `.claude/docs/templates/test-evidence.md` |
| **Epic** | every story in the done state; the critical path works in a packaged build; regression tests; no open Blocker/Major bugs on the epic | `/create-epics`, `/regression-suite`, `/bug-triage` |
| **Sprint** | sprint goal reached; retrospective; backlog updated; risks in the register | `/sprint-plan`, `/retrospective`, `/sprint-status` |
| **Milestone** | `/milestone-review` with no blockers; `/smoke-check` PASS on a packaged build; performance budgets met (`docs/standards/performance-budgets.md`) | `/milestone-review`, `/smoke-check`, `/perf-profile`, `/ue-insights-profile` |
| **Phase gate** | `/gate-check` = PASS for that gate; NOT ASSESSED is not PASS | `/gate-check`, `.claude/docs/director-gates.md` |
| **Release** | `/release-checklist` and `/launch-checklist` filled in; a build from `/ue-build-package` (Shipping) on the pinned UE version; CI green (`docs/standards/ci-cd.md`); license attributions complete (`docs/standards/third-party-and-licenses.md`); rollback and hotfix plan; patch notes | `/release-checklist`, `/launch-checklist`, `/hotfix`, `/patch-notes` |
| **Live-ops** | season/event calendar, telemetry and alarms, communication and rollback plan, economy review; post-mortem after the event | `/team-live-ops`, `live-ops-designer`, `analytics-engineer`, `community-manager` |
| **Asset** | the program that creates it is hooked up and logged in (`production/toolchain.json`); source and license known; naming conventions; import verified in UE; budget (triangles, textures, Nanite/Lumen, Niagara) within limits; a provenance entry | `/asset-spec`, `/asset-audit`, `/ue-asset-pipeline`, `.claude/rules/toolchain-protocol.md` |
| **Design document (GDD)** | required sections present; `/design-review` with no blockers; consistent with the pillars; entered in `systems-index` | `/design-system`, `/design-review`, `/review-all-gdds` |

Missing data needed for the assessment → `NOT ASSESSED` + a gap (`/gap-fill`), never a default "OK".

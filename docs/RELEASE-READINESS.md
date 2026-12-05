# Release readiness review (2026-10-18)

Honest status. Not legal advice. Nothing here promises a market rank.

## 1. Legal
- **Upstream licence:** `LICENSE` is MIT, Copyright (c) 2026 CCGS and Copyright (c) 2026 DCSTUDIOGAM3. MIT allows selling provided the copyright notice and licence text stay in all copies. They do (the release builder always ships `LICENSE`, `NOTICE`, and `THIRD_PARTY_NOTICES.md`; `tools/brand.py` never edits them). OK.
- **THIRD_PARTY_NOTICES.md:** lists surveyed sources with licences; states nothing was copied. Re-check before each release (`python tools/third_party_check.py`). The MIT text there is generic; if anything is ever copied, add that project's exact copyright line. OK, with that caveat.
- **Trademark (main risk):** Anthropic's Claude Code legal page says you may state accurately in plain text that a product runs Claude Code, but may not use the Claude Code or Anthropic names or logos in your own product, feature or company name or logo, nor suggest Anthropic built, endorses or partners with it; other uses need written permission (Trademark Guidelines; marketing@anthropic.com). Source: https://code.claude.com/docs/en/legal-and-compliance (read 2026-10-18; re-read before launch).
  => Do NOT sell under a name containing "Claude". The current name "Claude Code Game Studios" (inherited from upstream) is risky for a paid product. Also the README header/badges (`built for Claude Code` badge with Anthropic logo) should go in the sale edition.
- **Mechanism prepared (no name changed):** `branding.json` holds the name, a placeholder sale name, short name and the "not affiliated" disclaimers (EN/PL); `python tools/brand.py show|apply [--write]` swaps names only in files listed in `branding.json`. Decision on the real name is the product owner's. Suggested approach: neutral name + descriptor "for Claude Code" in plain text only. Do a trademark/domain search for the chosen name.
- **Redistribution of skills/agents:** the files are text prompts; Anthropic's page restricts modifying/reselling Claude Code itself and paying for end users' Claude usage. This kit does neither: each buyer uses their own login. Keep that wording in the sale page. Do not bundle the Claude Code binary.
- **Upstream sponsor links:** README.md contains the upstream author's Buy Me a Coffee / GitHub Sponsors badges, and `SECURITY.md` points to the upstream repo's advisory page. Remove/replace both in the sale edition (needs decision/own contacts).
- **Epic:** UE docs restated in own words; do not bundle Epic code/assets; say "Unreal Engine is a trademark of Epic Games" in the sale page.
- **Add before sale:** disclaimer in the sale README (done in `README-PRODUCT.md`), privacy note if you collect buyer data, refund/consumer-law terms (EU: 14-day withdrawal for digital content has conditions; ask a lawyer).

## 2. Product
| Item | Status |
|---|---|
| README (PL+EN) | `README-PRODUCT.md` added; upstream `README.md` still the old English one |
| Quick start 10 min, INSTALL, UPGRADING, CHANGELOG | present (`UPGRADING.md`, `CHANGELOG.md` already existed) |
| semver | `VERSION` = 1.2.0 |
| SUPPORT/FAQ, CODE_OF_CONDUCT, SECURITY | `SUPPORT.md`, `CODE_OF_CONDUCT.md` added; `SECURITY.md` still upstream's, to replace |
| Licence choice | `LICENSE-COMMERCIAL-TEMPLATE.md` (template) |
| Release zip + checksums | `python tools/build_release.py [--out DIR] [--verify]` -> zip + `SHA256SUMS`, deterministic |
| Clean-directory install test | `--verify` and `tools/test_release.py` |
| Placeholders `<set before sale>` | SUPPORT, CODE_OF_CONDUCT, licence template |

## 3. Known gaps found
- ~~`team-init.py` into an EMPTY project ships `hierarchy.json` referencing `ue-*` skills the kit does not copy (46 `validate` errors).~~ **Fixed (2026-10-18):** when team-init creates `hierarchy.json` it drops skill references that do not exist in the project (an existing user hierarchy is never rewritten), so `team.py validate` gives 0 errors, 0 warnings. `validate` now reports a missing non-kit skill as a WARNING when the project has only the kit skills (no engine pack installed) and as an ERROR when an engine pack is present or a kit skill is missing. Regression tests: `tools/test_team.py` (`test_empty_project_validates_with_zero_errors`, `test_existing_hierarchy_not_rewritten_and_missing_engine_skill_is_warning`). File formats unchanged.
- Many tracked files in this working copy are modified/deleted relative to git HEAD (Godot/Unity agents moved); commit before tagging a release.

## 4. Working name "CCGSUE" - trademark risks (not legal advice; final assessment belongs to a lawyer / trademark office)
`branding.json` `sale_name` is set to the working name **CCGSUE** (Unreal) and **CCGSGODOT** (Godot) is proposed for the Godot variant. `python tools/brand.py apply --write` has NOT been run.
- **(a) "CCGS" = "Claude Code Game Studios".** The acronym derives from a name containing Anthropic's "Claude" mark and can suggest a connection with Claude/Anthropic. Anthropic allows only accurate plain-text statements that a product runs Claude Code and forbids suggesting endorsement or partnership (https://code.claude.com/docs/en/legal-and-compliance). Keep the "not affiliated" disclaimer and avoid explaining the acronym in marketing.
- **(b) "UE" / "Unreal" are Epic Games marks.** Epic's Marketplace rules say titles must not contain words pertaining to Epic Games or Unreal Engine unless Epic allows it (https://www.unrealengine.com/en-US/marketplace-guidelines, 1.2.1.b). Using Unreal trademarks in product branding requires accepting Epic's Trademark License Agreement and written approval of assets (https://dev.epicgames.com/docs/dev-portal/unreal-engine/ue-trademark-license; https://www.unrealengine.com/en-US/branding). Shipped products need the credit line from https://www.unrealengine.com/en-US/release. Embedding "UE" in the brand name is therefore risky without Epic's written permission; selling outside the Marketplace does not remove the trademark issue.
- **(c) "GODOT".** The Godot Foundation owns/registered GODOT, GODOT ENGINE and the logo (EU, US). Its policy licenses use to convey that a product "can be used with" Godot (e.g. plugins "made for the GODOT ENGINE"); any other context needs written authorization from contact@godot.foundation (https://godot.foundation/policies-and-procedures/trademark-policy). A brand name that fuses "GODOT" into one invented word (CCGSGODOT) is not the descriptive use the policy clearly covers - ask the Foundation.
- **Safer pattern:** own neutral brand (searched in trademark registers/domains) + plain descriptive tag "for Unreal Engine" / "for Godot" used only descriptively, plus the disclaimers and Epic's trademark credit. Do not put UE/Unreal/Godot/Claude inside the brand itself.

### Update 2026-10-18 (owner decision)
- Name chosen by the owner: **CCGS for UE** (Godot variant: **CCGS for GODOT**). `branding.json` `sale_name` = "CCGS for UE"; `python tools/brand.py apply --write` was run on `README-PRODUCT.md` (not on LICENSE / THIRD_PARTY_NOTICES.md; this document is excluded from the swap). Disclaimers now name Anthropic and Epic Games (Godot variant: also the Godot Foundation). The risks (a)-(c) above still apply to the name; get a lawyer's opinion and, for UE, Epic's written position, before selling.
- Upstream donation/report links removed from the sale edition: README.md sponsor badges and section, `.github/FUNDING.yml` (kept as a commented placeholder, not deleted), `SECURITY.md` reporting link, upstream issues/discussions/clone links -> `<set before sale>`. MIT attribution kept: `LICENSE`, `NOTICE`, `THIRD_PARTY_NOTICES.md` unchanged, "Based on ... (MIT)" with link in `README-PRODUCT.md` and README.md footer. Copyright holders of this edition: CCGS (upstream) and DCSTUDIOGAM3 (original / `wlasny_PP`).
- Regression tests: `tools/test_release.py` (`SaleEditionTests`).

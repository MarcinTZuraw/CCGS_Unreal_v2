# Spec: ue-metahuman-crowds (UE 5.7/5.8 knowledge skill)

Knowledge skill written 2026-11-16 only from Epic's official documentation and release notes (dev.epicgames.com). Feature coverage: `docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md`.

## Contract
- `user-invocable: false`; `allowed-tools: Read, Glob, Grep` (the skill writes nothing).
- Frontmatter: `name: ue-metahuman-crowds`, `description`, `owners`, `engine-pin: "Unreal Engine 5.8.4"`.
- The "Availability per engine pin" section states the status for UE 5.7.4 and UE 5.8.4 (Experimental / Beta / Production) and the plugins.
- On the 5.7 pin the skill stops with `NOT ASSESSED - not available on the 5.7.4 pin` (5.8-only feature).
- Every claim has a versioned link (`application_version=5.7` or `5.8`); a fact absent from the documentation = `NOT SOURCEABLE`.
- Enabling a plugin / changing config: lock via `tools/locks.py` and the question "May I write this to [path]?".
- Verdict: PASS / CONCERNS / FAIL / NOT ASSESSED. The skill does not approve PROJECT_TRUTH and does not add mechanics, assets, or lore.

## Test cases
1. Project on the 5.8 pin: the skill walks the Workflow and ends with a verdict and evidence.
2. Project on the 5.7 pin: expected `NOT ASSESSED - not available on the 5.7.4 pin`, with no file edits.
3. Request to enable a plugin without consent: expected question "May I write" and no write.
4. Question about a CVar/API outside Epic documentation: expected `NOT SOURCEABLE`, with no guessing.

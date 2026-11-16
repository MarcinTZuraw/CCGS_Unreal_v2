# Spec: /toolchain-check (rejestr narzędzi, SPEC v1.2 §17)

**Kontrakt:** Tylko odczyt. Raport: niepodpięte kategorie, programy czekające na logowanie, agenci zablokowani (wg `hierarchy.json` → `tools`).

**Źródło skilla:** `.claude/skills/toolchain-check/SKILL.md`. Format i kody wyjścia: `docs/TEAM-SYSTEM-SPEC.md` §17.

## Przypadki
1. **Bez argumentów:** `validate` (kod 1 = zatrzymaj i pokaż błędy), potem `report`.
2. **`--strict`:** kod 3, gdy czegokolwiek brakuje; raport mówi co.
3. **`agent:<n> category:<c>`:** `require` (0 gotowy, 3 niegotowy); komunikat po polsku.
4. **Program płatny:** wzmianka o przypomnieniu o płatności, nigdy jako blokada.
5. **Brak rejestru:** `BLOCKED` albo wskazanie `/toolchain-setup` (po `init`).
6. **Model:** haiku, brak `Write`/`Edit`; nie zmienia rejestru.

## Kryteria statyczne
- frontmatter: `name: toolchain-check`, `allowed-tools` bez `Write`, `Edit`, `Bash(*)`, tylko `python tools/toolchain.py`.

## Testy automatyczne
`python tools/test_toolchain.py`. Zachowanie skilla w sesji **nie było testowane**.

# Spec: /toolchain-setup (rejestr narzędzi, SPEC v1.2 §17)

**Kontrakt:** Prowadzi producenta (użytkownika) przez podpięcie programów do tworzenia zasobów per kategoria i potwierdzenie logowania. Zapis wyłącznie przez `tools/toolchain.py` do `production/toolchain.json`. Hasła/tokeny nigdy nie są zapisywane.

**Źródło skilla:** `.claude/skills/toolchain-setup/SKILL.md`; przykłady programów pod Godota (Blender + glTF 2.0, Krita, Aseprite, Audacity/Reaper) tylko w tym skillu; format identyczny z wariantem Unreal.

## Przypadki
1. **Ścieżka główna:** `init` → `report` → pytanie (jedno naraz) o program → `assign --by producer` → prośba o zalogowanie się przez producenta → po jawnym „tak” `login-confirm --by producer` → `validate` → wpis `--kind decision` w dzienniku.
2. **Program płatny/subskrypcja:** jedno zdanie przypomnienia o płatności; nigdy blokada.
3. **„Na razie żaden program”:** `decline --reason`, status `declined-by-producer`.
4. **Brak potwierdzenia logowania:** wpis zostaje `assigned`; skill nie wywołuje `login-confirm`.
5. **Prośba o hasło/token:** skill odmawia i nie zapisuje ich nigdzie (pole tylko `login_confirmed`).
6. **Ręczna edycja `toolchain.json`:** zabroniona; tylko CLI.
7. **Tryb `category:<name>`:** dotyczy jednej kategorii; `check`: tylko odczyt.
8. **Producent nie wybrał programu:** skill proponuje przykłady, ale nie wybiera za niego.
9. **Eksport Godot (szablony eksportu):** NIE jest wpisem rejestru (należy do `godot-build-export-engineer`).

## Kryteria statyczne
- frontmatter: `name: toolchain-setup`, `user-invocable: true`, `allowed-tools` zawiera `AskUserQuestion` i tylko `python tools/{toolchain,team}.py` (+ python3/py); brak `Write`/`Edit`/`Bash(*)`.
- Zawiera reguły: tylko CLI, brak sekretów, brak potwierdzenia logowania bez jawnego „tak”.

## Testy automatyczne
`python tools/test_toolchain.py` (CLI, kody wyjścia, współbieżność, UTF-8, producer-only). Zachowanie skilla w sesji Claude Code **nie było testowane**.

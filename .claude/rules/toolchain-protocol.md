---
paths:
  - "assets/**"
  - "design/art/**"
  - "design/audio/**"
  - "production/toolchain.json"
  - "production/team/**"
  - "tools/toolchain.py"
---

# Toolchain Protocol (SPEC v1.2, sekcja 17) — programy do tworzenia zasobów

Rejestr: `production/toolchain.json` (format i kody wyjścia: `docs/TEAM-SYSTEM-SPEC.md` §17, opis: `docs/TOOLCHAIN.md`). CLI: `python tools/toolchain.py` (kody: 0 gotowe, 1 błędy `validate`, 2 użycie/uprawnienia/IO, **3 niegotowe**).

## Zasada nadrzędna
Agent tworzy zasoby wyłącznie przez program, który **producent podpiął i w którym potwierdził logowanie**. Brak danych o programie to luka do zamknięcia przez producenta, nie pole do zgadywania.

## Przed pracą nad zasobem
1. `python tools/toolchain.py require --agent <ja> --category <kategoria> --notify`
   (kategorie: modeling, texturing, animation, audio, music, vfx, ui-art, concept-art, video, version-control, other).
2. Kod **0** → pracuj; używaj `path_or_launcher` z wpisu. Kod **3** → **NIE zaczynaj**:
   - luka jest zapisana (`--notify` robi `gap add` bez duplikatów i wiadomość do `producer`; bez `--notify` zrób to ręcznie: `python tools/team.py gap add ...` i `python tools/team.py msg --to producer ...`),
   - wpisz `--kind blocker` do dziennika, poproś producenta o podpięcie/logowanie (`/toolchain-setup`),
   - **nie obchodź blokady**: nie zamieniaj programu na inny, nie generuj zasobu „z powietrza”, nie edytuj `toolchain.json`.
3. Brak logowania = nie zaczynasz (status `assigned`/`login-required` to też kod 3).

## Płatny a darmowy
Wybór płatnego lub darmowego programu **nie blokuje** pracy ani nie ogranicza agenta. Jeśli wpis ma `license: paid|subscription`, agent co najwyżej **przypomina producentowi o płatności** (jedno zdanie) i pracuje dalej.

## Kto co zmienia
`assign`, `login-confirm`, `login-reset`, `decline` — tylko producent (`--by`/`CCGS_AGENT`). Hasła, tokeny i klucze **nigdy** nie trafiają do repo, dziennika, wiadomości ani `notes`; rejestr przechowuje tylko flagę `login_confirmed`.

## Dobre praktyki dla zasobów (dawne `asset-tools.md`, scalone)
- Nie generuj zasobów „z powietrza”: zasób powstaje ze źródła wskazanego przez użytkownika; brak źródła → `/gap-fill`.
- Przed pierwszym użyciem *nowego* narzędzia, wtyczki edytora lub serwera MCP spoza rejestru poproś producenta o wpis w rejestrze (`/toolchain-setup`) i zapytaj: „May I use <narzędzie> for <cel>?”.
- Proweniencja każdego zasobu: źródło, program i wersja, licencja, data, agent. Brak danych = luka.
- Nigdy nie modyfikuj źródeł in situ: pracuj na kopii roboczej w katalogu projektu; „usuwanie” = `/safe-delete`.
- Import do Godot dopiero po walidacji (nazwy, skala/osie, kolizje, rozmiar, licencja) — `godot-asset-pipeline-specialist`, skille `gd-assets-pipeline`, `gd-export-pipeline`. Dla modeli 3D preferowany format: glTF 2.0 (`.glb`/`.gltf`).
- Zmiany narzędzi/konfiguracji zasobów → dziennik (`python tools/team.py journal <ja> "..." --kind decision`).

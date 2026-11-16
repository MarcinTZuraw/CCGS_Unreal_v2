# Oprogramowanie i zasoby zewnętrzne: licencje — standard PRO

Narzędzie kontrolne: `python tools/third_party_check.py` (uruchamiane w CI). Rejestr: `docs/THIRD_PARTY_INVENTORY.md`.

## Zasady
1. Każdy dodatek w `addons/<nazwa>/` musi mieć plik licencji (`LICENSE*`/`COPYING*`/`UNLICENSE*`) **i** wiersz w `docs/THIRD_PARTY_INVENTORY.md` (nazwa, wersja, źródło URL, licencja SPDX, zakres użycia, data przeglądu).
2. Przed dodaniem: `security-engineer` sprawdza licencję (zgodność z dystrybucją komercyjną, wymagane atrybucje, copyleft) i źródło; decyzja w dzienniku (`--kind decision`). Licencja nieznana = nie dodawać.
3. Zasoby (grafika, audio, czcionki, modele): licencja i źródło w rejestrze zasobów projektu (patrz `.claude/rules/toolchain-protocol.md`, proweniencja); brak licencji = luka (`/gap-fill`), nie użycie.
4. Sam silnik: Godot jest na licencji MIT, a komponenty firm trzecich wymagają atrybucji. Dokumentacja Godot zaleca dołączyć `COPYRIGHT.txt` silnika do dystrybucji (np. jako `GODOT_COPYRIGHT.txt`) oraz udostępnia `Engine.get_license_text()`, `Engine.get_license_info()`, `Engine.get_copyright_info()` do ekranu „Licencje” w grze. Źródło: https://docs.godotengine.org/en/4.6/about/complying_with_licenses.html (sprawdzone dla wersji 4.6, 2026-10-18).
5. Gate Release: `/launch-checklist` pozycja „Third-party license attributions complete” wymaga wyniku `third_party_check.py` = OK oraz ekranu/pliku z atrybucjami w buildzie.
6. Skille i agenci wiedzy w tym repo: osobno w `docs/THIRD_PARTY_SKILLS.md` i `docs/third-party-licenses/`.

Uwaga: to nie jest porada prawna; sporne licencje eskaluj do `producer` / prawnika użytkownika.

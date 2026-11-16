# Oprogramowanie i zasoby zewnętrzne: licencje — standard PRO

Narzędzie kontrolne: `python tools/third_party_check.py` (uruchamiane w CI; test: `tools/test_third_party_check.py`). Rejestr: `docs/THIRD_PARTY_INVENTORY.md`. Noty o źródłach skilli: `THIRD_PARTY_NOTICES.md`.

## Zasady
1. Każdy plugin w `Plugins/<nazwa>/` i każda biblioteka w `Source/ThirdParty/<nazwa>/` musi mieć plik licencji (`LICENSE*`/`COPYING*`/`UNLICENSE*`/`EULA*`) **i** wiersz w `docs/THIRD_PARTY_INVENTORY.md` (nazwa, wersja, źródło URL, licencja, zakres użycia, data przeglądu).
2. Przed dodaniem: `security-engineer` sprawdza licencję (zgodność z dystrybucją komercyjną, atrybucje, copyleft) i źródło; decyzja w dzienniku (`--kind decision`). Licencja nieznana = nie dodawać.
3. Zasoby (grafika, audio, czcionki, modele, materiały): licencja i źródło w rejestrze zasobów projektu (proweniencja, `/asset-spec`, `/asset-audit`); brak licencji = luka (`/gap-fill`), nie użycie. Treści z Fab/Marketplace mają licencję **per pozycja** — zapisz link i typ licencji z karty zasobu; zakres użycia (np. ograniczenie do projektów w UE) sprawdź w jej treści.
4. Sam silnik: używasz go na warunkach licencji Unreal Engine (EULA Epic Games; opłaty/royalty zależą od aktualnych warunków Epic) i licencji komponentów trzecich dołączonych do silnika (`Engine/Source/ThirdParty`, w tym pliki licencji w dystrybucji). Aktualne warunki sprawdź u źródła (https://www.unrealengine.com/eula) — tego dokumentu nie traktuj jako porady prawnej ani źródła stawek. W grze wydawanej publicznie umieść ekran/plik atrybucji (silnik + biblioteki trzecie).
5. Gate Release: `/launch-checklist` pozycja „Third-party license attributions complete” wymaga wyniku `third_party_check.py` = OK oraz pliku/ekranu atrybucji w buildzie.
6. Programy do tworzenia zasobów (Blender, Substance, Maya, DAW...): licencja programu to sprawa producenta; agent najwyżej przypomina o płatności (`toolchain.json`, pole `license`), nie blokuje wyboru. Licencja *wyniku* (np. darmowe próbki, wtyczki) bywa osobna — zapisz w proweniencji zasobu.

Uwaga: to nie jest porada prawna; sporne licencje eskaluj do `producer` / prawnika użytkownika.

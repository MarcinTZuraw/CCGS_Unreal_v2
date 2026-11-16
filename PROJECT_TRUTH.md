# PROJECT_TRUTH

Jedyna zatwierdzona wersja stanu projektu. Dziennik, raport trzech poziomów, czat i propozycja w luce nie są prawdą, dopóki dyrekcja nie wpisze ich tutaj i nie zatwierdzi skrótu w `production/truth/approval.json`.

Sprawdzenie: `python tools/team.py truth check`. Po zmianie tego pliku skrót przestaje się zgadzać, aż dyrekcja albo `user` wykona `python tools/team.py truth approve --by <kto>`.

## Silnik

Dwa w pełni wspierane silniki: Unreal Engine **5.7.4** i Unreal Engine **5.8.4**. Decyzja użytkownika z 16 listopada 2026: „CCGS MA W PEŁNI OBSŁUGIWAĆ OBA SILNIKI”; druga linia to dokładnie 5.8.4. Projekt wybiera jedną linię w [project.yaml](project.yaml) (`engine.version` "5.7" albo "5.8"). Źródła: [docs/engine-reference/unreal/VERSION.md](docs/engine-reference/unreal/VERSION.md) i [ENGINE-COMPATIBILITY.md](docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md). Ścieżki instalacji silnika nie są zapisane w repozytorium.

Luka [production/gaps/GAP-001-pin-silnika.md](production/gaps/GAP-001-pin-silnika.md) jest zamknięta tą decyzją. Zapisy niżej mówiące o linii 5.8 sprawdzono dla 5.8. Dla 5.7.4 nie są faktem, dopóki ktoś ich nie sprawdzi. Listy wtyczek dla każdego silnika (`project.yaml` `engine_plugins`) są puste do decyzji użytkownika.

## Dyrekcja projektu

Nadzór nad całością, priorytety, decyzje i zgodność z wizją gry.

Członkowie: `creative-director`, `technical-director`, `producer`. Przewodniczący zapisów operacyjnych: `producer`. Wszyscy trzej dostają wyniki WuGieL.

Tylko dyrekcja edytuje ten plik i `production/truth/`.

## Działy

Mapa: [production/team/departments.json](production/team/departments.json). Pole `reports_to` w hierarchii zostaje. Dział mówi, kto za co odpowiada. Nie każdy dział jest czyimś nowym szefem.

| Dział | Zakres | Prowadzi |
|---|---|---|
| Techniczny | C++, architektura, wydajność, piny UE 5.7.4 i UE 5.8.4 | lead-programmer |
| Świata | Blender, mapa, lokacje. Osiem sektorów jest zakresem, nie listą zatwierdzonych sektorów | art-director |
| Rozgrywki | Crafting, NPC, AI, ekonomia. Żadna z tych mechanik nie jest tu opisana jako zbudowana | game-designer |
| Narracji | Fabuła, dialogi, lore, kanon. Brak zatwierdzonego tekstu lore w tym pliku | narrative-director |
| Audio | Dźwięk i muzyka. Zostaje obok narracji, nie przejmuje kanon | audio-director |
| Produkcji | Zadania, harmonogram, dokumentacja operacyjna | release-manager |
| Jakości | Testy, błędy, regresja, stabilność | qa-lead |

`world-builder` zostaje w narracji, bo tak raportuje dzisiaj (`narrative-director`). Mapa i sektory należą do działu świata.

## WuGieL

Niezależny zespół testowy. Nie raportuje do programistów, do działu rozgrywki ani do działu jakości.

Raportuje do dyrekcji (`producer` w polu `reports_to`, a każde sprawozdanie dostają wszyscy trzej członkowie dyrekcji).

Wirtualny gracz logiczny sprawdza scenariusze, opisuje defekt i podaje dokładnie cztery propozycje naprawy. Propozycja nie jest łatą i nie jest faktem. WuGieL nie edytuje `Source/`, `src/`, `Content/`, `design/`, `Config/` ani `docs/architecture/`.

## Granice, które już obowiązują

[production/team/boundaries.json](production/team/boundaries.json): agent C++ nie edytuje `design/narrative/`. `ai-programmer` nie edytuje ścieżek audio bez zgody `audio-director`. Kierownik techniczny czyta skutki, także odmowy.

## UnrealClaude

Źródła wtyczki mają leżeć w [Plugins/UnrealClaude](Plugins/UnrealClaude). Stan przy scaleniu 16 listopada 2026: katalogu `Plugins/` nie ma w tym repozytorium ani w kopii zagnieżdżonej. Pin instalacji: [Plugins/unrealclaude-pin.json](Plugins/unrealclaude-pin.json). Upstream: Natfii/UnrealClaude, commit `1f978379f0ff9d3af2b3e4032131cc003fa04dcb`, wersja 1.5.1, licencja MIT. Most MCP: Natfii/ue5-mcp-bridge, commit `e7c96c617143f43070d47e41d3783a449d2519a4`. Opis instalacji: [docs/UNREALCLAUDE.md](docs/UNREALCLAUDE.md). Most stawia `tools/install_unrealclaude.py`.

`Plugins/UnrealClaude/UnrealClaude.uplugin` deklaruje `EngineVersion` 5.7.0. Ta deklaracja nie zmienia pinu: piny zostają Unreal Engine 5.7.4 i 5.8.4. Luka: [production/gaps/GAP-002-unrealclaude-silnik.md](production/gaps/GAP-002-unrealclaude-silnik.md).

Binariów nie ma. Kompilacja wymaga edytora UE 5.7. Skrypty i kompilacja Live Coding pytają użytkownika. Auto-approve zostaje wyłączone. Serwer HTTP wtyczki to `http://localhost:3000` i działa, gdy edytor jest otwarty.

## Skille procedur

Siedem pakietów Agent Skills jest w zestawie. Opis: [docs/AGENT-SKILLS.md](docs/AGENT-SKILLS.md). Bramki: `tools/test_agent_skills.py`.

UE5_CPP_PROGRAMMER, UE5_BLUEPRINT_SPECIALIST, BLENDER_CITY_BUILDER, NPC_AI_ENGINEER, WORLD_OPTIMIZATION, LORE_GUARD, WU GIEL_TESTING_PROTOCOL.

Pakiet ładuje procedurę, gdy zadanie jej dotyczy. Nie dopisuje faktu. Piny zostają Unreal Engine 5.7.4 i 5.8.4. Lista sektorów i tekst kanonu nadal tu nie stoją.

## Geopogo

Geopogo OSM City Data Loader nie jest zainstalowane. Dokumentacja producenta deklaruje Unreal Engine 5.3 albo 5.7, Windows 64-bit. To nie zmienia pinu. Piny zostają Unreal Engine 5.7.4 i 5.8.4. Zapis sprawdzenia: [docs/GEOPOGO.md](docs/GEOPOGO.md). Luka: [production/gaps/GAP-003-geopogo-kompatybilnosc.md](production/gaps/GAP-003-geopogo-kompatybilnosc.md).

## Blender 5.2

Program modelowania to Blender 5.2, podpięty pod oficjalny MCP Blender Lab, a ten most pod rejestr CCGS. Opis: [docs/BLENDER-MCP.md](docs/BLENDER-MCP.md). Pin mostu: [third_party/blender-mcp-pin.json](third_party/blender-mcp-pin.json). Dodatek wymaga Blendera 5.1.0 lub nowszego, więc 5.2 jest w zakresie. Blender 4.10 i Blender 5.1 nie są programem modelowania. Dodatek wchodzi tylko do 5.2, poleceniem `python3 tools/configure_blender_52.py` na komputerze, na którym ta wersja stoi. Wpis `modeling` jest przypisany, a logowanie nie jest potwierdzone, dopóki producent nie otworzy Blendera 5.2 z włączonym dodatkiem. Luka: [production/gaps/GAP-004-blender-login.md](production/gaps/GAP-004-blender-login.md). To nie zmienia pinu silnika.

OpenRouter nie wchodzi w skład zestawu. Nie ma jego klucza, serwera ani programu w rejestrze. Darmowy Blender 5.2 stoi w tym miejscu: obraz, ikona i concept art powstają w Blenderze, nie w chmurze. Wpis `concept-art` ma program Blender 5.2, licencję `free` i właściciela `art-director`. Logowanie tego wpisu też nie jest potwierdzone.

## UnrealMCP

UnrealMCP (edycja społecznościowa CodeFizz, https://github.com/aadeshrao123/Unreal-MCP) nie jest zainstalowane. Python MCP `unrealmcp` i `execute_python` idą do kubła. Zostają UnrealClaude i Blender 5.2. Zapis: [docs/UNREALMCP.md](docs/UNREALMCP.md). Luka: [production/gaps/GAP-005-unrealmcp.md](production/gaps/GAP-005-unrealmcp.md). To nie zmienia pinu.

Mapa tych zapisów: [docs/KATALOGI.md](docs/KATALOGI.md).

## Katalog umiejętności

Katalog 25 poleceń `cfa` dla Gameplay Ability System nie jest zainstalowany. Nie tworzy systemu zdrowia, wytrzymałości, wzmocnień ani umiejętności. Nazwy z jego przykładów nie są treścią projektu. `GameplayTags` jest modułem silnika na linii 5.8 i nie wymaga wtyczki. Wtyczka `GameplayAbilities` zostaje wyłączona. Zapis: [docs/GAS-POLECENIA.md](docs/GAS-POLECENIA.md). To nie zmienia pinu.

## Katalog planu Blueprint

Katalog planu Blueprint i 10 poleceń struktur nie jest zainstalowany. Nie tworzy planu, spawnera, menu, wyliczenia ruchu ani struktury łupu. Nazwy z jego przykładów nie są treścią projektu. Zostają reguły edytora na linii 5.8: odczyt klasy nadrzędnej, widżet jako zmienna przed zdarzeniem powiązanym, kompilacja i odczyt grafu, nazwa wewnętrzna wyliczenia, jeden początkowy członek struktury. Zapis: [docs/BLUEPRINT-POLECENIA.md](docs/BLUEPRINT-POLECENIA.md). To nie zmienia pinu.

## Katalog edytora

Katalog edytora dla planów, materiałów, Niagara, rigów, animacji i dźwięku nie jest zainstalowany. Nie tworzy materiałów, efektów, postaci, animacji ani dźwięków. Nazwy z jego przykładów nie są treścią projektu. Zostają reguły edytora na linii 5.8. Dźwięk zostaje u `audio-director`. Zapis: [docs/EDYTOR-POLECENIA.md](docs/EDYTOR-POLECENIA.md). To nie zmienia pinu.

## Katalog świata i danych

Katalog świata i danych nie jest zainstalowany. Nie tworzy postaci, drzew, rzek, akcji wejścia ani tabel. Nazwy z jego przykładów nie są treścią projektu. Zostają reguły silnika na linii 5.8: Mutable od 5.8, warstwy edycji krajobrazu w 5.7 i 5.8, partycja świata, komponent UI widżetu oraz wiersz tabeli danych. Zapis: [docs/SWIAT-DANE.md](docs/SWIAT-DANE.md). To nie zmienia pinu. Nie dopisuje sektorów ani geografii.

## Pakiet Character Skills

Pakiet Character Skills (podręcznik UE4, wersja 1.0) nie jest zainstalowany. Nie migruje treści, nie podmienia szkieletu manekina i nie dodaje komponentu umiejętności. Sprint, pływanie, latanie, skok, unik, teleport, magia i telekineza z tego podręcznika nie są mechaniką projektu. Konstruktor umiejętności zostaje. Po dostosowaniu do linii 5.8 zasila drzewko umiejętności: umiejętność ma nazwę, da się ją włączyć albo wyłączyć, a konstruktor to kolejne kroki z opóźnieniem. Woda dla Character Movement to Physics Volume z włączonym Water Volume. To nie włącza pływania w projekcie. Zapis: [docs/CHARACTER-SKILLS.md](docs/CHARACTER-SKILLS.md). Luka: [production/gaps/GAP-006-character-skills.md](production/gaps/GAP-006-character-skills.md). To nie zmienia pinu.

## Katalog narzędzi edytora

Katalog narzędzi edytora nie jest zainstalowany. Nie ustawia zmiennych konsoli, nie pakuje gry i nie generuje obrazów. OpenRouter zostaje poza zestawem. Python w edytorze zostaje wyłączony. Zostają reguły na linii 5.8: rejestr konsoli nie obejmuje poleceń FExec, `help` na Windowsie otwiera przeglądarkę, `Quit` zamyka edytor, po zapisie zmiennej jest odczyt, a budżet klatek pochodzi ze śladu. Zapis: [docs/NARZEDZIA-EDYTORA.md](docs/NARZEDZIA-EDYTORA.md). To nie zmienia pinu.

## Notatki o promptach

Notatki z 16 listopada 2026 nie instalują produktu do sterowania edytorem. Zostają krótkie prompty: jedno polecenie, iteracja, miejsce, kontekst, zasada, czasownik, zakres i podział dużego zadania. Błąd jest odczytany, naprawiony i zapisany w notatce zespołu. Blueprint przy próbie przeniesienia do C++ zostaje, a to, czego nie da się przenieść, jest oznaczone. Zdjęcie nie domalowuje fragmentów, których nie pokazało. Zapis: [docs/PROMPTY.md](docs/PROMPTY.md). To nie zmienia pinu.

## the private game

P.P. to the private game. Gra leży tylko na komputerze użytkownika. Tego projektu nie ma w tym repozytorium. Test na żywo odbywa się na tamtym komputerze. Ten plik nie dostaje z tej gry sektorów ani assetów.

## Pliki z komputera

Pliki sprawdzone 16 listopada 2026 zostają na tamtym komputerze, poza tekstem zatwierdzonym niżej. Z notatki tytułu zostaje nazwa modułu kanon i zakaz jej zmiany przy rename. Podtytuł tej notatki to LOCKDOWN. the editor product nie jest zainstalowany. Kopia 1:1 nie jest edytowana ręcznie i nie leży w tym repozytorium. Alarm kasowania nie jest wykonywany. Gold i patch z tamtych notatek nie są wydaniem tego zestawu. Skrypty buildu, mapy i zamknięcia edytora nie są uruchamiane. Notatki opisują edytor 5.7. Zapis: [docs/PLIKI-PC.md](docs/PLIKI-PC.md). To nie zmienia pinu.

## tekst kanonu

Użytkownik 16 listopada 2026 zatwierdził fabułę, dialogi, imiona i rejestr frakcji z przekazu i z notatki alarmu. Zostają. Ghost i Dziekan to jedna osoba. Ghost nie mówi. Dialogi głównych bohaterów są tylko wlasciciela. Marta zostaje z rolą w bazie. Roman i Lech zostają poza kanonem, bez echa. Rejestr frakcji sojuszników numer 6 zostaje. Relacje getta L0–L3 nie są zamknięte. Pełnych linii dialogowych w tych plikach nie było. Zapis: [design/narrative/REMOVED.md](design/narrative/REMOVED.md).

## Czego ten dokument nie stwierdza

Nie ma zatwierdzonej listy ośmiu sektorów i nie ma zatwierdzonego przepisu craftingu. Tekst z [design/narrative/REMOVED.md](design/narrative/REMOVED.md) jest zatwierdzony. Poza tym plikiem agenci zgłaszają lukę i propozycję. Nie dopisują faktu.

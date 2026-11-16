# Pliki z komputera

Sprawdzenie z 16 listopada 2026. Gra zostaje na komputerze użytkownika. Tych plików nie skopiowano do zestawu. the editor product nie jest zainstalowany. Skryptów nie uruchamiano.

Źródło to notatki i skrypty z the private game, w tym tytuł, przekaz dla AI, gold, patch, instrukcję gry, kopię 1:1, alarm kasowania, skrypty buildu i pusty cache zapytań Cesium.

## Co zostaje

Zostają granice. Nie powstaje z nich mapa, postać, mechanika ani wydanie. Właściciel pinu i the editor product zostaje `technical-director`. Właściciel tekstu zostaje `narrative-director`. Właściciel wydania zostaje `release-manager`.

Nazwa:

- Tytuł notatki: the private game. Podtytuł tej notatki: LOCKDOWN.
- Nazwa modułu i folderu technicznego: kanon. Notatka każe tej nazwy nie zmieniać przy rename projektu.

Tekst:

- Fabuła, dialogi, imiona i rejestr frakcji zostają. Użytkownik zatwierdził je 16 listopada 2026.
- Zapis: [design/narrative/REMOVED.md](../design/narrative/REMOVED.md).
- Ghost i Dziekan to jedna osoba. Ghost nie mówi. Dialogi głównych bohaterów są tylko wlasciciela.
- Marta zostaje z rolą w bazie. Roman i Lech zostają poza kanonem, bez echa. Rejestr frakcji 6 zostaje. Kasowanie z alarmu nie jest wykonywane.
- Pełnych linii dialogowych w przekazanych plikach nie było. Zostają zasady mówienia.

Kopia:

- Kopia 1:1 nie jest edytowana ręcznie.
- Przywrócenie pomija katalogi odtwarzalne: Intermediate, Binaries, DDC, .vs, cache crashy i cache przeglądarki.
- Tej kopii nie ma w tym repozytorium. Skryptu kopii tu nie ma.

Alarm:

- Notatka alarmu każe wymazać dane jednej frakcji przy kopii na dwa dyski.
- Zestaw tego nie wykonuje. Nie kopiuje rejestru. Nie zostawia imion.

Silnik:

- Notatki z komputera opisują edytor 5.7. Pin zestawu zostaje Unreal Engine 5.8.
- Luka [GAP-001](../production/gaps/GAP-001-pin-silnika.md) zostaje otwarta. Sam opis nie jest decyzją.

## Co idzie do kubła

Reszta plików nie wchodzi do zestawu.

- Jedyna mapa, układ miasta, pliki podkładu i tryby buildu mapy, w tym tryb pełnego miasta. Map tu nie ma.
- Notatka „jak zagrać” i sterowanie z niej. Ruch, skok, sprint, interakcja i przykucnięcie z tej notatki nie są mechaniką tego zestawu. Python w edytorze zostaje wyłączony.
- Skrypty buildu, kompilacji modułu, importu, cooka i zamknięcia edytora. Żaden z nich nie jest uruchamiany. Jeden skrypt startu jest osobisty i zostaje na tamtym komputerze.
- Gold i patch z tamtych notatek. Kandydat gold i patch dnia pierwszego nie są wydaniem tego zestawu. Nie ma tu podsystemów wersji, live ops, zapisu, dostępności ani DLC. Pełny cook w tamtej notatce był jeszcze odhaczony jako brakujący.
- Wtyczki, o których przekaz mówi, że na dysku zostają wyłączone. Zestaw ich nie włącza i nie wciąga.
- the editor product: 39 narzędzi, generowanie klas, automatyczna naprawa kodu, ślad GAS, edytor, sekwencer, indeks PDB i logowanie. Źródło opisu: https://github.com/Next-Stage-Inc/ue-code-mcp. Wtyczki nie skopiowano. `GameplayAbilities` zostaje wyłączone.
- Pusty plik `cesium-request-cache.sqlite`. Cache zapytań Cesium nie wchodzi. Wtyczki Cesium tu nie ma.
- Ścieżki dysków z tych plików. Zostają na tamtym komputerze.

To nie zmienia pinu.

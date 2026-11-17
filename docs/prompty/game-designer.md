---
licence: wlasny_PP
agent: game-designer
zrodlo: wlasny_PP
---

# Prompty agenta `game-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-game-designer-01 — Doprecyzowanie jednego systemu w GDD sekcja po sekcji

- **Agent:** `game-designer`
- **Skill:** `design-system` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący GDD albo jedna istniejąca sekcja systemu, wskazana w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik GDD.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Doprecyzuj
- **Zakres:** Tylko jeden wskazany system w tym dokumencie. Poza zakresem: mapa wszystkich systemów, kod, ekonomia poza tym systemem, cały tytuł.
- **Kryterium:** Sekcje wymagane przez skill są albo wypełnione cytatem z dokumentu, albo oznaczone jako brak. Dokument nie jest nadpisywany bez potwierdzenia.
- **Duże zadanie:**
  1. Wypisz istniejące sekcje wskazanego systemu. **Kryterium punktu:** Wypis pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Doprecyzuj brakujące sekcje jako pytania i zależności już nazwane w dokumencie. **Kryterium punktu:** Nie powstaje nowa mechanika bez źródła.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż uzupełnienie do przeglądu przed zapisem. **Kryterium punktu:** Plik GDD zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-game-designer-02 — Porównanie dokumentów z rejestrem encji

- **Agent:** `game-designer`
- **Skill:** `consistency-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden albo dwa istniejące GDD oraz istniejący rejestr encji, wskazane w zadaniu. Jeśli rejestr to `design/registry/entities.yaml`, użyj tego pliku.
- **Miejsce:** Wskazane istniejące GDD oraz istniejący rejestr encji.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko wskazane dokumenty wobec rejestru: sprzeczne statystyki, różne nazwy tej samej encji, brak encji w rejestrze. Poza zakresem: nowa encja, cały zestaw dokumentów, fabuła poza danymi.
- **Kryterium:** Raport jest listą konfliktów z cytatami z GDD i z rejestru. Brak konfliktu też jest wynikiem. Rejestr nie jest zmieniany.
- **Duże zadanie:**
  1. Wypisz z wskazanych GDD nazwy encji i liczby, które powinny być w rejestrze. **Kryterium punktu:** Każda pozycja ma miejsce w GDD.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj je z rejestrem encji. **Kryterium punktu:** Konflikt wymaga obu stron. Brak w rejestrze jest oznaczony jako luka, nie jako nowy wpis.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji rejestru i GDD. **Kryterium punktu:** Pliki źródłowe zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-game-designer-03 — Sporządzenie raportu z jednego playtestu

- **Agent:** `game-designer`
- **Skill:** `playtest-report` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące notatki z jednego playtestu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik notatek z playtestu.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazany playtest i szablon skilla `playtest-report`. Poza zakresem: zmiana GDD, nowy playtest, publiczna komunikacja.
- **Kryterium:** Raport wypełnia pola szablonu wyłącznie danymi z notatek. Puste pole jest puste, nie domyślne.
- **Duże zadanie:**
  1. Odczytaj notatki i rozmieść fakty w polach szablonu raportu. **Kryterium punktu:** Każdy fakt ma źródło w notatkach.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz obserwacje, które są opinią, oddzielnie od faktów. **Kryterium punktu:** Opinia nie staje się zmianą projektu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż raport do przeglądu, bez edycji GDD. **Kryterium punktu:** Żaden dokument projektowy nie zostaje zmieniony.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-game-designer-04 — Rozbicie jednego koncepcu na systemy i zależności

- **Agent:** `game-designer`
- **Skill:** `map-systems` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący koncepcy, brief albo zapis filarów, wskazany w zadaniu. Nie cały projekt, jeśli wejście tego nie ogranicza — wtedy tylko wskazany wycinek.
- **Miejsce:** Wskazany w zadaniu istniejący plik koncepcu albo briefu.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zmapuj
- **Zakres:** Tylko systemy i zależności już wynikające ze wskazanego koncepcu. Poza zakresem: pisanie pełnych GDD, architektura kodu, dodawanie systemów, których koncepcy nie nazywa.
- **Kryterium:** Mapa systemów cytuje źródła w koncepcie. System, którego nie ma w koncepcie, nie zostaje dopisany.
- **Duże zadanie:**
  1. Wypisz nazwy systemów i pojęć obecne w koncepcie. **Kryterium punktu:** Lista pochodzi z pliku koncepcu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zmapuj zależności wyłącznie między tymi nazwami i zaproponuj kolejność projektowania. **Kryterium punktu:** Każda zależność łączy dwie nazwy z listy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz mapę do przeglądu, bez tworzenia nowych GDD. **Kryterium punktu:** Nie powstaje nowy dokument systemu jako prawda projektu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-game-designer-05 — Lekka specyfikacja jednej małej zmiany mechaniki

- **Agent:** `game-designer`
- **Skill:** `quick-design` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednej małej zmiany albo jednej istniejącej mechaniki do dostrojenia, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący zapis mechaniki albo istniejąca historia / karta.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Opisz
- **Zakres:** Tylko wskazana mała zmiana. Skill pomija pełny GDD. Poza zakresem: nowy system, zmiana wielu mechanik, implementacja.
- **Kryterium:** Lekka specyfikacja mieści się w zakresie jednej zmiany, ma wejście, oczekiwany efekt i kryterium, oraz daje się wstawić do istniejącej historii. Nie zastępuje GDD całego systemu.
- **Duże zadanie:**
  1. Odczytaj istniejący opis zmiany i ogranicz go do jednego czasownika i jednego zakresu. **Kryterium punktu:** Zakres nie rozszerza się poza wskazaną zmianę.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Opisz efekt i kryterium sprawdzalne, bez nowych mechanik. **Kryterium punktu:** Kryterium da się potwierdzić albo obalić.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż specyfikację do przeglądu, bez edycji GDD systemu. **Kryterium punktu:** Pełny GDD zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

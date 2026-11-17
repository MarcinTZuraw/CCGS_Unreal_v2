---
licence: wlasny_PP
agent: ux-designer
zrodlo: wlasny_PP
---

# Prompty agenta `ux-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-ux-designer-01 — Doprecyzowanie specyfikacji UX jednego ekranu albo przepływu

- **Agent:** `ux-designer`
- **Skill:** `ux-design` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca specyfikacja UX, istniejący zapis podróży gracza albo istniejący opis jednego ekranu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik specyfikacji UX albo podróży gracza.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Doprecyzuj
- **Zakres:** Tylko wskazany ekran, przepływ albo HUD. Poza zakresem: cały produkt, implementacja, nowa mechanika, pełny audyt dostępności (to osobny przebieg).
- **Kryterium:** Specyfikacja ma sekcje skilla wypełnione cytatem albo oznaczone jako brak. Dokument nie jest nadpisywany bez potwierdzenia.
- **Duże zadanie:**
  1. Wypisz istniejące kroki przepływu i elementy wskazanego ekranu. **Kryterium punktu:** Wypis pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Doprecyzuj brakujące sekcje jako pytania, w tym minima dostępności już wymagane przez ten skill, bez rozszerzania zakresu na cały produkt. **Kryterium punktu:** Pytanie nie jest nowym ekranem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż uzupełnienie do przeglądu przed zapisem. **Kryterium punktu:** Plik zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ux-designer-02 — Ocena gotowości jednej specyfikacji UX albo HUD-u

- **Agent:** `ux-designer`
- **Skill:** `ux-review` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca specyfikacja UX, projekt HUD-u albo biblioteka wzorców, wskazana w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik specyfikacji albo HUD-u.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany dokument: kompletność, dostępność opisana w dokumencie, zgodność z GDD jeśli GDD jest w wejściu, gotowość. Poza zakresem: implementacja, cały produkt, nowy wygląd.
- **Kryterium:** Werdykt to dokładnie jeden z: APPROVED / NOT ASSESSED / NEEDS REVISION / MAJOR REVISION NEEDED, z listą braków w tym pliku.
- **Duże zadanie:**
  1. Odczytaj dokument i wypisz już zapisane wymagania przepływu oraz dostępności. **Kryterium punktu:** Lista cytuje istniejące miejsca.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń kompletność i zgodność z GDD, jeśli GDD jest wskazany. **Kryterium punktu:** Brak GDD daje stan „nie oceniono zgodności”, nie domysł.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Wystaw jeden z czterech werdyktów i przekaż do potwierdzenia. **Kryterium punktu:** Plik nie jest edytowany w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ux-designer-03 — Przegląd mapy akcji i ponownego przypisania jednego schematu

- **Agent:** `ux-designer`
- **Skill:** `disc-input-systems` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis akcji wejścia, istniejąca mapa albo istniejący ekran ponownego przypisania, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis wejścia albo istniejący ekran przypisań.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przejrzyj
- **Zakres:** Tylko wskazany schemat: nazwane akcje, martwa strefa drążka jeśli jest opisana, buforowane wciśnięcia, ponowne przypisanie i konflikty. Poza zakresem: nowy schemat, implementacja Enhanced Input (inny skill poza tym przeglądem), cały system walki. Skill jest niezależny od silnika; pinem pozostają 5.7.4 i 5.8.4.
- **Kryterium:** Raport oznacza konflikty i luki w istniejącym schemacie. Nowa akcja nie zostaje dodana.
- **Duże zadanie:**
  1. Spisz nazwane akcje i zasady przypisań z wejścia. **Kryterium punktu:** Lista pochodzi z pliku albo z ekranu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przejrzyj konflikty, martwą strefę i bufor, jeśli są w zakresie skilla i wejścia. **Kryterium punktu:** Każdy zarzut ma źródło. Brak zapisu martwej strefy jest luką, nie nową wartością.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez zmiany schematu. **Kryterium punktu:** Opis wejścia zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ux-designer-04 — Wydzielenie wniosków UX z jednego playtestu

- **Agent:** `ux-designer`
- **Skill:** `playtest-report` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące notatki z jednego playtestu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik notatek z playtestu.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wydziel
- **Zakres:** Tylko wskazany playtest i obserwacje dotyczące przepływu, onboardingu albo zrozumiałości interfejsu. Poza zakresem: zmiana GDD, publiczna komunikacja, cały backlog.
- **Kryterium:** Lista wniosków UX ma cytaty z notatek i nie zmienia dokumentów projektowych. Opinia jest oddzielona od faktu.
- **Duże zadanie:**
  1. Wydziel z notatek obserwacje o przepływie, onboardingu i interfejsie. **Kryterium punktu:** Każda obserwacja ma miejsce w notatkach.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oddziel fakt od opinii i zapisz pytania do specyfikacji UX. **Kryterium punktu:** Pytanie nie jest nowym ekranem ani nową mechaniką.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż listę do przeglądu, bez edycji specyfikacji. **Kryterium punktu:** Specyfikacja UX zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ux-designer-05 — Sprawdzenie czytelności jednego HUD-u pod kątem widzenia barw i napisów

- **Agent:** `ux-designer`
- **Skill:** `ue-ui-accessibility-hud` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący HUD albo istniejąca specyfikacja HUD-u, wskazane w zadaniu, plus istniejący zapis wielkości napisów jeśli jest.
- **Miejsce:** Wskazany w zadaniu istniejący HUD albo jego specyfikacja.
- **Kontekst:** Nie wymyśla się CVar spoza skilla. Enhanced Input nie jest przedmiotem tego promptu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany HUD: podgląd niedoboru widzenia barw, wielkość czcionki napisów, czytelność informacji, które skill obejmuje. Poza zakresem: ekran ponownego przypisania jako osobny audyt, czytnik ekranu, nowy HUD.
- **Kryterium:** Notatka kończy się linią `CCGS_UI A11Y_HUD` albo listą braków dokumentacji, bez wymyślonych CVar i bez zmiany HUD-u.
- **Duże zadanie:**
  1. Spisz z HUD-u albo ze specyfikacji decyzje o kolorze, napisach i kontrastujących znacznikach. **Kryterium punktu:** Lista pochodzi z wejścia. Brak decyzji jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec dowodów skilla, bez wymyślania CVar. **Kryterium punktu:** Każda luka wskazuje miejsce w HUD-zie albo w specyfikacji.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI A11Y_HUD` albo brak danych, bez edycji. **Kryterium punktu:** HUD zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

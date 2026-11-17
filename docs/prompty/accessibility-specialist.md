---
licence: wlasny_PP
agent: accessibility-specialist
zrodlo: wlasny_PP
---

# Prompty agenta `accessibility-specialist`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-accessibility-specialist-01 — Sprawdzenie ponownego przypisania jednej akcji Enhanced Input

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-enhanced-input` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący Input Action oraz istniejący Mapping Context wskazane w zadaniu, plus istniejący opis ekranu zmian przypisań (specyfikacja albo widżet).
- **Miejsce:** Wskazany w zadaniu istniejący Mapping Context albo istniejący zapis w `production/team/accessibility-specialist/notes.md`.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko jedna wskazana akcja Enhanced Input i jej ponowne przypisanie w jednym Mapping Context. Poza zakresem: nowe akcje, CommonUI, GAS, nowe CVar.
- **Kryterium:** Notatka wymienia istniejącą akcję, istniejący kontekst mapowania oraz stwierdza, czy ponowne przypisanie da się potwierdzić bez wymyślania nowych typów wejścia. Brak zgody na skrypt zostaje brakiem uruchomienia skryptu.
- **Duże zadanie:**
  1. Odczytaj wskazany Input Action i Mapping Context. Spisz nazwę akcji, istniejące wyzwalacze i modyfikatory. **Kryterium punktu:** Lista pochodzi wyłącznie z istniejącego assetu albo z istniejącego opisu. Nic nie zostaje dopisane.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj ten zapis z istniejącym opisem ekranu zmian przypisań. **Kryterium punktu:** Każda różnica ma wskazane miejsce w pliku albo w assecie. Brak różnicy też jest zapisany.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz werdykt w notatce zespołu: da się potwierdzić / brakuje danych / wymaga poprawki we wskazanym pliku. **Kryterium punktu:** Werdykt mieści się w jednym z trzech stanów i nie wprowadza nowej akcji wejścia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-accessibility-specialist-02 — Przegląd dostępności jednej specyfikacji UX albo jednego HUD-u

- **Agent:** `accessibility-specialist`
- **Skill:** `ux-review` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca specyfikacja UX, projekt HUD-u albo biblioteka wzorców, wskazana w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik specyfikacji UX albo HUD-u.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany dokument albo wskazany HUD, wyłącznie pod kątem dostępności (kontrast, skala tekstu, etykiety, sterowanie). Poza zakresem: nowy wygląd, nowa mechanika, cały projekt.
- **Kryterium:** Werdykt to dokładnie jeden z: APPROVED / NOT ASSESSED / NEEDS REVISION / MAJOR REVISION NEEDED, z listą braków przypiętych do istniejących miejsc w pliku.
- **Duże zadanie:**
  1. Odczytaj wskazany plik i wypisz wymagania dostępności, które już w nim są. **Kryterium punktu:** Lista cytuje istniejące zdania albo nagłówki. Nic nie zostaje dopisane jako nowy wymóg projektowy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń kompletność tych wymagań względem listy kontrolnej skilla `ux-review` (dostępność, zgodność z GDD, gotowość). **Kryterium punktu:** Każda luka wskazuje brakujące miejsce w tym samym pliku, bez tworzenia nowego dokumentu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Wystaw jeden werdykt z czterech dopuszczalnych i zapisz go do przeglądu przed zapisem zmian. **Kryterium punktu:** Werdykt jest jednym z czterech stanów skilla. Zmiana pliku czeka na potwierdzenie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-accessibility-specialist-03 — Dowód dostępności HUD-u: podgląd widzenia barw, napisy, ekran przypisań

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-ui-accessibility-hud` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazany istniejący HUD albo wskazany istniejący ekran przypisań oraz, jeśli jest, istniejący zapis wielkości czcionki napisów.
- **Miejsce:** Wskazany w zadaniu istniejący widżet HUD albo ekran przypisań; wynik w `production/team/accessibility-specialist/notes.md`.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko jeden wskazany HUD albo jeden ekran przypisań. Dozwolone dowody z skilla: podgląd niedoboru widzenia barw, wielkość czcionki napisów, dostępność ekranu zmian przypisań. Poza zakresem: wymyślanie CVar spoza skilla, autorstwo nowych mapowań Enhanced Input, cały system UI.
- **Kryterium:** Notatka zawiera linię dowodu `CCGS_UI A11Y_HUD` albo wyraźny powód, czemu linii nie da się wystawić bez zgody na skrypt albo bez brakującego wejścia. Nie pojawiają się wymyślone CVar.
- **Duże zadanie:**
  1. Ustal, który z trzech dowodów skilla dotyczy wskazanego miejsca: podgląd widzenia barw, wielkość czcionki napisów, ekran przypisań. **Kryterium punktu:** Wybrany jest dokładnie jeden główny dowód. Pozostałe są oznaczone jako poza tym przebiegiem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zbierz istniejące ustawienia i assety potrzebne do tego dowodu. Nie dopisuj CVar, których skill zabrania wymyślać. **Kryterium punktu:** Każda nazwa pochodzi ze skilla albo z istniejącego pliku. Brak nazwy jest zapisany jako brak danych.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI A11Y_HUD` albo werdykt „brakuje wejścia / brak zgody na skrypt”. **Kryterium punktu:** Wynik jest jedną linią dowodu albo jawnym brakiem, bez nowych ustawień silnika.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-accessibility-specialist-04 — Sprawdzenie obsługi czytnika ekranu w jednym widżecie Slate albo UMG

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-ui-accessibility-screen-reader` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący widżet Slate albo UMG wskazany w zadaniu oraz, jeśli jest, istniejący opis etykiet dostępności.
- **Miejsce:** Wskazany w zadaniu istniejący widżet; wynik w `production/team/accessibility-specialist/notes.md`.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wskaż
- **Zakres:** Tylko jeden wskazany widżet i jego etykiety albo ścieżka tekstu na mowę opisane w skillu. Poza zakresem: Enhanced Input, powiadomienia ECN, nowy system TTS, cały HUD.
- **Kryterium:** Notatka wymienia istniejące etykiety albo ich brak w widżecie i kończy się linią `CCGS_UI A11Y_SR` albo jawnym brakiem danych. Nie powstaje nowy widżet.
- **Duże zadanie:**
  1. Odczytaj wskazany widżet i spisz istniejące etykiety, teksty dostępności albo ich brak. **Kryterium punktu:** Lista dotyczy tylko tego widżetu i pochodzi z istniejącego assetu albo opisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj ten spis z wymaganiami skilla dla czytnika ekranu albo tekstu na mowę w Slate/UMG. **Kryterium punktu:** Każda luka wskazuje konkretne miejsce w widżecie. Brak wymyślonych interfejsów API.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI A11Y_SR` albo werdykt „brakuje wejścia”. **Kryterium punktu:** Wynik nie wychodzi poza wskazany widżet i nie uruchamia skryptu bez zgody.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-accessibility-specialist-05 — Kontrola etykiet, fokusu i potwierdzeń jednej planszy menu

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-designops-motor-cognitive` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca plansza menu albo jeden istniejący HUD wskazany w zadaniu, plus informacja, czy wymagany jest fokus pada.
- **Miejsce:** Wskazany w zadaniu istniejący plik planszy menu albo HUD-u.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko jedna wskazana plansza: etykiety dostępności albo dymki, fokus, nawigacja oraz potwierdzenie działań niszczących, zgodnie ze skillem `ue-designops-motor-cognitive`. Poza zakresem: kotwice i bezpieczny obszar jako osobny audyt, skala typografii (`ue-designops-text-scaling`), Enhanced Input, czytnik ekranu, nowy styl, cały produkt.
- **Kryterium:** Raport kończy się linią `CCGS_DESIGNOPS MOTORCOG` albo jawnym brakiem danych. Każda sterowalna kontrolka ma istniejącą etykietę albo dymek. Nie wymyśla się `SetAccessibleText` ani `SetMinimumDesiredSize`. Plansza nie jest edytowana.
- **Duże zadanie:**
  1. Spisz sterowalne kontrolki wskazanej planszy oraz ich istniejące etykiety, dymki i stan fokusu. **Kryterium punktu:** Lista pochodzi z planszy albo ze specyfikacji. Brak etykiety jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec skilla: `GetAccessibleText` / `ToolTipText`, fokus (`SetUserFocus` / `SetAllUserFocus`) i pisemne potwierdzenie działań niszczących, jeśli takie są. **Kryterium punktu:** Nie pojawiają się `SetAccessibleText` ani `SetMinimumDesiredSize`. Brak typów spoza skilla.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_DESIGNOPS MOTORCOG` albo brak danych, bez zmiany widżetu i bez autorstwa Enhanced Input. **Kryterium punktu:** Asset zostaje nietknięty. Żaden Mapping Context nie zostaje utworzony.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

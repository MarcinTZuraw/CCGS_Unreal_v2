---
licence: wlasny_PP
agent: ui-programmer
zrodlo: wlasny_PP
---

# Prompty agenta `ui-programmer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-ui-programmer-01 — Sprawdzenie współdziałania Enhanced Input z jednym ekranem UI

- **Agent:** `ui-programmer`
- **Skill:** `ue-enhanced-input` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący Mapping Context oraz istniejący ekran UI albo widżet CommonUI, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący Mapping Context oraz istniejący widżet.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana para: akcje Enhanced Input i ich współdziałanie z tym ekranem (fokus, routing). Poza zakresem: nowe akcje, cały system wejścia, GAS, nowy ekran.
- **Kryterium:** Raport opisuje istniejące akcje i to, jak wskazany ekran je odbiera. Konflikty mają źródło w kontekście albo w widżecie. Nic nie zostaje dopisane do mapowania.
- **Duże zadanie:**
  1. Spisz akcje i wyzwalacze z wskazanego Mapping Context, które dotyczą tego ekranu. **Kryterium punktu:** Lista pochodzi z kontekstu. Brak akcji UI jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź współdziałanie z wskazanym widżetem (fokus, przejmowanie wejścia). **Kryterium punktu:** Każdy konflikt wskazuje istniejące miejsce.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wynik, bez edycji kontekstu i widżetu. **Kryterium punktu:** Oba assety zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ui-programmer-02 — Kontrola widoku-modelu C++ albo Blueprint jednego ekranu

- **Agent:** `ui-programmer`
- **Skill:** `ue-ui-mvvm` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca klasa widoku-modelu oraz istniejący widżet UMG wskazanego ekranu.
- **Miejsce:** Wskazana w zadaniu istniejąca klasa widoku-modelu albo istniejący widżet.
- **Kontekst:** Oficjalna wtyczka ModelViewViewModel. MVVMTools zostają oznaczone jako TYLKO 5.8.4 i nie wchodzą na pinie 5.7.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko wskazany ekran: pola i pola poleceń widoku-modelu oraz ich wiązania. Poza zakresem: styl wizualny, cały framework UI, interfejs wyłącznie Slate.
- **Kryterium:** Raport kończy się linią `CCGS_UI MVVM` albo listą pól bez wiązania. Klasa nie jest przepisywana w tym przebiegu.
- **Duże zadanie:**
  1. Spisz pola i polecenia istniejącego widoku-modelu. **Kryterium punktu:** Lista pochodzi z klasy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zweryfikuj wiązania z wskazanym widżetem. MVVMTools oznacz jako TYLKO 5.8.4, jeśli się pojawią. **Kryterium punktu:** Brak typów spoza oficjalnej wtyczki i skilla.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI MVVM` albo braki, bez edycji kodu. **Kryterium punktu:** Kod i widżet zostają nietknięte do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ui-programmer-03 — Wydzielenie twardych napisów z jednego ekranu do FText

- **Agent:** `ui-programmer`
- **Skill:** `ue-ui-string-tables` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący widżet albo plik źródłowy ekranu z tekstem dla gracza.
- **Miejsce:** Wskazany w zadaniu istniejący widżet albo plik źródłowy.
- **Kontekst:** Iteracja nie dopisuje faktu. Skill nie służy do uruchamiania GatherText.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wydziel
- **Zakres:** Tylko wskazany ekran: twarde napisy kontra `FText` i `UStringTable`. Poza zakresem: tłumaczenia, commandlet zbierania, cały UI.
- **Kryterium:** Lista twardych napisów ma miejsca w pliku i nadaje się do późniejszego przeniesienia do tabeli po potwierdzeniu. Żaden tekst nie zostaje przetłumaczony ani przeniesiony w tym przebiegu.
- **Duże zadanie:**
  1. Wydziel teksty dla gracza ze wskazanego ekranu i oznacz typ. **Kryterium punktu:** Każdy tekst ma miejsce w pliku albo w widżecie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wskaż, które powinny być w `FText` albo w `UStringTable`, bez tworzenia nowych kluczy poza listą. **Kryterium punktu:** Propozycja czeka na potwierdzenie. Brak tłumaczeń.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI STRINGS` albo listę twardych napisów, bez edycji. **Kryterium punktu:** Pliki zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ui-programmer-04 — Porównanie jednego ekranu z zapisanym budżetem UI

- **Agent:** `ui-programmer`
- **Skill:** `ue-ui-perf-budgets` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący zapisany budżet klatki albo liczby widżetów UMG/Slate oraz wskazany istniejący ekran albo istniejący pomiar, jeśli jest.
- **Miejsce:** Wskazany w zadaniu istniejący zapis budżetu albo istniejący pomiar, wynik w `production/team/ui-programmer/notes.md`.
- **Kontekst:** Budżetu nie ustala się hasłem „zrób profil”. Domyślne 60 klatek nie jest budżetem projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko wskazany ekran wobec już zapisanego budżetu. Linia `CCGS_UI PERF`. Poza zakresem: wymyślanie `stat UMG`, nowy budżet, invalidacja (inny skill), cały projekt.
- **Kryterium:** Porównanie używa wyłącznie zapisanego budżetu i istniejącego pomiaru albo stwierdza brak pomiaru / brak zgody. Nowy budżet nie zostaje wymyślony.
- **Duże zadanie:**
  1. Odczytaj zapisany budżet. Jeśli go nie ma, zatrzymaj się z werdyktem „brak budżetu”. **Kryterium punktu:** Budżet ma źródło w pliku albo go nie ma. 60 klatek nie zostaje przyjęte jako budżet.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj istniejący pomiar wskazanego ekranu z tym budżetem, albo oznacz brak pomiaru. **Kryterium punktu:** Brak zgody na skrypt zatrzymuje nowy pomiar.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI PERF` albo jawny brak, bez zmiany widżetów. **Kryterium punktu:** UI zostaje nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ui-programmer-05 — Kontrola wyboru FText, FString i FName w jednym pliku UI

- **Agent:** `ui-programmer`
- **Skill:** `ue-core-types-and-containers` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący plik C++ albo nagłówek związany z UI, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik źródłowy.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oznacz
- **Zakres:** Tylko wskazany plik: użycie `FText`, `FString`, `FName` oraz, jeśli występują, kontenerów z skilla. Poza zakresem: refaktor całego UI, nowe typy, zmiana logiki ekranu.
- **Kryterium:** Raport oznacza każde miejsce, w którym typ ciągu jest niezgodny z zasadami skilla (na przykład twardy `FString` dla tekstu gracza). Plik nie jest edytowany w tym przebiegu.
- **Duże zadanie:**
  1. Spisz w pliku użycia `FText`, `FString` i `FName`. **Kryterium punktu:** Lista ma numery miejsc w pliku. Ścieżka jest względna.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz odstępstwa od zasad skilla, zwłaszcza tekst dla gracza poza `FText`. **Kryterium punktu:** Każde odstępstwo cytuje istniejące użycie. Brak wymyślonych typów.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż listę do przeglądu, bez edycji pliku. **Kryterium punktu:** Plik źródłowy zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

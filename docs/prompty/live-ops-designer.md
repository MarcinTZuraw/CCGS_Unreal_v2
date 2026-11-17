---
licence: wlasny_PP
agent: live-ops-designer
zrodlo: wlasny_PP
---

# Prompty agenta `live-ops-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-live-ops-designer-01 — Ułożenie koordynacji zespołu dla jednego sezonu albo wydarzenia

- **Agent:** `live-ops-designer`
- **Skill:** `team-live-ops` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednego sezonu albo jednego wydarzenia na żywo, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis sezonu albo wydarzenia.
- **Kontekst:** Każde przekazanie zadania jest kartą zadania. Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ułóż
- **Zakres:** Tylko wskazane wydarzenie albo sezon: kto z zespołu live-ops (projektant ekonomii, analityk, społeczność, pisarz) za co odpowiada. Poza zakresem: implementacja, cały kalendarz na rok, nowy battle pass, którego nie ma we wejściu.
- **Kryterium:** Szkic podziału ról cytuje fakty z opisu wydarzenia i ma jasny poza zakres. Nie powstaje nowy sezon.
- **Duże zadanie:**
  1. Wypisz z opisu cele i treści wskazanego wydarzenia. **Kryterium punktu:** Lista pochodzi z opisu. Nic nie zostaje zapowiedziane ponad źródło.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ułóż podział ról i karty przekazania wyłącznie dla tego wydarzenia. **Kryterium punktu:** Każda rola ma jedno wejście i jedno kryterium gotowości.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do potwierdzenia, bez zapisu kart i bez publikacji. **Kryterium punktu:** Żadne przekazanie nie zostaje utworzone bez zgody.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-live-ops-designer-02 — Sporządzenie noty poprawki dla wskazanej zmiany na żywo

- **Agent:** `live-ops-designer`
- **Skill:** `patch-notes` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący changelog albo spis zmian jednego wydarzenia albo jednej poprawki na żywo, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący changelog albo spis zmian.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazana zmiana na żywo, w języku gracza. Poza zakresem: cały sezon, komunikacja kryzysowa, zmiany spoza źródła.
- **Kryterium:** Szkic noty ma źródło dla każdego punktu i czeka na potwierdzenie. Nic nie zostaje opublikowane.
- **Duże zadanie:**
  1. Wypisz zmiany z istniejącego źródła dla wskazanej poprawki albo wydarzenia. **Kryterium punktu:** Lista jest zamknięta na wejściu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Spisz je językiem gracza, bez dopisywania nagród albo godzin końca wydarzenia, których nie ma w źródle. **Kryterium punktu:** Każde zdanie wraca do wpisu źródłowego.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do przeglądu, bez publikacji. **Kryterium punktu:** Żaden kanał zewnętrzny nie zostaje użyty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-live-ops-designer-03 — Ocena nagłej poprawki na żywo wobec normalnego sprintu

- **Agent:** `live-ops-designer`
- **Skill:** `hotfix` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednego krytycznego defektu na żywo oraz, jeśli jest, istniejący zapis gałęzi i zatwierdzeń.
- **Miejsce:** Wskazany w zadaniu istniejący opis defektu albo istniejąca karta incydentu.
- **Kontekst:** Zmiana czeka na potwierdzenie. Krok przeglądu jest przed zapisem, nie po nim.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany defekt: czy wymaga ominięcia normalnego sprintu, jakie zatwierdzenia już są, co trzeba potwierdzić przed poprawką. Poza zakresem: samo wdrażanie, nowa funkcja, cały sezon.
- **Kryterium:** Notatka stwierdza, czy ścieżka hotfix ze skilla jest uzasadniona, i wymienia brakujące zatwierdzenia. Żadna gałąź nie zostaje utworzona w tym przebiegu.
- **Duże zadanie:**
  1. Odczytaj opis defektu i wypisz skutek dla graczy oraz istniejące zatwierdzenia. **Kryterium punktu:** Fakty pochodzą z opisu. Brak zatwierdzenia jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń, czy skillowy tor hotfix (gałąź, ślad zatwierdzeń, backport, audyt) jest potrzebny. **Kryterium punktu:** Werdykt jest: tak / nie / brak danych, z powodem z opisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz listę kroków do potwierdzenia, bez tworzenia gałęzi i bez wdrożenia. **Kryterium punktu:** Repozytorium i środowisko na żywo zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-live-ops-designer-04 — Sprawdzenie nagród w GDD jednego wydarzenia na żywo

- **Agent:** `live-ops-designer`
- **Skill:** `ue-designops-live-event-gdd` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący GDD jednego wydarzenia na żywo oraz, jeśli są, istniejące tabele albo wiersze nagród już cytowane w tym GDD.
- **Miejsce:** Wskazany w zadaniu istniejący plik GDD wydarzenia.
- **Kontekst:** Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wskaż
- **Zakres:** Tylko wskazane wydarzenie: siedem wymaganych sekcji skilla (cel, nazwa, start, koniec, uprawnienia, nagrody, wyjście) oraz źródło każdej już nazwanej nagrody. Poza zakresem: nowy event, nowy wiersz łupów, cały sezon, komunikacja.
- **Kryterium:** Raport kończy się linią `CCGS_DESIGNOPS EVENTGDD`. Każda nazwana nagroda ma istniejące źródło. Żadna liczba ani nagroda nie zostaje dopisana.
- **Duże zadanie:**
  1. Spisz z GDD siedem wymaganych sekcji oraz listę już nazwanych nagród. **Kryterium punktu:** Lista pochodzi z pliku. Brakująca sekcja jest luką, nie nową treścią.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wskaż, które nagrody mają istniejące źródło (wiersz, krzywa albo dokument), a które nie. **Kryterium punktu:** Każdy zarzut cytuje nazwę z GDD. Żaden nowy wiersz nie zostaje dodany.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_DESIGNOPS EVENTGDD`, bez edycji GDD i bez nowych tabel. **Kryterium punktu:** Pliki zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
## P-live-ops-designer-05 — Spisanie kalendarza i rytmu dropów jednego sezonu

- **Agent:** `live-ops-designer`
- **Skill:** `ue-designops-season-cadence` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący kalendarz albo plan treści jednego sezonu lub okna, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący kalendarz sezonu albo plan dropów.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazany sezon albo okno: sloty już nazwane, ich daty, typ treści, właściciel oraz rytm (`cadence_days`). Poza zakresem: cały produkt, nowy slot, GDD wydarzenia, kalendarz postów społeczności, ocena jakości artu.
- **Kryterium:** Raport kończy się linią `CCGS_DESIGNOPS SEASON`. Każdy wymieniony slot ma datę. Żaden slot nie zostaje dopisany do kalendarza.
- **Duże zadanie:**
  1. Spisz z kalendarza sloty wskazanego okna: datę, typ i właściciela. **Kryterium punktu:** Lista ma źródło w istniejącym pliku. Brak nowej pozycji.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zapisz `cadence_days` z pisemnej zasady albo z luk między datami i policz sloty bez daty. **Kryterium punktu:** Rytm nie jest zgadywany poza dokumentem i wyliczeniem z dat już zapisanych.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_DESIGNOPS SEASON` do przeglądu, bez zmiany kalendarza. **Kryterium punktu:** Plan treści zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

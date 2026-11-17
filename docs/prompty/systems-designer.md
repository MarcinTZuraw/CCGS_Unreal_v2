---
licence: wlasny_PP
agent: systems-designer
zrodlo: wlasny_PP
---

# Prompty agenta `systems-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-systems-designer-01 — Doprecyzowanie wzorów jednego podsystemu w GDD

- **Agent:** `systems-designer`
- **Skill:** `design-system` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca sekcja jednego podsystemu (na przykład walki, rzemiosła albo statusów) w istniejącym GDD, wskazana w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik GDD.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Doprecyzuj
- **Zakres:** Tylko wskazany podsystem i jego wzory już obecne albo brakujące w dokumencie. Poza zakresem: inne systemy, kod, nowa mechanika bez źródła.
- **Kryterium:** Sekcja ma wypisane istniejące wzory i pytania o brakujące pola. Nowe liczby nie wchodzą jako fakt.
- **Duże zadanie:**
  1. Wypisz istniejące wzory, zmienne i zależności wskazanego podsystemu. **Kryterium punktu:** Wypis pochodzi z GDD.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Doprecyzuj brakujące pola jako pytania, według układu skilla. **Kryterium punktu:** Pytanie nie jest nową wartością.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż uzupełnienie do przeglądu przed zapisem. **Kryterium punktu:** GDD zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-systems-designer-02 — Poszukiwanie złamanych progresji w istniejących wzorach

- **Agent:** `systems-designer`
- **Skill:** `balance-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące wzory albo tabele jednego systemu (walka, progresja albo statusy), wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik wzorów albo tabel.
- **Kontekst:** Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wskaż
- **Zakres:** Tylko wskazany zestaw wzorów: odchylenia, martwe końce, zdominowane strategie. Poza zakresem: nowy system, ekonomia całego tytułu, implementacja.
- **Kryterium:** Raport cytuje konkretne wartości i opisuje problem. Żadna liczba nie zostaje zmieniona.
- **Duże zadanie:**
  1. Spisz istniejące wzory i wartości ze wskazanego pliku. **Kryterium punktu:** Każda wartość ma miejsce w pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wskaż złamane progresje albo zdominowane ścieżki wyłącznie na tej podstawie. **Kryterium punktu:** Każdy zarzut cytuje wartość źródłową.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wnioski, bez edycji tabel. **Kryterium punktu:** Plik danych zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-systems-designer-03 — Zmapowanie zależności jednego wycinka systemów

- **Agent:** `systems-designer`
- **Skill:** `map-systems` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący wycinek koncepcu albo istniejący indeks systemów, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik koncepcu albo indeksu systemów.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zmapuj
- **Zakres:** Tylko wskazany wycinek systemów i zależności już nazwane w wejściu. Poza zakresem: pełna mapa produktu, nowe systemy, GDD wszystkich modułów.
- **Kryterium:** Mapa cytuje tylko nazwy z wejścia i ich zależności. System spoza wycinka nie zostaje dopisany.
- **Duże zadanie:**
  1. Wypisz nazwy systemów z wskazanego wycinka. **Kryterium punktu:** Lista pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zmapuj zależności między tymi nazwami. **Kryterium punktu:** Każda zależność łączy dwie nazwy z listy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz mapę do przeglądu, bez tworzenia nowych GDD. **Kryterium punktu:** Nie powstaje nowy dokument systemu jako prawda projektu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-systems-designer-04 — Ustalenie, co jeden system ma zapisywać w zapisie gry

- **Agent:** `systems-designer`
- **Skill:** `disc-save-systems` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednego systemu oraz, jeśli jest, istniejący opis zapisu i wczytywania.
- **Miejsce:** Wskazany w zadaniu istniejący opis systemu albo istniejący opis zapisu.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ustal
- **Zakres:** Tylko wskazany system: co już ma być serializowane, sloty i autozapis jeśli są w wejściu, wersjonowanie jeśli jest opisane. Poza zakresem: implementacja, cały stan gry, wymyślanie formatu spoza skilla i dokumentu. Skill jest niezależny od silnika; pinem pozostają 5.7.4 i 5.8.4.
- **Kryterium:** Lista pól do zapisu pochodzi z opisu systemu. Pole, którego nie ma w opisie, nie zostaje dodane jako fakt. Braki są pytaniami.
- **Duże zadanie:**
  1. Wypisz z opisu systemu dane, które już są nazwane jako stan trwały. **Kryterium punktu:** Lista pochodzi z dokumentu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ustal luki (slot, autozapis, wersja, zapis atomowy) jako pytania według skilla. **Kryterium punktu:** Luka nie jest nowym formatem zapisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż listę do przeglądu, bez pisania kodu zapisu. **Kryterium punktu:** Żaden plik zapisu nie zostaje utworzony ani zmieniony.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-systems-designer-05 — Sprawdzenie nagród i zakończeń epizodu Learning Agents

- **Agent:** `systems-designer`
- **Skill:** `ue-learning-agents-rewards-completions` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis nagród albo zakończeń epizodu Learning Agents, albo istniejące środowisko treningowe, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis nagród albo istniejąca klasa środowiska.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Nie wymyśla się typów spoza skilla.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany zestaw nagród i zakończeń opisanych w skillu (`ULearningAgentsTrainingEnvironment`, `GatherAgentReward`, `GatherAgentCompletion`, `ULearningAgentsRewards`, `ELearningAgentsCompletion`). Poza zakresem: nowa polityka, trening na żywo, cały interaktor, wymyślanie API.
- **Kryterium:** Raport zestawia istniejące nagrody i zakończenia z typami skilla i oznacza braki. Żadna nowa nagroda nie zostaje dopisana jako fakt implementacji.
- **Duże zadanie:**
  1. Spisz istniejące nagrody i warunki zakończenia z wejścia. **Kryterium punktu:** Lista pochodzi z opisu albo z klasy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec typów i metod skilla, bez dodawania nowych nagród. **Kryterium punktu:** Nazwy typów pochodzą ze skilla albo z istniejącego kodu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wynik do przeglądu, bez uruchamiania treningu. **Kryterium punktu:** Trening nie startuje. Pliki zostają nietknięte do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

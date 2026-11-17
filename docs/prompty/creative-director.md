---
licence: wlasny_PP
agent: creative-director
zrodlo: wlasny_PP
---

# Prompty agenta `creative-director`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-creative-director-01 — Zbadanie jednego pomysłu przed powstaniem GDD

- **Agent:** `creative-director`
- **Skill:** `brainstorm` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedno istniejące zdanie problemu albo jeden istniejący zapis filaru, wskazany w zadaniu. Nie cały koncept gry.
- **Miejsce:** Wskazany w zadaniu istniejący zapis filaru, briefu albo pytania.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zbadaj
- **Zakres:** Tylko wskazany pomysł albo wskazany filar. Poza zakresem: pełny GDD, architektura, produkcja, nowy świat, lista wszystkich systemów.
- **Kryterium:** Notatka ma trzy krótkie warianty wskazanego pomysłu i jeden werdykt: rozwinąć / odłożyć / odrzucić, z odwołaniem do istniejącego filaru albo briefu. Żaden wariant nie staje się faktem projektu.
- **Duże zadanie:**
  1. Odczytaj wskazane zdanie i powiązany filar albo brief, jeśli jest. **Kryterium punktu:** Źródło jest cytowane. Brak filaru jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zbadaj do trzech wariantów wyłącznie tego pomysłu, bez rozbudowy całego tytułu. **Kryterium punktu:** Każdy wariant mieści się w zakresie wskazanego pomysłu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Wystaw jeden werdykt i przekaż do potwierdzenia. Nie otwieraj GDD w tym przebiegu. **Kryterium punktu:** Żaden nowy dokument projektowy nie zostaje utworzony jako prawda projektu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-creative-director-02 — Przegląd jednego dokumentu projektowego przed przekazaniem

- **Agent:** `creative-director`
- **Skill:** `design-review` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący GDD albo jeden istniejący dokument projektowy, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący dokument projektowy.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przejrzyj
- **Zakres:** Tylko wskazany dokument: kompletność, spójność wewnętrzna, wykonalność, zgodność ze standardem projektowym. Poza zakresem: wszystkie GDD naraz, kod, nowa wizja tytułu.
- **Kryterium:** Werdykt recenzji jest jednoznaczny i wskazuje luki w tym samym dokumencie. Dokument nie jest nadpisywany bez potwierdzenia.
- **Duże zadanie:**
  1. Odczytaj dokument i wypisz cele oraz brakujące sekcje według skilla. **Kryterium punktu:** Braki wskazują konkretne miejsca albo brakujące nagłówki w tym pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przejrzyj spójność wewnętrzną i wykonalność przy pinach 5.7.4 i 5.8.4, bez wymyślania API. **Kryterium punktu:** Każda wątpliwość wykonalności ma zdanie w dokumencie jako źródło.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Wystaw werdykt i listę poprawek do potwierdzenia. **Kryterium punktu:** Plik źródłowy zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-creative-director-03 — Poszukiwanie sprzeczności między dwoma wskazanymi GDD

- **Agent:** `creative-director`
- **Skill:** `review-all-gdds` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Dokładnie dwa istniejące GDD albo dwa istniejące dokumenty systemowe, wskazane w zadaniu.
- **Miejsce:** Dwa wskazane w zadaniu istniejące pliki projektowe.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko te dwa dokumenty: sprzeczności, dominująca strategia, nierównowaga ekonomiczna albo odejście od filaru, jeśli filar jest w wejściu. Poza zakresem: pełny zestaw wszystkich GDD, poprawianie kodu, nowy filar.
- **Kryterium:** Raport wymienia wyłącznie sprzeczności między tymi dwoma plikami, z cytatami. Brak sprzeczności też jest zapisany. Inne dokumenty nie są oceniane.
- **Duże zadanie:**
  1. Wypisz twierdzenia obu dokumentów, które dotyczą tych samych pojęć. **Kryterium punktu:** Każde twierdzenie ma miejsce w jednym z dwóch plików.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj pary i oznacz zgodność albo sprzeczność. **Kryterium punktu:** Sprzeczność wymaga dwóch cytatów. Brak pary nie jest sprzecznością.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport do przeglądu, bez edycji obu GDD. **Kryterium punktu:** Oba pliki zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-creative-director-04 — Ocena rozrostu zakresu wobec pierwotnego planu

- **Agent:** `creative-director`
- **Skill:** `scope-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący pierwotny plan albo istniejący zakres kamienia milowego oraz istniejący spis bieżącej pracy, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plan oraz istniejący spis zakresu.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wskaż
- **Zakres:** Tylko wskazany kamień milowy albo wskazany wycinek planu. Poza zakresem: cały backlog na zawsze, cięcie bez potwierdzenia, nowy zakres.
- **Kryterium:** Raport pokazuje dodane, usunięte i niezmienione pozycje względem pierwotnego planu, z źródłem. Rekomendacja cięcia czeka na potwierdzenie i nie usuwa pracy.
- **Duże zadanie:**
  1. Spisz zakres z pierwotnego planu i zakres bieżący, tylko we wskazanym wycinku. **Kryterium punktu:** Obie listy mają źródło w istniejących plikach.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wskaż dodatki i ewentualny rozrost, z krótkim uzasadnieniem z dokumentów. **Kryterium punktu:** Żaden dodatek nie pochodzi z pamięci ani z domysłu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zaproponuj, co zostaje i co wraca do potwierdzenia jako kandydat do cięcia. Nic nie wycinaj. **Kryterium punktu:** Żadna pozycja planu nie zostaje usunięta w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-creative-director-05 — Ustalenie kryteriów jednego plasterka pionowego

- **Agent:** `creative-director`
- **Skill:** `vertical-slice` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące GDD, istniejąca architektura albo istniejąca specyfikacja UX wskazane jako podstawa plasterka, plus wskazany zakres plasterka, jeśli już jest zapisany.
- **Miejsce:** Wskazany w zadaniu istniejący dokument podstawy plasterka.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ustal
- **Zakres:** Tylko kryteria jednego wskazanego plasterka pionowego: co ma być zagrywalne od początku do końca pętli. Poza zakresem: budowa plasterka, cały tytuł, nowe systemy spoza dokumentów podstawy.
- **Kryterium:** Lista kryteriów wynika z istniejących dokumentów i ma sprawdzalne punkty. Nic, czego nie ma w podstawie, nie wchodzi do plasterka jako fakt.
- **Duże zadanie:**
  1. Wypisz z dokumentów podstawy elementy, które już są nazwane jako część plasterka albo pętli. **Kryterium punktu:** Lista ma źródła. Brak zapisu plasterka jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ustal sprawdzalne kryteria końca plasterka wyłącznie z tych elementów. **Kryterium punktu:** Każde kryterium da się potwierdzić albo obalić na podstawie istniejącego opisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż listę do potwierdzenia. Nie rozpoczynaj budowy ani nie dopisuj systemów. **Kryterium punktu:** Żaden nowy system nie zostaje dodany do zakresu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

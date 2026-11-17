---
licence: wlasny_PP
agent: ue-umg-specialist
zrodlo: wlasny_PP
---

# Prompty agenta `ue-umg-specialist`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-ue-umg-specialist-01 — Przegląd stosu aktywowalnych widżetów CommonUI

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-umg-commonui` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący stos widżetów CommonUI albo jeden istniejący aktywowalny widżet, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący widżet albo istniejący opis stosu UI.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przejrzyj
- **Zakres:** Tylko wskazany stos albo widżet: aktywacja, routing wejścia i fokus, styl, wiązanie sterowane zdarzeniami (MVVM) jeśli już jest. Poza zakresem: nowy ekran, cały HUD, Enhanced Input poza współdziałaniem już opisanym, budżet milisekund (to inny skill).
- **Kryterium:** Raport opisuje istniejącą hierarchię i oznaczone luki. Widżet nie jest przepisywany.
- **Duże zadanie:**
  1. Spisz hierarchię wskazanego stosu albo widżetu i sposób aktywacji. **Kryterium punktu:** Lista pochodzi z assetu albo opisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przejrzyj routing wejścia, fokus i istniejące wiązanie, bez dodawania widżetów. **Kryterium punktu:** Luki wskazują istniejące miejsca. Brak wymyślonych typów.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wnioski do przeglądu, bez edycji widżetu. **Kryterium punktu:** Asset UI zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ue-umg-specialist-02 — Dowód wiązania akcji CommonUI w jednym widżecie

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-ui-commonui-actions` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący aktywowalny widżet CommonUI, stos albo istniejące wiązanie akcji świadome platformy, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący widżet CommonUI.
- **Kontekst:** Skill uzupełnia `ue-umg-commonui`. Nie służy do mapowań Enhanced Input, wejścia GAS ani powiadomień ECN.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko wskazany widżet, stos albo wiązanie akcji CommonUI. Poza zakresem: Mapping Context Enhanced Input, GAS, ECN, nowy widżet.
- **Kryterium:** Notatka kończy się linią `CCGS_UI COMMONUI` albo jawnym brakiem danych / zgody. Nie powstaje nowe wiązanie bez potwierdzenia.
- **Duże zadanie:**
  1. Spisz istniejące wiązania akcji i sposób aktywacji wskazanego widżetu. **Kryterium punktu:** Lista pochodzi z widżetu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zweryfikuj je wobec skilla, bez wchodzenia w Enhanced Input ani GAS. **Kryterium punktu:** Każde odstępstwo dotyczy CommonUI w tym widżecie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI COMMONUI` albo brak, bez edycji. **Kryterium punktu:** Widżet zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ue-umg-specialist-03 — Sprawdzenie wiązania MVVM jednego widżetu UMG

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-ui-mvvm` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący widżet UMG wiązany przez wtyczkę ModelViewViewModel, wskazany w zadaniu, oraz istniejący widok-model jeśli jest.
- **Miejsce:** Wskazany w zadaniu istniejący widżet UMG albo istniejąca klasa widoku-modelu.
- **Kontekst:** Nie używać do interfejsu wyłącznie Slate ani do narzędzi MVVMTools, które skill oznacza jako wyłącznie 5.8.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany widżet i oficjalna wtyczka ModelViewViewModel. Jeśli zadanie wymaga MVVMTools, oznacz to jako TYLKO 5.8.4 i zatrzymaj się na pinie 5.7.4. Poza zakresem: nowy widok-model, cały HUD, interfejs wyłącznie Slate.
- **Kryterium:** Raport kończy się linią `CCGS_UI MVVM` albo listą brakujących wiązań. MVVMTools nie są używane na 5.7.4.
- **Duże zadanie:**
  1. Spisz istniejące wiązania widżetu z widokiem-modelem. **Kryterium punktu:** Lista pochodzi z assetu albo klasy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec skilla. Oznacz MVVMTools jako TYLKO 5.8.4, jeśli w ogóle się pojawiają. **Kryterium punktu:** Brak typów spoza oficjalnej wtyczki i skilla.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI MVVM` albo braki, bez edycji widżetu. **Kryterium punktu:** Widżet i widok-model zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ue-umg-specialist-04 — Kontrola invalidacji jednego widżetu

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-ui-widget-invalidation` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący widżet z `InvalidationBox`, `RetainerBox` albo ze zmianą częstotliwości ticku, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący widżet UMG.
- **Kontekst:** Budżety milisekund należą do skilla wydajności, nie do tego promptu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany widżet: `InvalidationBox`, `RetainerBox` albo częstotliwość ticku. Poza zakresem: nowy budżet ms, cały HUD, nowe pudełka invalidacji bez potwierdzenia.
- **Kryterium:** Notatka kończy się linią `CCGS_UI INVALIDATION` albo stwierdzeniem, że wskazany mechanizm nie jest użyty. Widżet nie jest przebudowywany.
- **Duże zadanie:**
  1. Ustal, czy wskazany widżet ma `InvalidationBox`, `RetainerBox` albo zmieniony tick. **Kryterium punktu:** Stan pochodzi z widżetu. Brak mechanizmu jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń kompletność tego ustawienia wobec skilla, bez wpisywania budżetu ms. **Kryterium punktu:** Nie pojawia się wymyślony `stat UMG` ani nowy budżet.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI INVALIDATION` albo brak, bez edycji. **Kryterium punktu:** Widżet zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-ue-umg-specialist-05 — Sprawdzenie kotwic i bezpiecznego obszaru jednego HUD-u

- **Agent:** `ue-umg-specialist`
- **Skill:** `disc-game-ui-ux` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący HUD albo jedna istniejąca plansza menu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący HUD albo plansza.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana plansza: kotwice, kontenery, skalowanie, bezpieczny obszar, fokus pada. Poza zakresem: nowy styl, dostępność całego produktu, implementacja C++. Skill jest niezależny od silnika; pinem pozostają 5.7.4 i 5.8.4.
- **Kryterium:** Raport oznacza każde z tych minimów jako spełnione, nieudokumentowane albo sprzeczne, z miejscem w planszy. Plansza nie jest edytowana.
- **Duże zadanie:**
  1. Spisz kotwice, skalę, bezpieczny obszar i fokus z wskazanej planszy. **Kryterium punktu:** Lista pochodzi z planszy albo ze specyfikacji.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec minimów skilla. **Kryterium punktu:** Każde minimum ma stan i źródło albo brak źródła.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz tabelę stanów, bez zmiany widżetu. **Kryterium punktu:** Asset zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

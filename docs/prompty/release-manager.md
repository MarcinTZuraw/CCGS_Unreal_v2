---
licence: wlasny_PP
agent: release-manager
zrodlo: wlasny_PP
---

# Prompty agenta `release-manager`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-release-manager-01 — Przegląd listy przed wydaniem jednego kandydata

- **Agent:** `release-manager`
- **Skill:** `release-checklist` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca lista przed wydaniem oraz wskazany istniejący kandydat wydania, plus istniejące dowody budowy, certyfikacji albo metadanych sklepu, jeśli są.
- **Miejsce:** Wskazany w zadaniu istniejący plik listy, na przykład `docs/RELEASE-READINESS.md`, jeśli to on został wskazany.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oznacz
- **Zakres:** Tylko wskazany kandydat i istniejąca lista: weryfikacja budowy, wymagania certyfikacji, metadane sklepu, gotowość startu, o ile punkty są na liście. Poza zakresem: samo pakowanie, publikacja, nowa platforma.
- **Kryterium:** Każdy punkt listy ma stan spełniony / nieudokumentowany / nie dotyczy, ze źródłem. Lista nie jest zmieniana bez potwierdzenia.
- **Duże zadanie:**
  1. Wypisz punkty listy dotyczące wskazanego kandydata. **Kryterium punktu:** Wypis pochodzi z listy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz stan każdego punktu na podstawie istniejących dowodów. **Kryterium punktu:** Brak dowodu daje „nieudokumentowany”.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz oznaczenia do przeglądu, bez zmiany listy i bez publikacji. **Kryterium punktu:** Plik listy zostaje nietknięty. Żaden sklep nie zostaje użyty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-release-manager-02 — Sporządzenie changelogu jednego wydania z istniejących źródeł

- **Agent:** `release-manager`
- **Skill:** `changelog` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące commity, historie sprintu albo wpisy błędów wskazane dla jednego wydania albo kamienia milowego.
- **Miejsce:** Wskazany w zadaniu istniejący zapis źródeł changelogu.
- **Kontekst:** Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazane wydanie. Wersja wewnętrzna i, jeśli zadanie tego żąda, szkic dla gracza z tego samego źródła. Poza zakresem: publikacja, noty sklepu, zmiany spoza źródła.
- **Kryterium:** Changelog zawiera wyłącznie pozycje z wejścia. Szkic czeka na potwierdzenie przed zapisem do pliku wydania.
- **Duże zadanie:**
  1. Zbierz pozycje wskazanego wydania z istniejących źródeł. **Kryterium punktu:** Zbiór jest zamknięty na wejściu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Spisz changelog wewnętrzny, a na żądanie także szkic dla gracza, bez nowych faktów. **Kryterium punktu:** Każda pozycja ma źródło.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do przeglądu, bez publikacji i bez nadpisania pliku bez potwierdzenia. **Kryterium punktu:** Istniejące pliki wydania zostają nietknięte do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-release-manager-03 — Przygotowanie noty dla gracza z changelogu wydania

- **Agent:** `release-manager`
- **Skill:** `patch-notes` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący changelog wewnętrzny jednego wydania, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący changelog.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przełóż
- **Zakres:** Tylko wskazane wydanie, język gracza, fakty z changelogu. Poza zakresem: marketing bez źródła, kryzys, publikacja.
- **Kryterium:** Każdy punkt noty ma odpowiednik w changelogu. Nota nie jest publikowana w tym przebiegu.
- **Duże zadanie:**
  1. Wypisz fakty z changelogu wskazanego wydania. **Kryterium punktu:** Lista pochodzi z changelogu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przełóż je na język gracza, bez dopisywania korzyści. **Kryterium punktu:** Każde zdanie wraca do wpisu źródłowego.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do przeglądu, bez publikacji. **Kryterium punktu:** Żaden kanał zewnętrzny nie zostaje użyty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-release-manager-04 — Sprawdzenie istniejącego przebiegu budowy, cooka albo pakietu

- **Agent:** `release-manager`
- **Skill:** `ue-build-package` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący zapis jednego przebiegu budowy, cooka albo pakowania (log, komenda, raport) dla wskazanego pinu 5.7.4 albo 5.8.4, oraz informacja o zgodzie na skrypt.
- **Miejsce:** Wskazany w zadaniu istniejący log albo zapis komendy UBT / UAT.
- **Kontekst:** Brak zgody na skrypt zostaje brakiem zgody. Kompilacja czeka na wybór linii silnika i na zgodę na skrypt.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko wskazany przebieg: budowa, Live Coding, cook albo pakiet z linii poleceń opisanych w skillu (UBT, UAT BuildCookRun, pak/IoStore, przyrostowy cook z Zen). Poza zakresem: nowy przebieg bez zgody, publikacja, nowa platforma.
- **Kryterium:** Werdykt potwierdza wynik istniejącego przebiegu albo stwierdza, że przebiegu nie wolno uruchomić bez zgody albo bez wybranej linii silnika. Żadna nowa komenda nie startuje sama.
- **Duże zadanie:**
  1. Odczytaj log albo zapis komendy i ustal pin silnika oraz typ przebiegu. **Kryterium punktu:** Pin jest 5.7.4 albo 5.8.4, albo werdykt to brak wyboru linii.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zweryfikuj wynik wobec skilla, bez uruchamiania nowej budowy, jeśli nie ma zgody. **Kryterium punktu:** Brak zgody zatrzymuje skrypt. Wynik nie jest zgadywany.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz werdykt i ewentualne błędy z logu, bez poprawiania projektu. **Kryterium punktu:** Projekt i potoki zostają nietknięte w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-release-manager-05 — Sprawdzenie ustawień jednej platformy docelowej

- **Agent:** `release-manager`
- **Skill:** `ue-platform-targets` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazana istniejąca platforma albo istniejący profil urządzenia oraz istniejące ustawienia projektu albo zapis SDK, jeśli są.
- **Miejsce:** Wskazany w zadaniu istniejący plik profilu urządzenia, ustawień platformy albo notatki o SDK.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana platforma: profile urządzeń, przedziały pamięci, AutoSDK i `UE_SDKS_ROOT`, o ile są w skillu i w wejściu. Cele Windows ARM64/ARM64EC są oznaczone jako TYLKO 5.8.4 i wchodzą wyłącznie gdy zadanie wskazuje 5.8.4. Poza zakresem: nowa platforma bez zapisu, pakowanie, wymyślanie przewodników spoza skilla.
- **Kryterium:** Raport potwierdza istniejące ustawienia wskazanej platformy albo oznacza braki. Żadna platforma nie zostaje dodana. ARM64 jest opisany tylko przy pinie 5.8.4.
- **Duże zadanie:**
  1. Spisz istniejące ustawienia wskazanej platformy i pin silnika. **Kryterium punktu:** Źródłem jest plik. Brak zapisu jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec skilla. Jeśli pojawia się ARM64, oznacz to jako TYLKO 5.8.4. **Kryterium punktu:** Nie pojawiają się platformy spoza skilla i wejścia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez zmiany ustawień projektu. **Kryterium punktu:** Ustawienia zostają nietknięte do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

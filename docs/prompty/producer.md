---
licence: wlasny_PP
agent: producer
zrodlo: wlasny_PP
---

# Prompty agenta `producer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-producer-01 — Ułożenie planu sprintu z istniejącego kamienia milowego

- **Agent:** `producer`
- **Skill:** `sprint-plan` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący kamień milowy, istniejący spis ukończonej pracy oraz istniejący zapis pojemności, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plan kamienia milowego albo istniejący backlog sprintu.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ułóż
- **Zakres:** Tylko jeden wskazany sprint na podstawie istniejących danych. Poza zakresem: zmiana kamienia milowego, nowy zakres produktu, implementacja.
- **Kryterium:** Szkic planu sprintu zawiera wyłącznie pozycje z wejścia i nie przekracza zapisanej pojemności, albo jawnie oznacza przekroczenie. Plan nie jest zapisywany bez potwierdzenia.
- **Duże zadanie:**
  1. Spisz niedokończone pozycje kamienia milowego i zapisaną pojemność. **Kryterium punktu:** Źródłem są istniejące pliki. Brak pojemności jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ułóż propozycję sprintu, która nie dodaje pracy spoza wejścia. **Kryterium punktu:** Każda pozycja ma źródło. Przekroczenie pojemności jest oznaczone, nie ukryte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do potwierdzenia, bez nadpisania planu. **Kryterium punktu:** Istniejący plan zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-producer-02 — Wskazanie rozrostu zakresu we wskazanym wycinku

- **Agent:** `producer`
- **Skill:** `scope-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący pierwotny plan wycinka oraz istniejący spis bieżącego zakresu, wskazane w zadaniu.
- **Miejsce:** Wskazane w zadaniu istniejące pliki planu i zakresu.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wskaż
- **Zakres:** Tylko wskazany wycinek planu. Poza zakresem: cięcie pracy, cały produkt, nowy kamień milowy.
- **Kryterium:** Raport pokazuje dodatki, braki i pozycje stałe, ze źródłem. Żadna pozycja nie zostaje usunięta.
- **Duże zadanie:**
  1. Spisz zakres pierwotny i bieżący we wskazanym wycinku. **Kryterium punktu:** Obie listy mają źródło.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wskaż rozrost albo ubytek. **Kryterium punktu:** Każda różnica cytuje oba źródła albo jawną nieobecność.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zaproponuj pytania do decyzji, bez cięcia zakresu. **Kryterium punktu:** Plany zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-producer-03 — Oszacowanie wysiłku jednego wskazanego zadania

- **Agent:** `producer`
- **Skill:** `estimate` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedno istniejące zadanie, historia albo karta, wskazane w zadaniu, plus istniejące dane o zależności, prędkości albo ryzyku, jeśli są.
- **Miejsce:** Wskazana w zadaniu istniejąca karta albo historia.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oszacuj
- **Zakres:** Tylko wskazane zadanie. Poza zakresem: cały sprint, zmiana zakresu zadania, implementacja.
- **Kryterium:** Szacunek ma wartość, poziom pewności i źródła (złożoność, zależności, prędkość, ryzyko) wyłącznie z wejścia. Brak danych obniża pewność, nie jest zastępowany domysłem.
- **Duże zadanie:**
  1. Wypisz z karty zakres, zależności i znane ryzyka. **Kryterium punktu:** Lista pochodzi z karty. Brak pola jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oszacuj wysiłek z poziomem pewności, według skilla. **Kryterium punktu:** Każdy składnik szacunku ma źródło albo obniża pewność.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szacunek do przeglądu, bez zmiany karty bez potwierdzenia. **Kryterium punktu:** Karta zostaje nietknięta do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-producer-04 — Przegląd postępu jednego kamienia milowego

- **Agent:** `producer`
- **Skill:** `milestone-review` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednego kamienia milowego oraz istniejący spis postępu albo metryk, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący dokument kamienia milowego.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany kamień milowy: kompletność, jakość o ile jest zmierzona, ryzyko, rekomendacja go / no-go. Poza zakresem: inne kamienie, zmiana wizji, implementacja.
- **Kryterium:** Werdykt go / no-go / brak danych opiera się na istniejących celach i spisie postępu. Brak metryki nie jest zastępowany odczuciem.
- **Duże zadanie:**
  1. Spisz cele kamienia milowego i istniejący postęp. **Kryterium punktu:** Każdy cel ma źródło w dokumencie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń kompletność i zapisane ryzyka. **Kryterium punktu:** Każda ocena wskazuje dowód albo brak dowodu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Wystaw rekomendację i przekaż do potwierdzenia, bez zmiany celów. **Kryterium punktu:** Dokument kamienia zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-producer-05 — Sprawdzenie gotowości przejścia jednej fazy

- **Agent:** `producer`
- **Skill:** `gate-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazana istniejąca faza (koncepcja, preprodukcja, produkcja albo wydanie) oraz istniejące artefakty albo lista wymaganych artefaktów.
- **Miejsce:** Wskazany w zadaniu istniejący spis artefaktów albo istniejący dokument fazy.
- **Kontekst:** Zmiana czeka na potwierdzenie. Krok przeglądu jest przed zapisem, nie po nim.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko wskazane przejście fazy. Werdykt skilla: PASS / CONCERNS / NOT ASSESSED / FAIL. Poza zakresem: inne fazy, implementacja, zmiana pinu silnika.
- **Kryterium:** Werdykt jest jednym z czterech stanów skilla, z listą blokerów i brakujących artefaktów. Faza nie zostaje przesunięta w tym przebiegu.
- **Duże zadanie:**
  1. Spisz wymagane artefakty przejścia i te, które już są. **Kryterium punktu:** Każdy artefakt ma ścieżkę względną albo stan „brak”.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zweryfikuj blokerów wyłącznie na tej liście. **Kryterium punktu:** Blokery wskazują brakujące albo wadliwe artefakty z wejścia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Wystaw werdykt i zatrzymaj się przed zmianą fazy. **Kryterium punktu:** Stan fazy w dokumentach zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

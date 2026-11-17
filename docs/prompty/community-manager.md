---
licence: wlasny_PP
agent: community-manager
zrodlo: wlasny_PP
---

# Prompty agenta `community-manager`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-community-manager-01 — Napiszanie noty poprawki dla wskazanego wydania

- **Agent:** `community-manager`
- **Skill:** `patch-notes` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący changelog wewnętrzny albo historia git wskazana w zadaniu oraz nazwa istniejącego wydania albo kamienia milowego.
- **Miejsce:** Wskazany w zadaniu istniejący changelog albo `production/team/community-manager/notes.md`.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazane wydanie. Tekst ma być skierowany do gracza i tłumaczyć język deweloperski. Poza zakresem: nowe funkcje spoza changelogu, kryzys, cały plan komunikacji, wymyślanie zmian, których nie ma w wejściu.
- **Kryterium:** Szkic noty zawiera wyłącznie zmiany obecne w wejściu, w języku gracza. Każdy punkt ma źródło w changelogu albo w historii. Szkic czeka na potwierdzenie przed publikacją.
- **Duże zadanie:**
  1. Wypisz zmiany wskazanego wydania z istniejącego changelogu albo historii. **Kryterium punktu:** Lista nie zawiera pozycji spoza wejścia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przełóż te zmiany na język gracza, bez dopisywania korzyści, których nie ma w źródle. **Kryterium punktu:** Każde zdanie daje się cofnąć do konkretnego wpisu źródłowego.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do przeglądu. Nie publikuj i nie wysyłaj wiadomości. **Kryterium punktu:** Żaden kanał zewnętrzny nie zostaje użyty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-community-manager-02 — Ułożenie przekazania zespołu live-ops dla jednego wydarzenia

- **Agent:** `community-manager`
- **Skill:** `team-live-ops` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednego sezonu albo jednego wydarzenia na żywo, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis wydarzenia albo `docs/TASK-CARD.md` jako wzór karty, wynik w `production/team/community-manager/notes.md`.
- **Kontekst:** Każde przekazanie zadania jest kartą zadania. Brakujące pole albo złamana reguła odrzuca kartę.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ułóż
- **Zakres:** Tylko komunikacja społeczności dla wskazanego wydarzenia: kto pisze notę, kto zbiera opinię graczy, co jest poza zakresem. Poza zakresem: balans ekonomii, implementacja eventów, cały kalendarz sezonów.
- **Kryterium:** Szkic karty ma jedno wejście, jedno wyjście, jedno kryterium gotowości i jawny zakres komunikacji. Karta nie jest zapisywana bez potwierdzenia i bez zgody na skrypt.
- **Duże zadanie:**
  1. Odczytaj istniejący opis wydarzenia i wypisz fakty, które wolno komunikować. **Kryterium punktu:** Lista pochodzi z opisu. Nic nie zostaje zapowiedziane ponad źródło.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ułóż szkic karty przekazania: kto, cel, wejście, wyjście, gotowe gdy, poza zakresem. **Kryterium punktu:** Pola odpowiadają wzorowi karty zadania. Brak folderów i masek w ścieżkach.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zatrzymaj się przed zapisem karty. Szkic czeka na potwierdzenie. **Kryterium punktu:** Żadna karta w `production/handoffs/` nie zostaje utworzona w tym przebiegu bez zgody.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-community-manager-03 — Przygotowanie wersji changelogu dla gracza

- **Agent:** `community-manager`
- **Skill:** `changelog` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące commity, historie sprintu albo wewnętrzny changelog wskazane w zadaniu, ograniczone do jednego wydania.
- **Miejsce:** Wskazany w zadaniu istniejący zapis zmian.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oddziel
- **Zakres:** Tylko wskazane wydanie. Celem jest oddzielenie wersji wewnętrznej od wersji dla gracza na podstawie tego samego źródła. Poza zakresem: publikacja, noty sklepu, zmiany spoza źródła.
- **Kryterium:** Powstają dwa szkice z tego samego źródła: wewnętrzny i dla gracza. Każda pozycja wersji dla gracza ma odpowiednik we wewnętrznym. Nic nie zostaje dodane.
- **Duże zadanie:**
  1. Zbierz pozycje wskazanego wydania z istniejącego źródła. **Kryterium punktu:** Zbiór jest zamknięty na wejściu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oddziel sformułowania wewnętrzne od sformułowań dla gracza, bez zmiany faktów. **Kryterium punktu:** Obie listy mają tę samą liczbę faktów albo jawną decyzję, że pozycja zostaje tylko wewnętrzna, z powodem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż oba szkice do przeglądu. Nie nadpisuj istniejącego changelogu bez potwierdzenia. **Kryterium punktu:** Plik źródłowy zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-community-manager-04 — Trasowanie opinii z istniejących notatek na community, błąd albo projekt

- **Agent:** `community-manager`
- **Skill:** `ue-designops-feedback-triage` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące notatki z opinii graczy, skrzynki albo jednego playtestu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik notatek z opiniami.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wydziel
- **Zakres:** Tylko wskazane notatki. Każda pozycja dostaje dokładnie jedną trasę: `community`, `bug` albo `design`, z cytatem. Poza zakresem: nowy playtest, otwieranie zgłoszeń, odpowiedź do gracza, szablon `playtest-report`, tablica `bug-triage`, moderacja naruszeń regulaminu.
- **Kryterium:** Raport kończy się linią `CCGS_DESIGNOPS FEEDBACK` albo jawnym brakiem danych. Każda pozycja ma cytat i jedną trasę. Żaden temat nie powstaje bez cytatu. Żaden ticket nie zostaje otwarty.
- **Duże zadanie:**
  1. Wydziel z notatek już zapisane wypowiedzi albo obserwacje, z miejscem w pliku. **Kryterium punktu:** Każda pozycja ma cytat i miejsce w źródle. Nic nie zostaje dopisane.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przypisz każdej pozycji dokładnie jedną trasę (`community`, `bug` albo `design`) i krótki powód z cytatu. **Kryterium punktu:** Trasa jest jedną z trzech. Naruszenia regulaminu są tylko oznaczone do moderacji, nie rozstrzygane tutaj.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_DESIGNOPS FEEDBACK` do przeglądu. Nie otwieraj zgłoszeń i nie odpowiadaj graczom. **Kryterium punktu:** Brak wiadomości wychodzących i brak nowych ticketów.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
## P-community-manager-05 — Sprawdzenie punktów społeczności i marketingu na liście startu

- **Agent:** `community-manager`
- **Skill:** `launch-checklist` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca lista startu albo istniejący dokument gotowości wydania, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik listy startu, na przykład `docs/RELEASE-READINESS.md`, jeśli to on został wskazany.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oznacz
- **Zakres:** Tylko punkty listy dotyczące społeczności, marketingu i komunikacji. Poza zakresem: certyfikacja, budowa, sklep poza tymi punktami, cały start.
- **Kryterium:** Każdy punkt z tego wycinka ma stan: spełniony / nieudokumentowany / nie dotyczy, ze źródłem w istniejącym pliku. Żaden punkt spoza wycinka nie jest oceniany.
- **Duże zadanie:**
  1. Wytnij z listy tylko punkty społeczności, marketingu i komunikacji. **Kryterium punktu:** Wycinek jest jawny. Pozostałe punkty są poza zakresem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz stan każdego punktu wycinka na podstawie istniejących dowodów. **Kryterium punktu:** Brak dowodu daje „nieudokumentowany”, nie „spełniony”.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wycinek z oznaczeniami do przeglądu, bez zmiany listy startu. **Kryterium punktu:** Plik listy zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

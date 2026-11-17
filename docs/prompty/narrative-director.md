---
licence: wlasny_PP
agent: narrative-director
zrodlo: wlasny_PP
---

# Prompty agenta `narrative-director`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-narrative-director-01 — Straż wiedzy dla jednego istniejącego zapisu

- **Agent:** `narrative-director`
- **Skill:** `lore-guard` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący plik pod `design/narrative/` albo wskazany istniejący zapis fabuły, dialogu albo wiedzy, na przykład zatwierdzony plik kanonu w `design/narrative/`, jeśli to on został wskazany.
- **Miejsce:** Wskazany w zadaniu istniejący plik narracyjny.
- **Kontekst:** Zdanie bez źródła nie jest wiedzą. Prompt nie dopisuje sektorów, tekstu ani zasobów gry, której nie ma w tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany plik: czy każde twierdzenie ma źródło. Poza zakresem: dopisywanie fabuły, nowe postacie, nowe lokacje, cały kanon.
- **Kryterium:** Raport oznacza każde twierdzenie jako ze źródłem albo bez źródła. Żadne nowe zdanie wiedzy nie zostaje dodane.
- **Duże zadanie:**
  1. Wypisz twierdzenia ze wskazanego pliku. **Kryterium punktu:** Lista pochodzi z pliku. Nic nie zostaje dopisane.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź, czy każde ma źródło zgodnie ze skillem. **Kryterium punktu:** Twierdzenie bez źródła jest oznaczone, nie poprawiane nową treścią.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport strażnika, bez edycji kanonu. **Kryterium punktu:** Plik narracyjny zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-narrative-director-02 — Porównanie dwóch dokumentów pod kątem sprzeczności opowieści

- **Agent:** `narrative-director`
- **Skill:** `consistency-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Dwa istniejące dokumenty (GDD, kanon, rejestr albo zapis postaci), wskazane w zadaniu, oraz rejestr encji jeśli jest potrzebny.
- **Miejsce:** Dwa wskazane w zadaniu istniejące pliki.
- **Kontekst:** Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko te dwa dokumenty: sprzeczne imiona, fakty i liczby dotyczące opowieści. Poza zakresem: nowa fabuła, cały zestaw dokumentów, mechanika poza faktami z plików.
- **Kryterium:** Raport cytuje sprzeczne pary albo stwierdza brak sprzeczności. Pliki nie są poprawiane w tym przebiegu.
- **Duże zadanie:**
  1. Wypisz z obu plików fakty o postaciach, miejscach i zdarzeniach. **Kryterium punktu:** Każdy fakt ma miejsce w pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj pary i oznacz sprzeczność albo zgodność. **Kryterium punktu:** Sprzeczność wymaga dwóch cytatów.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji dokumentów i bez dopisywania wiedzy. **Kryterium punktu:** Oba pliki zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-narrative-director-03 — Ocena architektury jednego istniejącego drzewa dialogu

- **Agent:** `narrative-director`
- **Skill:** `disc-dialogue-systems` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący graf dialogu, plik Ink, Yarn albo JSON, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik dialogu.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany graf: kwestie, wybory, warunki, zmienne, identyfikatory lokalizacji już obecne. Poza zakresem: pisanie nowych aktów, cały system dialogów, wymyślanie silnika, nowe zakończenia bez źródła.
- **Kryterium:** Ocena dotyczy struktury istniejącego grafu (ślepe gałęzie, brakujące identyfikatory, warunki bez zmiennej). Żadna nowa kwestia nie zostaje dopisana. Skill jest niezależny od silnika; pinem pozostają 5.7.4 i 5.8.4.
- **Duże zadanie:**
  1. Spisz węzły, wybory i identyfikatory ze wskazanego grafu. **Kryterium punktu:** Lista pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń ślepe gałęzie, brakujące warunki i brakujące identyfikatory lokalizacji. **Kryterium punktu:** Każdy zarzut wskazuje węzeł w pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz ocenę, bez edycji dialogu. **Kryterium punktu:** Plik dialogu zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-narrative-director-04 — Ułożenie koordynacji zespołu narracji dla jednej sceny

- **Agent:** `narrative-director`
- **Skill:** `team-narrative` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednej sceny, jednego aktu albo jednego poziomu sterowanego opowieścią, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis sceny.
- **Kontekst:** Każde przekazanie zadania jest kartą zadania.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ułóż
- **Zakres:** Tylko wskazana scena: podział między reżyserią narracji, pisarzem, budowniczym świata i projektantem poziomu. Poza zakresem: napisanie sceny, nowa fabuła, cały akt.
- **Kryterium:** Szkic kart i podziału ról cytuje wyłącznie fakty z opisu sceny. Karty nie są zapisywane bez potwierdzenia.
- **Duże zadanie:**
  1. Wypisz z opisu cele sceny i już nazwane dostawy (tekst, wiedza, przestrzeń). **Kryterium punktu:** Lista pochodzi z opisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ułóż podział ról i zakres każdej karty, z jawnym poza zakresem. **Kryterium punktu:** Żadna rola nie dostaje pracy spoza opisu sceny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż szkic do potwierdzenia, bez zapisu kart i bez dopisywania fabuły. **Kryterium punktu:** Żadna karta nie zostaje utworzona bez zgody. Żadna wiedza nie zostaje dodana.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-narrative-director-05 — Sprawdzenie struktury jednej sekwencji fabularnej

- **Agent:** `narrative-director`
- **Skill:** `ue-cine-sequencer-authoring` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca sekwencja fabularna (Level Sequence) wskazana w zadaniu.
- **Miejsce:** Wskazana w zadaniu istniejąca sekwencja.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana sekwencja: tory ujęć, podsekwencje, tory ujęć (take tracks) opisane w skillu. Poza zakresem: narzędzia walidatora i Ease z `ue-sequencer-anim-tools`, nowy montaż, dopisywanie dialogu, cały film.
- **Kryterium:** Raport opisuje istniejącą strukturę i kończy się linią `CCGS_CINE SEQ` albo jawnym brakiem danych. Sekwencja nie jest przepisywana.
- **Duże zadanie:**
  1. Spisz tory ujęć, podsekwencje i tory ujęć już obecne we wskazanej sekwencji. **Kryterium punktu:** Lista pochodzi z sekwencji.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź kompletność struktury wobec skilla, bez dodawania ujęć. **Kryterium punktu:** Luki wskazują istniejące tory albo ich brak.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_CINE SEQ` albo brak danych, bez edycji. **Kryterium punktu:** Sekwencja zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

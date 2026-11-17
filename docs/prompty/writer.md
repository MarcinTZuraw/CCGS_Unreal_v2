---
licence: wlasny_PP
agent: writer
zrodlo: wlasny_PP
---

# Prompty agenta `writer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-writer-01 — Straż wiedzy dla jednego istniejącego tekstu dla gracza

- **Agent:** `writer`
- **Skill:** `lore-guard` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący dialog, wpis wiedzy, opis przedmiotu albo tekst otoczenia, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik tekstu, na przykład pod `design/narrative/`.
- **Kontekst:** Zdanie bez źródła nie jest wiedzą. Prompt nie dopisuje sektorów, tekstu ani zasobów gry, której nie ma w tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany tekst: twierdzenia wymagające źródła. Poza zakresem: nowy akt, nowe postacie, tłumaczenie, cały kanon.
- **Kryterium:** Każde twierdzenie w tekście jest ze źródłem albo bez źródła. Żadna nowa kwestia nie zostaje dopisana.
- **Duże zadanie:**
  1. Wypisz twierdzenia ze wskazanego tekstu. **Kryterium punktu:** Lista pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź źródło każdego twierdzenia. **Kryterium punktu:** Brak źródła jest oznaczeniem, nie nową treścią.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji tekstu. **Kryterium punktu:** Plik zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-writer-02 — Przegląd jednej istniejącej rozmowy i jej identyfikatorów

- **Agent:** `writer`
- **Skill:** `disc-dialogue-systems` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący graf albo plik dialogu (Ink, Yarn, JSON albo inny już używany format z wejścia).
- **Miejsce:** Wskazany w zadaniu istniejący plik dialogu.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przejrzyj
- **Zakres:** Tylko wskazana rozmowa: kwestie, wybory, warunki i identyfikatory lokalizacji już obecne. Poza zakresem: nowy akt, nowy system dialogów, dopisywanie zakończeń. Skill jest niezależny od silnika; pinem pozostają 5.7.4 i 5.8.4.
- **Kryterium:** Raport wskazuje brakujące identyfikatory, ślepe wybory i kwestie bez źródła, jeśli wiedza tego wymaga. Żadna nowa kwestia nie zostaje wpisana.
- **Duże zadanie:**
  1. Spisz kwestie, wybory i identyfikatory wskazanej rozmowy. **Kryterium punktu:** Lista pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przejrzyj kompletność identyfikatorów i spójność wyborów. **Kryterium punktu:** Każda luka wskazuje węzeł w pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji dialogu. **Kryterium punktu:** Plik dialogu zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-writer-03 — Spisanie opisów z jednej tabeli stringów albo widżetu

- **Agent:** `writer`
- **Skill:** `ue-ui-string-tables` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca tabela `UStringTable`, istniejący zestaw `FText` albo istniejący widżet z opisami przedmiotów, zdolności albo interfejsu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący asset tabeli albo widżet.
- **Kontekst:** Skill nie służy do uruchamiania GatherText ani do wymyślania tłumaczeń.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazany zestaw opisów dla gracza. Poza zakresem: tłumaczenia, nowy przedmiot, cały słownik, commandlet zbierania.
- **Kryterium:** Spis pokazuje klucze i teksty już obecne oraz twarde napisy, jeśli są. Żaden nowy opis nie zostaje dopisany jako fakt. Linia `CCGS_UI STRINGS` albo lista twardych napisów kończy pracę.
- **Duże zadanie:**
  1. Spisz klucze i teksty ze wskazanej tabeli albo widżetu. **Kryterium punktu:** Lista pochodzi z assetu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz twarde napisy i brakujące klucze, bez pisania nowych haseł. **Kryterium punktu:** Brak klucza jest luką, nie nowym tekstem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI STRINGS` albo spis, bez edycji. **Kryterium punktu:** Tabela i widżet zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-writer-04 — Wydzielenie tekstów pisarza do zamrożenia stringów

- **Agent:** `writer`
- **Skill:** `localize` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazany istniejący zestaw tekstów dla gracza (dialog, opisy, teksty otoczenia) oraz, jeśli jest, istniejący zapis zamrożenia stringów.
- **Miejsce:** Wskazany w zadaniu istniejący plik tekstów albo zapis zamrożenia.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wydziel
- **Zakres:** Tylko wskazany zestaw tekstów: które już nadają się do zamrożenia, które są twarde, które zmieniają się jeszcze w redakcji. Poza zakresem: tłumaczenie, VO, cały projekt, nowe kwestie.
- **Kryterium:** Lista dzieli teksty na gotowe do zamrożenia, jeszcze otwarte i twarde. Żaden tekst nie zostaje przetłumaczony ani dopisany.
- **Duże zadanie:**
  1. Wydziel ze wskazanego zestawu teksty dla gracza i ich miejsca. **Kryterium punktu:** Każdy tekst ma ścieżkę względną i miejsce w pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz stan wobec zamrożenia, jeśli zapis zamrożenia istnieje; w przeciwnym razie oznacz brak zapisu. **Kryterium punktu:** Brak zapisu nie jest zastępowany nową datą zamrożenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz listę do przeglądu, bez edycji tekstów i bez nowych locale. **Kryterium punktu:** Pliki źródłowe zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-writer-05 — Spisanie kwestii z osi jednej sekwencji dialogowej

- **Agent:** `writer`
- **Skill:** `ue-cine-dialogue-subtitles` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca sekwencja z torem tekstu albo audio dialogu, wskazana w zadaniu.
- **Miejsce:** Wskazana w zadaniu istniejąca sekwencja.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Prompt nie dopisuje kwestii.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazana sekwencja: istniejące `UMovieSceneTextTrack` / `UMovieSceneTextSection` i `UMovieSceneAudioSection`. Poza zakresem: nowy dialog, tłumaczenia, cały film, typy spoza skilla.
- **Kryterium:** Spis kwestii i timingów pochodzi z osi. Linia `CCGS_CINE DIAL` albo jawny brak danych kończy pracę. Żadna kwestia nie zostaje dopisana na oś.
- **Duże zadanie:**
  1. Spisz istniejące sekcje tekstu i audio z osi wskazanej sekwencji. **Kryterium punktu:** Lista pochodzi z sekwencji.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz kwestie bez tekstu, bez timingu albo bez źródła, jeśli tekst twierdzi fakt ze świata. **Kryterium punktu:** Luka wskazuje sekcję na osi, nie nową kwestię.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_CINE DIAL` albo brak danych, bez edycji sekwencji. **Kryterium punktu:** Sekwencja zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

---
licence: wlasny_PP
agent: localization-lead
zrodlo: wlasny_PP
---

# Prompty agenta `localization-lead`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-localization-lead-01 — Wydzielenie twardo zapisanych tekstów i stanu zamrożenia

- **Agent:** `localization-lead`
- **Skill:** `localize` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazany istniejący zestaw plików albo jeden istniejący ekran z tekstem dla gracza oraz, jeśli jest, istniejący zapis zamrożenia stringów.
- **Miejsce:** Wskazany w zadaniu istniejący plik źródłowy, tabelę stringów albo zapis zamrożenia.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wydziel
- **Zakres:** Tylko wskazany wycinek: twarde napisy, istniejące tabele, stan zamrożenia. Poza zakresem: tłumaczenie na nowe locale, nagrywanie VO, cały projekt, wymyślanie tłumaczeń.
- **Kryterium:** Raport wymienia twarde napisy z miejscem w pliku oraz stan zamrożenia (jest / nie ma / złamane). Żaden tekst nie zostaje przetłumaczony w tym przebiegu.
- **Duże zadanie:**
  1. Wydziel z wskazanego wycinka napisy zapisane na twardo i napisy już w tabelach. **Kryterium punktu:** Każdy napis ma ścieżkę względną i miejsce w pliku. Brak liter dyskowych.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź, czy zamrożenie stringów jest zapisane i czy wycinek go łamie. **Kryterium punktu:** Stan zamrożenia ma źródło albo jest „nieudokumentowany”.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji tekstów i bez nowych locale. **Kryterium punktu:** Pliki źródłowe zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-localization-lead-02 — Sprawdzenie jednego przebiegu zbierania tekstu UI

- **Agent:** `localization-lead`
- **Skill:** `ue-ui-localization-gather` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący zapis przebiegu Localization Dashboard albo GatherText, albo wskazany istniejący wycinek UI do zebrania, plus informacja, czy jest zgoda na skrypt.
- **Miejsce:** Wskazany w zadaniu istniejący raport zbierania albo `production/team/localization-lead/notes.md`.
- **Kontekst:** Brak zgody na skrypt zostaje brakiem zgody.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko jeden przebieg zbierania tekstu UI. Skill nie służy do wymyślania tłumaczeń. Poza zakresem: nowe locale, tłumaczenie, cały projekt, commandlet bez zgody.
- **Kryterium:** Notatka kończy się linią `CCGS_UI LOCGATHER` na podstawie istniejącego przebiegu albo werdyktem „przebieg niewykonany / brak zgody / brak wejścia”.
- **Duże zadanie:**
  1. Ustal, czy istnieje już wynik Localization Dashboard albo GatherText dla wskazanego wycinka. **Kryterium punktu:** Istnienie wyniku jest potwierdzone plikiem albo oznaczone jako brak.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Jeśli wynik jest, zweryfikuj, czy obejmuje wskazany wycinek UI. Jeśli go nie ma, nie uruchamiaj zbierania bez zgody. **Kryterium punktu:** Brak zgody zatrzymuje skrypt. Brak wyniku nie jest zastępowany ręcznym tłumaczeniem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI LOCGATHER` albo jawny brak. **Kryterium punktu:** Nie powstają nowe tłumaczenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-localization-lead-03 — Kontrola tekstów UI w FText i tabelach stringów

- **Agent:** `localization-lead`
- **Skill:** `ue-ui-string-tables` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazany istniejący widżet, plik C++ albo asset `UStringTable` z tekstem dla gracza.
- **Miejsce:** Wskazany w zadaniu istniejący widżet, plik źródłowy albo tabela stringów.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany wycinek: czy tekst gracza jest w `FText` albo w `UStringTable`. Poza zakresem: uruchamianie GatherText, tłumaczenia, cały UI.
- **Kryterium:** Raport kończy się linią `CCGS_UI STRINGS` albo listą twardych napisów w wskazanym wycinku. Żaden tekst nie zostaje przetłumaczony.
- **Duże zadanie:**
  1. Spisz teksty dla gracza w wskazanym wycinku i ich typ (`FText`, tabela, twardy napis). **Kryterium punktu:** Każda pozycja ma miejsce w pliku albo w assetcie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź zgodność ze skillem, bez uruchamiania commandletów. **Kryterium punktu:** Nie pojawiają się nowe klucze bez źródła w wycinku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_UI STRINGS` albo listę odstępstw do potwierdzenia. **Kryterium punktu:** Pliki nie są edytowane w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-localization-lead-04 — Sprawdzenie tekstu dialogu na osi jednego sekwensera

- **Agent:** `localization-lead`
- **Skill:** `ue-cine-dialogue-subtitles` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca sekwencja z tekstem albo ścieżką dialogu, wskazana w zadaniu.
- **Miejsce:** Wskazana w zadaniu istniejąca sekwencja (Level Sequence) albo jej istniejący zapis.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazana sekwencja: tory tekstu i audio opisane w skillu (`UMovieSceneTextTrack`, `UMovieSceneTextSection`, `UMovieSceneAudioSection`). Poza zakresem: nowe tłumaczenia, nowy dialog, cały film, wymyślanie typów spoza skilla.
- **Kryterium:** Spis kwestii i timingów pochodzi z istniejącej sekwencji. Linia `CCGS_CINE DIAL` albo jawny brak danych kończy pracę. Żadna kwestia nie zostaje dopisana.
- **Duże zadanie:**
  1. Spisz istniejące sekcje tekstu i audio na osi wskazanej sekwencji. **Kryterium punktu:** Lista pochodzi z sekwencji. Brak toru jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz, które kwestie mają timing i które są puste, wyłącznie typami ze skilla. **Kryterium punktu:** Nie pojawiają się typy spoza skilla.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_CINE DIAL` albo brak danych, bez edycji sekwencji. **Kryterium punktu:** Sekwencja zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-localization-lead-05 — Porównanie napisów dźwięku z przygotowaniem locale

- **Agent:** `localization-lead`
- **Skill:** `ue-audio-subtitles` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący zestaw napisów albo zamkniętych podpisów pod wskazanym dźwiękiem oraz, jeśli jest, istniejąca tabela locale.
- **Miejsce:** Wskazany w zadaniu istniejący asset napisów albo plik podpisów.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko wskazany zestaw napisów wobec przygotowania do locale (klucze, timing, flaga `UEngine::bSubtitlesEnabled`, jeśli jest). Poza zakresem: tłumaczenie treści, nowy dialog, cały film.
- **Kryterium:** Raport pokazuje, czy napisy są gotowe do zbierania locale (klucz, timing, brak twardego języka w assetcie), bez tworzenia tłumaczeń.
- **Duże zadanie:**
  1. Spisz istniejące podpisy, timing i ewentualne klucze. **Kryterium punktu:** Lista pochodzi z assetu albo pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj je z wymaganiami przygotowania do locale, bez tłumaczenia. **Kryterium punktu:** Każda luka dotyczy klucza, timingu albo twardego tekstu, nie nowej kwestii.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wynik, bez edycji assetu i bez nowych locale. **Kryterium punktu:** Asset zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

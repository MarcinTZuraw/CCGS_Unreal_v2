---
licence: wlasny_PP
agent: sound-designer
zrodlo: wlasny_PP
---

# Prompty agenta `sound-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-sound-designer-01 — Klasyfikacja jednego istniejącego assetu MetaSound

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-metasound-assets` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący asset MetaSound (Source, Patch albo Preset) wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący asset MetaSound.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oznacz
- **Zakres:** Tylko wskazany asset: klasyfikacja Source / Patch / Preset i dowód odtworzenia według skilla. Poza zakresem: nowe węzły C++, cały bank dźwięków, zmiana mieszanki.
- **Kryterium:** Notatka podaje typ assetu ze skilla i kończy się linią `CCGS_AUDIO META_ASSET` albo jawnym brakiem dowodu / zgody. Asset nie jest przepisywany.
- **Duże zadanie:**
  1. Odczytaj wskazany asset i oznacz, czy to Source, Patch czy Preset. **Kryterium punktu:** Typ pochodzi z assetu. Brak pewności jest zapisany, nie zgadnięty innym typem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź, czy jest istniejący dowód odtworzenia. Nie twórz nowego assetu. **Kryterium punktu:** Dowód ma źródło albo jest „brak”. Brak zgody na skrypt zatrzymuje odtwarzanie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_AUDIO META_ASSET` albo jawny brak. **Kryterium punktu:** Asset zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-sound-designer-02 — Sprawdzenie importu jednego pliku WAV do SoundWave

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-import-wav` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący plik WAV albo jeden istniejący `USoundWave` oraz istniejący zapis licencji tego zasobu, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik WAV, asset `USoundWave` albo zapis licencji.
- **Kontekst:** Zasób bez tagu licencji nie przechodzi dalej jako gotowy.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko wskazany import WAV (albo istniejący przebieg Interchange audio) do `USoundWave` oraz tag licencji i linia `CCGS_AUDIO IMPORT`. Poza zakresem: cały bank, nowe nagranie, MetaSound, wymyślanie fabryki Interchange.
- **Kryterium:** Raport potwierdza tag licencji i linię `CCGS_AUDIO IMPORT` albo oznacza ich brak. Żaden nowy dźwięk nie zostaje zaimportowany bez potwierdzenia i zgody.
- **Duże zadanie:**
  1. Ustal, czy wskazany WAV albo `USoundWave` już istnieje i czy ma tag licencji. **Kryterium punktu:** Tag ma źródło w zapisie licencji albo jest „brak”.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zweryfikuj, czy linia `CCGS_AUDIO IMPORT` już jest, albo czy import w ogóle wolno uruchomić. **Kryterium punktu:** Brak zgody albo brak licencji zatrzymuje import.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz werdykt, bez importu i bez nadpisania assetu. **Kryterium punktu:** Projekt zostaje nietknięty w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-sound-designer-03 — Sprawdzenie submiksu, przestrzenności i tłumienia jednego dźwięku

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-submix-spatial` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący dźwięk albo event oraz istniejące assety submiksu, przestrzenności albo tłumienia, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący dźwięk oraz powiązane assety tłumienia albo submiksu.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany dźwięk: routing submiksu, efekty submiksu, przestrzenność i tłumienie już podpięte. Poza zakresem: nowa szyna, cały miks, Audio Modulation, nowe API spoza skilla.
- **Kryterium:** Notatka kończy się linią `CCGS_AUDIO SUBMIX` albo listą brakujących podpięć. Żaden nowy submiks nie zostaje utworzony.
- **Duże zadanie:**
  1. Spisz istniejący routing, tłumienie i przestrzenność wskazanego dźwięku. **Kryterium punktu:** Nazwy pochodzą z assetu. Brak podpięcia jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec skilla, bez dodawania efektów. **Kryterium punktu:** Nie pojawiają się typy spoza skilla i wejścia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_AUDIO SUBMIX` albo braki, bez edycji assetu. **Kryterium punktu:** Dźwięk zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-sound-designer-04 — Kontrola limitu współbieżności jednego eventy dźwięku

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-concurrency-voices` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący asset `USoundConcurrency` albo istniejący zapis limitu współbieżności wskazanego eventy, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący asset współbieżności albo zapis limitu.
- **Kontekst:** Budżetu nie ustala się hasłem „zrób profil”.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko wskazany limit: `USoundConcurrency`, `EMaxConcurrentResolutionRule` albo oficjalne limity kanałów `FAudioDevice` wymienione w skillu. Poza zakresem: cały miks, nowe CVar, budżet klatki renderu.
- **Kryterium:** Porównanie kończy się linią `CCGS_AUDIO CONCUR` albo jawnym brakiem assetu limitu. Limit nie jest zmieniany w tym przebiegu.
- **Duże zadanie:**
  1. Spisz istniejący limit i regułę rozstrzygania ze wskazanego assetu albo zapisu. **Kryterium punktu:** Wartości pochodzą z wejścia. Brak assetu jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj je z typami i regułami skilla, bez wymyślania nowych reguł. **Kryterium punktu:** Nazwy typów pochodzą ze skilla albo z assetu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_AUDIO CONCUR` albo brak, bez edycji limitu. **Kryterium punktu:** Asset współbieżności zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-sound-designer-05 — Spisanie haków pogody do jednego zestawu dźwięków

- **Agent:** `sound-designer`
- **Skill:** `ue-weather-audio-and-gameplay-hooks` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis pogody albo istniejący właściciel stanu pogody oraz istniejące wejścia MetaSound albo warstwy atmosfery, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący zapis pogody albo istniejący MetaSound z wejściami pogody.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazany zestaw: wejścia MetaSound zasilane przez właściciela pogody (deszcz, wiatr, opóźnienie grzmotu), warstwy atmosfery już opisane. Poza zakresem: nowy system pogody, cała mapa, nowe efekty, haków gameplayowych poza tymi, które już są w wejściu.
- **Kryterium:** Spis pokazuje, które wejścia już są podpięte, a których brakuje w istniejącym zapisie. Żadne nowe wejście nie zostaje dodane.
- **Duże zadanie:**
  1. Spisz istniejące wejścia pogodowe i warstwy atmosfery z wejścia. **Kryterium punktu:** Lista pochodzi z pliku albo assetu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz brakujące podpięcia wobec skilla, bez tworzenia nowych parametrów. **Kryterium punktu:** Brak jest pytaniem, nie nowym parametrem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz spis do przeglądu, bez edycji MetaSound i bez zmiany pogody. **Kryterium punktu:** Assety zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

---
licence: wlasny_PP
agent: audio-director
zrodlo: wlasny_PP
---

# Prompty agenta `audio-director`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-audio-director-01 — Przegląd układu szyn i głośności jednej mieszanki

- **Agent:** `audio-director`
- **Skill:** `disc-audio-design` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis szyn, suwaków głośności albo mieszanki wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik kierunku dźwięku albo istniejący opis szyn.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko istniejący układ szyn i suwaków głośności w decybelach oraz, jeśli jest w pliku, ściszenie muzyki pod dialog. Poza zakresem: nowe eventy, nowe assety WAV, cały soundtrack, wymyślanie szyn FMOD albo Wwise, których nie ma w wejściu.
- **Kryterium:** Raport zestawia istniejący układ z zasadami skilla (szyny, decybele, ducking). Braki są pytaniami, nie nowymi szynami.
- **Duże zadanie:**
  1. Spisz istniejące szyny i suwaki z wskazanego pliku. **Kryterium punktu:** Lista pochodzi z pliku. Brak nowej szyny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń, czy głośność jest opisana w decybelach i czy opisano ściszenie muzyki pod dialog, o ile ten przypadek jest w zakresie zadania. **Kryterium punktu:** Każda ocena ma cytat albo oznaczenie braku zapisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz rekomendacje jako listę poprawek do potwierdzenia, bez zmiany assetów. **Kryterium punktu:** Mieszanka w projekcie zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-audio-director-02 — Diagnoza jednego problemu mieszanki w Audio Insights

- **Agent:** `audio-director`
- **Skill:** `ue-audio-insights` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Opis jednego istniejącego problemu dźwięku (na przykład za głośno, za dużo głosów, brak zdarzenia) oraz, jeśli jest, istniejący zapis sesji Audio Insights.
- **Miejsce:** Wskazany w zadaniu istniejący zapis pomiaru albo `production/team/audio-director/notes.md`.
- **Kontekst:** Koszt i zachowanie dźwięku potwierdza się pomiarem opisanym w skillu, nie zgadywaniem budżetu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko jeden wskazany problem i narzędzia Audio Insights wymienione w skillu (podgląd na żywo, pomiar głośności, przepływ sygnału, dziennik zdarzeń, wykresy). Edytor przebiegu (Waveform Editor) jest dostępny tylko na pinie 5.8.4 i tylko gdy zadanie go wskaże. Poza zakresem: ustalanie nowego budżetu klatek, cały miks, nowe MetaSoundy.
- **Kryterium:** Notatka wiąże objaw z istniejącym pomiarem albo stwierdza, że pomiaru nie wykonano, bo brak zgody na skrypt albo brak sesji. Budżet 60 klatek nie zostaje przyjęty jako budżet projektu.
- **Duże zadanie:**
  1. Zapisz objaw jednym zdaniem i wskaż, którego widoku Audio Insights skill każe użyć. **Kryterium punktu:** Widok pochodzi ze skilla. Waveform Editor jest oznaczony jako TYLKO 5.8.4, jeśli w ogóle wchodzi w grę.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zestaw objaw z istniejącym pomiarem albo oznacz brak pomiaru. **Kryterium punktu:** Nie powstaje nowy budżet. Brak pomiaru nie jest zastępowany domysłem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Podaj jeden wniosek: potwierdzony / niepotwierdzony / wymaga pomiaru po zgodzie. **Kryterium punktu:** Wniosek nie zmienia assetów i nie uruchamia edytora bez zgody.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-audio-director-03 — Kontrola struktury submiksu i współbieżności w MetaSounds

- **Agent:** `audio-director`
- **Skill:** `ue-metasounds` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis eventów audio albo istniejąca struktura źródeł, łat i presetów MetaSound wskazana w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis eventów albo istniejący asset MetaSound.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana struktura: źródło / łata / preset, tłumienie, współbieżność i submiks już opisane we wejściu. Poza zakresem: nowe węzły C++, Quartz, nowy soundtrack, zmiana wszystkich eventów.
- **Kryterium:** Raport potwierdza albo zaprzecza, że wskazana struktura zgadza się ze skilliem, z odwołaniem do istniejących nazw. Brak nowych eventów.
- **Duże zadanie:**
  1. Spisz ze wejścia istniejące źródła, łatki, presety, submiks i reguły współbieżności. **Kryterium punktu:** Nazwy pochodzą z wejścia. Brak nazwy jest brakiem danych.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj ten spis z wymaganiami skilla `ue-metasounds`. **Kryterium punktu:** Każde odstępstwo wskazuje istniejącą nazwę albo brak zapisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz werdykt i listę poprawek do potwierdzenia, bez edycji assetów. **Kryterium punktu:** Projekt dźwięku zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-audio-director-04 — Sprawdzenie kierunku napisów i audiodeskrypcji zamkniętej

- **Agent:** `audio-director`
- **Skill:** `ue-audio-subtitles` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący zapis napisów albo zamkniętych podpisów, albo istniejący asset dźwięku z timingiem, wskazany w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik napisów, asset `SoundBase` albo notatka kierunku dźwięku.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazany zestaw napisów albo podpisów: timing ze `SoundBase`, wielość podpisów na asset, stan `UEngine::bSubtitlesEnabled`, jeśli jest w wejściu. Poza zakresem: tłumaczenia na nowe locale, nowy dialog, cały film.
- **Kryterium:** Spis pokazuje, co już jest podpięte do wskazanego assetu, i czy włączanie napisów jest udokumentowane. Nic nie zostaje przetłumaczone ani dopisane jako nowa kwestia.
- **Duże zadanie:**
  1. Odczytaj wskazany asset albo plik i wypisz istniejące podpisy oraz ich timing. **Kryterium punktu:** Lista pochodzi z wejścia. Brak podpisów jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź, czy skillowe elementy (timing ze `SoundBase`, wiele podpisów, flaga włączania) są opisane. **Kryterium punktu:** Każdy element ma stan: jest / brak / nie dotyczy tego assetu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz kierunek poprawek do potwierdzenia, bez edycji assetu i bez nowych tłumaczeń. **Kryterium punktu:** Żadna kwestia nie zostaje dopisana.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-audio-director-05 — Weryfikacja budżetu głosów i czasu miksera

- **Agent:** `audio-director`
- **Skill:** `ue-audio-perf-budgets` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący zapis limitów kanałów albo budżetu audio, jeśli jest, oraz wskazane urządzenie albo profil z istniejącego dokumentu.
- **Miejsce:** Wskazany w zadaniu istniejący zapis budżetu albo `production/team/audio-director/notes.md`.
- **Kontekst:** Budżetu nie ustala się hasłem „zrób profil”. Domyślne 60 klatek nie jest budżetem projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zestaw
- **Zakres:** Tylko oficjalne limity wymienione w skillu: `FAudioDevice::GetMaxChannels`, `au.SetAudioChannelCount` oraz opcjonalnie `au.EnableRelativeRenderCostVoiceLimit`, wobec istniejącego zapisu. Poza zakresem: wymyślanie nowych CVar, budżet klatki renderu, zmiana całego miksu.
- **Kryterium:** Notatka kończy się linią `CCGS_AUDIO PERF` albo jawnym brakiem pomiaru/zgody. Użyte są tylko nazwy z skilla albo z istniejącego pliku.
- **Duże zadanie:**
  1. Wypisz oficjalne limity ze skilla i porównaj je z istniejącym zapisem budżetu, jeśli taki jest. **Kryterium punktu:** Nie pojawia się limit spoza skilla i istniejącego pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz, czy linię `CCGS_AUDIO PERF` da się wystawić bez zgody na skrypt. **Kryterium punktu:** Brak zgody daje werdykt „pomiar niewykonany”, nie domyślny budżet.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wniosek i zatrzymaj się przed zmianą `au.SetAudioChannelCount`. **Kryterium punktu:** Żaden CVar nie zostaje zmieniony w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

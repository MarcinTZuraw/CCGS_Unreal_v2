---
licence: wlasny_PP
agent: art-director
zrodlo: wlasny_PP
---

# Prompty agenta `art-director`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-art-director-01 — Spisanie albo sprawdzenie jednego rozdziału biblii wizualnej

- **Agent:** `art-director`
- **Skill:** `art-bible` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca biblia wizualna albo wskazany istniejący rozdział (paleta, kształt, materiał, światło albo styl UI).
- **Miejsce:** Wskazany w zadaniu istniejący plik biblii wizualnej; jeśli rozdziału jeszcze nie ma, wynikiem jest tylko lista braków w `production/team/art-director/notes.md`.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko jeden wskazany rozdział biblii wizualnej. Poza zakresem: produkcja assetów, nowe lokalizacje, cały styl projektu, generowanie obrazów.
- **Kryterium:** Rozdział ma spisane istniejące ustalenia albo jawną listę braków. Nic, czego nie ma w wejściu albo w `PROJECT_TRUTH.md`, nie zostaje dopisane jako fakt.
- **Duże zadanie:**
  1. Odczytaj wskazany plik i wytnij tylko wskazany rozdział. **Kryterium punktu:** Cytaty pochodzą z tego pliku. Inne rozdziały zostają poza zakresem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Spisz ustalenia tego rozdziału i miejsca, w których brakuje decyzji. **Kryterium punktu:** Każdy brak jest pytaniem, nie nową decyzją artystyczną.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż spis do przeglądu przed zapisem. Nie zmieniaj biblii bez potwierdzenia. **Kryterium punktu:** Plik biblii pozostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-art-director-02 — Audyt jednej kategorii istniejących zasobów

- **Agent:** `art-director`
- **Skill:** `asset-audit` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazana istniejąca kategoria zasobów (na przykład materiały albo tekstury) oraz istniejąca konwencja nazw albo budżet, jeśli jest w repozytorium.
- **Miejsce:** Wskazany w zadaniu istniejący spis zasobów, konwencja nazw albo katalog, który już jest.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przejrzyj
- **Zakres:** Tylko jedna wskazana kategoria zasobów. Kryteria: nazwy, budżet rozmiaru, format, licencja, osierocone odwołania. Poza zakresem: usuwanie plików, import nowych zasobów, cały Content.
- **Kryterium:** Raport wymienia zgodne, niezgodne i osierocone pozycje wyłącznie z tej kategorii, z ścieżką względną repozytorium. Brak trwałego usuwania.
- **Duże zadanie:**
  1. Ustal obowiązującą konwencję nazw i budżet z istniejącego pliku. **Kryterium punktu:** Źródłem jest istniejący plik. Brak konwencji jest zapisany, nie wymyślony.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przejrzyj wskazaną kategorię i oznacz zgodność, naruszenie, brak licencji albo osierocenie. **Kryterium punktu:** Każda pozycja ma ścieżkę względną i jeden stan. Brak liter dyskowych.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport do przeglądu. Nie przenoś i nie usuwaj plików w tym przebiegu. **Kryterium punktu:** Repozytorium zasobów zostaje nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-art-director-03 — Specyfikacja jednego typu zasobu przed wykonaniem

- **Agent:** `art-director`
- **Skill:** `asset-spec` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca biblia wizualna albo istniejący GDD oraz wskazany typ zasobu, który ma zostać wyspecyfikowany (siatka, tekstura, materiał albo animacja już nazwana w dokumencie).
- **Miejsce:** Wskazany w zadaniu istniejący zapis typu zasobu w biblii albo w GDD.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Doprecyzuj
- **Zakres:** Tylko jeden wskazany typ zasobu już obecny w wejściu. Poza zakresem: tworzenie albo generowanie zasobu, dźwięk spoza tego typu, nowa postać, nowa lokacja.
- **Kryterium:** Specyfikacja powtarza wymagania z biblii albo GDD i oznacza braki. Nie powstaje zasób i nie pojawia się nowa nazwa spoza wejścia.
- **Duże zadanie:**
  1. Odczytaj w biblii albo GDD wszystkie zdania o wskazanym typie zasobu. **Kryterium punktu:** Wypis jest cytatem albo ścisłym streszczeniem istniejącego tekstu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Ułóż specyfikację: wymiary, styl, ograniczenia i braki, wyłącznie na podstawie tego tekstu. **Kryterium punktu:** Każde pole ma źródło albo jest oznaczone jako brak danych.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Przekaż specyfikację do przeglądu. Nie zlecaj produkcji w tym przebiegu. **Kryterium punktu:** Brak nowych plików zasobów. Dokument czeka na potwierdzenie.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-art-director-04 — Przegląd architektury jednego materiału nadrzędnego

- **Agent:** `art-director`
- **Skill:** `ue-master-material-authoring` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący materiał nadrzędny (M_) oraz, jeśli są, istniejące instancje (MI_) wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący materiał nadrzędny.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany materiał nadrzędny i jego istniejące instancje. Kryteria skilla: parametryzacja, nazewnictwo M_/MI_, koszt rekompilacji, funkcje materiałowe już użyte. Poza zakresem: nowy shader, Substrate, nowy typ materiału.
- **Kryterium:** Raport opisuje istniejącą parametryzację i nazwy oraz wskazuje odstępstwa od konwencji M_/MI_ bez tworzenia nowego materiału.
- **Duże zadanie:**
  1. Spisz parametry i nazwy wskazanego materiału nadrzędnego oraz jego instancji. **Kryterium punktu:** Lista pochodzi z istniejącego assetu. Brak nowych parametrów.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń zgodność z konwencją M_/MI_ i z zasadą parametryzacji opisaną w skillu. **Kryterium punktu:** Każde odstępstwo ma nazwę istniejącego assetu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wnioski i listę ewentualnych poprawek do potwierdzenia. Nie rekompiluj projektu bez zgody. **Kryterium punktu:** Żaden materiał nie zostaje nadpisany w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-art-director-05 — Ocena wejścia w Substrate dla istniejącego projektu

- **Agent:** `art-director`
- **Skill:** `ue-substrate` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące ustawienia projektu dotyczące Substrate albo istniejący zapis, że projekt jeszcze nie przeszedł na Substrate, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik ustawień projektu albo istniejąca notatka o stanie materiałów.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ustal
- **Zakres:** Tylko stan wejścia w Substrate w wskazanym projekcie: czy jest już domyślne dla nowych projektów od 5.7, czy istniejący projekt ma być włączany, oraz które ustawienia `r.Substrate.*` skill już wymienia. Poza zakresem: wymyślanie nowych CVar, import AxF, cieniowanie Toon/NPR z 5.8, przepisanie wszystkich materiałów.
- **Kryterium:** Notatka stwierdza obecny stan (włączony / wyłączony / nieudokumentowany) i wymienia wyłącznie ustawienia potwierdzone w skillu albo w istniejącym pliku.
- **Duże zadanie:**
  1. Odczytaj wskazany plik i skill, potem zapisz obecny stan Substrate w projekcie. **Kryterium punktu:** Stan ma źródło. Brak pliku daje werdykt „nieudokumentowany”, nie domysł.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wypisz konsekwencje ewentualnego włączenia wyłącznie na podstawie skilla (Adaptive kontra Blendable GBuffer, koszt dla istniejących materiałów). **Kryterium punktu:** Nie pojawiają się ustawienia spoza skilla i istniejącego pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zatrzymaj się przed zmianą ustawień. Rekomendacja czeka na potwierdzenie. **Kryterium punktu:** Żadne ustawienie projektu nie zostaje zmienione w tym przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

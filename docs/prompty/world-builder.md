---
licence: wlasny_PP
agent: world-builder
zrodlo: wlasny_PP
---

# Prompty agenta `world-builder`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-world-builder-01 — Straż wiedzy dla jednego zapisu geografii albo frakcji

- **Agent:** `world-builder`
- **Skill:** `lore-guard` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący plik o geografii, ekologii, frakcji albo zasadach świata, wskazany w zadaniu, na przykład zatwierdzony plik kanonu w `design/narrative/`, jeśli to on został wskazany.
- **Miejsce:** Wskazany w zadaniu istniejący plik wiedzy o świecie.
- **Kontekst:** Zdanie bez źródła nie jest wiedzą. Prompt nie dopisuje sektorów, tekstu ani zasobów gry, której nie ma w tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazany plik: twierdzenia o miejscu, frakcji, historii albo zasadach świata. Poza zakresem: nowa mapa, nowe frakcje, dopisywanie kanonu, teren w edytorze.
- **Kryterium:** Każde twierdzenie jest ze źródłem albo bez źródła. Żadne nowe zdanie wiedzy nie zostaje dodane.
- **Duże zadanie:**
  1. Wypisz twierdzenia o świecie ze wskazanego pliku. **Kryterium punktu:** Lista pochodzi z pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź źródło każdego twierdzenia zgodnie ze skillem. **Kryterium punktu:** Brak źródła jest oznaczeniem, nie poprawką treści.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji kanonu. **Kryterium punktu:** Plik zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-world-builder-02 — Granice niszy terenu względem siatki World Partition

- **Agent:** `world-builder`
- **Skill:** `ue-landscape-and-foliage` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Nazwa istniejącej mapy z World Partition i wskazany fragment krajobrazu na styku dwóch komórek siatki.
- **Miejsce:** Styk dwóch komórek World Partition na wskazanym krajobrazie.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zmierz
- **Zakres:** Tylko proxy krajobrazu i instancje listowia po obu stronach styku: ich przypisanie do komórek, szwy wysokości i przerwy w pokryciu. Poza zakresem: rzeźbienie, nowe warstwy, HLOD, cała mapa i kanon świata.
- **Kryterium:** Tabela podaje dla każdej strony styku proxy, liczbę instancji listowia i różnicę wysokości na szwie; nic na mapie nie zmienia się w tym przebiegu.
- **Duże zadanie:**
  1. Wypisz proxy krajobrazu i komórki, do których należą po obu stronach styku. **Kryterium punktu:** Każdy wpis ma nazwę proxy odczytaną z mapy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zmierz różnicę wysokości na szwie i policz instancje listowia po każdej stronie. **Kryterium punktu:** Każda liczba ma źródło w mapie albo w zapisie z edytora.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz tabelę i listę szwów do decyzji, bez poprawek. **Kryterium punktu:** Mapa zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-world-builder-03 — Ocena gęstości i filtrów jednego grafu biomu PCG

- **Agent:** `world-builder`
- **Skill:** `ue-pcg-density-biomes` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący graf PCG albo istniejące użycie oficjalnych próbek biomu (PCGBiomeCore / PCGBiomeSample) wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący graf PCG albo istniejący zapis gęstości.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Nie używa się próbek firm trzecich ani przeniesionych spoza oficjalnych.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazany graf: gęstość, filtry, oficjalne próbki biomu wymienione w skillu. Poza zakresem: autorstwo całego grafu od zera, PCG firm trzecich, cała planeta, nowy biom bez źródła.
- **Kryterium:** Ocena dotyczy istniejących parametrów gęstości i filtrów. Żaden nowy biom nie zostaje dodany. Nieoficjalne próbki są odrzucane, nie używane.
- **Duże zadanie:**
  1. Spisz istniejące parametry gęstości, filtry i ewentualne próbki biomu. **Kryterium punktu:** Nazwy pochodzą z grafu. Próbka spoza skilla jest oznaczona jako poza zakresem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń, czy użyte próbki są oficjalnymi PCGBiomeCore albo PCGBiomeSample. **Kryterium punktu:** Nieoficjalna próbka nie jest poprawiana, tylko odrzucana z tego przebiegu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz ocenę, bez generowania świata i bez edycji grafu. **Kryterium punktu:** Graf zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-world-builder-04 — Sprawdzenie natywnego cyklu dnia na istniejącej mapie

- **Agent:** `world-builder`
- **Skill:** `ue-sky-time-of-day` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejąca mapa z niebem albo istniejący zapis cyklu dnia, wskazane w zadaniu.
- **Miejsce:** Wskazana w zadaniu istniejąca mapa albo istniejący zapis nieba.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana mapa: Sky Atmosphere, światła kierunkowe słońca i księżyca (Atmosphere Sun Light index 0/1), Sky Light Real Time Capture, sterowanie kątem słońca, niebo nocne, o ile są w wejściu. Poza zakresem: nowy system pogody, całe opady, wymyślanie CVar spoza skilla.
- **Kryterium:** Raport potwierdza obecność elementów skilla na mapie albo oznacza ich brak. Ustawienia nieba nie są zmieniane w tym przebiegu.
- **Duże zadanie:**
  1. Spisz istniejące komponenty nieba i świateł na wskazanej mapie. **Kryterium punktu:** Lista pochodzi z mapy albo z zapisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec elementów skilla, bez dodawania świateł. **Kryterium punktu:** Brak elementu jest luką, nie nowym aktorem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport, bez edycji mapy. **Kryterium punktu:** Mapa zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-world-builder-05 — Ocena, czy wskazany teren może użyć Mesh Terrain

- **Agent:** `world-builder`
- **Skill:** `ue-mesh-terrain` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** TYLKO 5.8.4
- **Wejście:** Istniejący zapis terenu albo istniejąca mapa, wskazane w zadaniu, oraz potwierdzenie, że pin to 5.8.4.
- **Miejsce:** Wskazany w zadaniu istniejący zapis terenu albo istniejąca mapa.
- **Kontekst:** Mesh Terrain jest eksperymentalne i należy do pinu 5.8.4. Pin 5.7.4 zostaje nietknięty.
- **Zasada:** Ten prompt dotyczy wyłącznie funkcji z pinu 5.8.4 (oznaczenie: TYLKO 5.8.4). Pin 5.7.4 zostaje nietknięty. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Ustal
- **Zakres:** Tylko ocena, czy wskazany istniejący teren na pinie 5.8.4 może używać Mesh Terrain (modyfikatory nieniszczące, warstwy priorytetu, kanały wag, węzły PCG Query/Write, World Partition/OFPA, wtyczka MeshPartition) według skilla. Poza zakresem: budowa nowego terenu, pin 5.7.4, cały świat, wymyślanie węzłów spoza skilla.
- **Kryterium:** Werdykt to: możliwe na 5.8.4 / nie dotyczy, bo pin to 5.7.4 / brak danych. Żaden teren Mesh Terrain nie zostaje utworzony w tym przebiegu.
- **Duże zadanie:**
  1. Ustal pin silnika z wejścia. Jeśli to nie 5.8.4, zatrzymaj się z werdyktem „nie dotyczy”. **Kryterium punktu:** Pin 5.7.4 nie dostaje instrukcji włączenia Mesh Terrain.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Na 5.8.4 zestaw istniejący teren z wymaganiami skilla (wtyczka MeshPartition, World Partition/OFPA jeśli mapa ich używa). **Kryterium punktu:** Nie pojawiają się funkcje spoza skilla.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz werdykt, bez tworzenia Mesh Terrain i bez zmiany mapy. **Kryterium punktu:** Mapa zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

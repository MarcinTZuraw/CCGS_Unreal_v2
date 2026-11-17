---
licence: wlasny_PP
agent: level-designer
zrodlo: wlasny_PP
---

# Prompty agenta `level-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-level-designer-01 — Sprawdzenie konfiguracji World Partition na jednej mapie

- **Agent:** `level-designer`
- **Skill:** `ue-world-partition` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jedna istniejąca mapa z World Partition, wskazana w zadaniu, oraz istniejący zapis siatki, warstw danych albo HLOD, jeśli jest.
- **Miejsce:** Wskazana w zadaniu istniejąca mapa albo istniejący zapis konfiguracji World Partition.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana mapa: siatka i streaming, flagi ładowania przestrzennego, Data Layers, HLOD, One File Per Actor, o ile są w wejściu. Poza zakresem: nowa mapa, cały świat, PCG, wymyślanie ustawień spoza skilla i pliku.
- **Kryterium:** Raport potwierdza istniejące ustawienia albo wskazuje brak zapisu. Mapa nie jest przebudowywana bez zgody na skrypt i potwierdzenia.
- **Duże zadanie:**
  1. Spisz z wejścia istniejące ustawienia World Partition wskazanej mapy. **Kryterium punktu:** Nazwy pochodzą z mapy albo z zapisu. Brak ustawienia jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź je wobec zakresu skilla (siatka, Data Layers, HLOD, OFPA). **Kryterium punktu:** Każde odstępstwo wskazuje istniejące miejsce. Brak wymyślonych flag.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz werdykt. Nie uruchamiaj builderów ani commandletów bez zgody. **Kryterium punktu:** Mapa zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-level-designer-02 — Przegląd terenu i listowia na jednej niszy mapy

- **Agent:** `level-designer`
- **Skill:** `ue-landscape-and-foliage` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazany istniejący krajobraz albo wskazana nisza mapy z terenem i, jeśli jest, istniejącym listowiem.
- **Miejsce:** Wskazana w zadaniu istniejąca nisza terenu na istniejącej mapie.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Przejrzyj
- **Zakres:** Tylko wskazana nisza: istniejący krajobraz, warstwy edycji, Nanite landscape jeśli jest użyty, listowie z trybu Foliage (siatka statyczna albo aktor). Poza zakresem: nowy heightmap, cała mapa, Mesh Terrain z 5.8, PCG.
- **Kryterium:** Notatka opisuje, co już jest na niszy, i oznacza braki. Teren nie jest rzeźbiony ani pokrywany na nowo w tym przebiegu.
- **Duże zadanie:**
  1. Spisz istniejące warstwy terenu i typy listowia na wskazanej niszy. **Kryterium punktu:** Lista pochodzi z mapy albo z zapisu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Przejrzyj, czy Nanite landscape i typ listowia są udokumentowane zgodnie ze skillem. **Kryterium punktu:** Nie pojawiają się tryby spoza skilla i wejścia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wnioski do potwierdzenia, bez edycji terenu. **Kryterium punktu:** Krajobraz zostaje nietknięty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-level-designer-03 — Ocena tempa i bramek jednej istniejącej trasy

- **Agent:** `level-designer`
- **Skill:** `disc-level-design` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący plan jednej trasy, jednego poziomu albo jednej bramki umiejętności, wskazany w zadaniu. Jeśli są metryki ruchu z istniejącego sterowania, dołącz je.
- **Miejsce:** Wskazany w zadaniu istniejący plan poziomu albo tracę.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Oceń
- **Zakres:** Tylko wskazana trasa: tempo, bramki klucza albo umiejętności, ryzyko miękkiego zablokowania. Poza zakresem: budowa nowej mapy, cały metroidvania, art, World Partition.
- **Kryterium:** Ocena opiera się na istniejącym planie i, jeśli są, istniejących metrykach ruchu. Nowa geometria nie zostaje dodana. Skill jest niezależny od silnika; pinem pozostają 5.7.4 i 5.8.4.
- **Duże zadanie:**
  1. Spisz z planu istniejące bramki, cele i odcinki trasy. **Kryterium punktu:** Lista pochodzi z planu.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oceń ryzyko miękkiego zablokowania i tempo wyłącznie na tej trasie. **Kryterium punktu:** Każdy zarzut wskazuje miejsce na planie. Brak metryk jest jawny, nie zastępowany domysłem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz ocenę, bez zmiany układu poziomu. **Kryterium punktu:** Plan zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-level-designer-04 — Sprawdzenie jednego grafu PCG na wskazanej mapie

- **Agent:** `level-designer`
- **Skill:** `ue-pcg-graph-authoring` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Jeden istniejący graf albo podgraf PCG wskazany w zadaniu oraz, jeśli jest, istniejący komponent PCG na mapie.
- **Miejsce:** Wskazany w zadaniu istniejący graf PCG.
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zweryfikuj
- **Zakres:** Tylko wskazany graf: węzły, piny, parametry grafu, flaga standalone, elementy Blueprint już obecne. Poza zakresem: status całego frameworku PCG, biome sample, partycjonowanie świata, nowe węzły spoza grafu.
- **Kryterium:** Raport opisuje istniejącą strukturę grafu i oznacza luźne piny albo brak parametru. Graf nie jest przepisywany.
- **Duże zadanie:**
  1. Spisz węzły, piny i parametry wskazanego grafu. **Kryterium punktu:** Lista pochodzi z grafu. Brak wymyślonych węzłów.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zweryfikuj, czy połączenia i parametry są kompletne według skilla. **Kryterium punktu:** Każda luka wskazuje istniejący węzeł albo pin.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wynik, bez generowania świata i bez edycji grafu bez potwierdzenia. **Kryterium punktu:** Graf i mapa zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-level-designer-05 — Inwentaryzacja Smart Objects na jednej niszy

- **Agent:** `level-designer`
- **Skill:** `ue-smart-objects` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Wskazana istniejąca nisza mapy oraz istniejące definicje albo komponenty Smart Object, jeśli już są umieszczone.
- **Miejsce:** Wskazana w zadaniu istniejąca nisza mapy albo istniejący asset definicji Smart Object.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazana nisza: definicje, sloty i tagi, komponent Smart Object, zbiory trwałe, jeśli są w wejściu. Poza zakresem: nowe definicje, AI poza inwentaryzacją, cała mapa, wymyślanie API poza `USmartObjectSubsystem` i pojęciami skilla.
- **Kryterium:** Inwentaryzacja wymienia istniejące obiekty i sloty na niszy. Nic nie zostaje rozmieszczone w tym przebiegu.
- **Duże zadanie:**
  1. Spisz istniejące definicje i instancje Smart Object na wskazanej niszy. **Kryterium punktu:** Lista pochodzi z mapy albo z assetu definicji.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz brakujące sloty, tagi albo definicje wobec skilla, bez dodawania obiektów. **Kryterium punktu:** Brak jest pytaniem, nie nowym obiektem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz inwentaryzację do przeglądu. **Kryterium punktu:** Nisza zostaje nietknięta.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

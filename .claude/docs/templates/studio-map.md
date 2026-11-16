# Studio Map — specyfikacja mapy: [Nazwa mapy]

*Właściciel: level-designer (z world-builder, game-designer, art-director, unreal-specialist)*
*Status: [Szkic / Greybox / Potwierdzone / Wdrożone w UE]*
*Powiązane: `level-design-document.md`, `world-location-sheet.md` (lore miejsca — tylko od autora), `studio-terenowe.md` (teren)*

> **Zasada wypełniania (obowiązkowa):**
> - Każde pole startuje PUSTE (`—`). Tekst *kursywą* to tylko instrukcja; zamień `—` na wartość, niczego nie usuwaj.
> - Puste pole = PYTANIE do autora: `python tools/ask.py find "<słowa>"`; brak odpowiedzi → `python tools/ask.py ask --section <sekcja> --question "..." --by <agent> --why "..."` i pole zostaje puste do odpowiedzi. Zakaz wymyślania fabuły, lore, postaci i danych spoza projektu.
> - Każde wypełnione pole ma potwierdzenie: `[potwierdzone: <autor|agent> RRRR-MM-DD, Q-<ID>]`. Wartość bez potwierdzenia liczy się jako pusta.
> - Przed pracą na zasobie: `python tools/toolchain.py require --agent <agent> --category <kategoria>`; kod 3 = nie zaczynaj, zapisz GAP (`python tools/team.py gap add`) i zgłoś producentowi.
> - Wersje silnika: dokument musi być ważny dla **UE 5.7.4 i UE 5.8.4**; różnice między wersjami wpisuj w polu „Uwagi wersji”, nie zgaduj.

## 1. Drzewo specyfikacji mapy

```
Mapa
├── Świat
│   ├── typ            — (liniowy / otwarty / arena / bitewna / lochy / specjalna)
│   ├── rozmiar        — (m × m lub km²; obszar całkowity)
│   ├── styl           — (słowa kluczowe z art-bible)
│   └── granica        — (co zatrzymuje gracza i dlaczego)
├── Teren
│   ├── biom           — (lista biomów)
│   └── obszar_grywalny — (m × m; % całości)
├── Rozgrywka
│   ├── Spawn drużyny A        — (współrzędne/obszar)
│   ├── Odrodzenie drużyny B   — (współrzędne/obszar)
│   ├── Strefa neutralna       — (obszar, funkcja)
│   └── Strefa Bossa           — (obszar, wejście/wyjście)
├── Ścieżki
│   ├── trasa_główna       — (opis, długość, czas przejścia)
│   └── trasa_alternatywna — (opis, ryzyko/nagroda)
└── Środowisko
    ├── skały       — (zestaw assetów, gęstość)
    ├── roślinność  — (gatunki PCG/Foliage, gęstość)
    └── rekwizyty   — (lista, funkcja: osłona/orientacja/dekor)
```

## 2. Pola do wypełnienia

### 2.1 Świat
- **Typ**: — [potwierdzone: ]
- **Rozmiar**: — [potwierdzone: ]
- **Styl**: — [potwierdzone: ]
- **Granica**: — *(ściana, woda, klif, strefa śmierci, narracyjna)* [potwierdzone: ]

### 2.2 Teren
- **Biom**: — [potwierdzone: ]
- **Obszar grywalny**: — [potwierdzone: ]

### 2.3 Rozgrywka
| Strefa | Położenie | Rozmiar | Funkcja | Potwierdzone |
|---|---|---|---|---|
| Spawn drużyny A | — | — | — | |
| Odrodzenie drużyny B | — | — | — | |
| Strefa neutralna | — | — | — | |
| Strefa Bossa | — | — | — | |

*Strefy nieużywane w danym trybie oznacz „nie dotyczy” z potwierdzeniem game-designera.*

### 2.4 Ścieżki
- **trasa_główna**: — *(długość m, czas przejścia s przy prędkości chodu/biegu z GDD)* [potwierdzone: ]
- **trasa_alternatywna**: — [potwierdzone: ]

### 2.5 Środowisko
- **Skały**: — [potwierdzone: ]
- **Roślinność**: — [potwierdzone: ]
- **Rekwizyty**: — [potwierdzone: ]

## 3. Typy map — profile

| Typ | Charakter | Typowa skala | Kluczowe ryzyko | UE — punkt wyjścia |
|---|---|---|---|---|
| **Otwarty świat** | swobodna eksploracja, wiele celów naraz | km² | pustka między punktami, streaming | World Partition + Data Layers + HLOD, PCG dla zabudowy/roślin |
| **Zamknięta arena** | walka w ograniczonej przestrzeni, powtarzalność | 30–150 m | monotonia, kamera przy ścianach | jeden poziom bez WP, osłony co 5–10 m, czytelne linie wzroku |
| **Mapa bitewna** | drużyny, linie frontu, kontrola stref | 200 m – 2 km | nierówne szanse spawnów | symetria lub zrównoważona asymetria, WP dla dużych map, testy czasu dojścia A/B |
| **Liniowy świat** | prowadzona ścieżka, tempo reżyserowane | korytarz setki m – kilka km | poczucie „rury” | Level Streaming/WP, sekwencje, punkty zapisu, bramki tempa |
| **Lochy** | pomieszczenia + korytarze, eksploracja w pętli | pokoje 8–40 m | dezorientacja, backtracking | moduły na siatce (np. 4 m), PCG lub ręczny kit, mapa/landmarki |
| **Specjalne** | tryby unikalne (wyścig, puzzle, pionowe) | zależnie od trybu | brak wzorców | prototyp greybox przed artem; profil uzupełnia game-designer |

*Skale orientacyjne — wartości dla projektu potwierdza game-designer/level-designer.*

## 4. Wdrożenie w Unreal Engine (5.7.4 / 5.8.4)
- **World Partition**: — *(włączony? rozmiar komórki, zasięg ładowania; dla map < ~1 km często zbędny)* [potwierdzone: ]
- **Data Layers**: — *(np. Gameplay, Dekor, Pora_dnia, Etap_fabuły; runtime vs editor)* [potwierdzone: ]
- **HLOD**: — *(warstwy HLOD, metoda: Instancing/Merged/Simplified; build lokalnie)* [potwierdzone: ]
- **PCG**: — *(grafy: rozrzut skał, roślin, rekwizytów; seed zapisany; reguły wykluczeń przy ścieżkach i strefach 2.3)* [potwierdzone: ]
- **One File Per Actor**: — *(wymagane przy WP; pracuj z lokalnym Git + LFS)* [potwierdzone: ]
- **Uwagi wersji 5.7.4 vs 5.8.4**: — [potwierdzone: ]

### 4.1 Metryki greyboxu (1 uu = 1 cm)
| Element | Wartość domyślna (do potwierdzenia) | Potwierdzone |
|---|---|---|
| Wysokość postaci | 180 cm (kapsuła ~ r 34 / hh 88) | |
| Drzwi | 100 × 210 cm (drużynowe/przejście 200 cm szer.) | |
| Korytarz | min. 200 cm szer., 300 cm wys. | |
| Stopień schodów | 15–20 cm wys., 30 cm głęb. | |
| Osłona niska / wysoka | 100 cm / 200 cm | |
| Max. nachylenie chodzenia | 44° (Walkable Floor Angle CMC; zmieniać tylko świadomie) | |
| Max. wysokość wejścia (Step Height) | 45 cm | |
| Skok (wys./dł.) | — *(z GDD)* | |
| Samochód (ref.) | 450 × 180 × 150 cm | |

## 5. Narzędzia i agenci
| Zadanie | Narzędzie | Kategoria toolchain | Agent |
|---|---|---|---|
| Greybox, WP, Data Layers, HLOD | Unreal Engine (Modeling Mode, WP) | other | level-designer, unreal-specialist |
| Rozrzut środowiska | PCG (UE) | other | level-designer, technical-artist |
| Moduły/rekwizyty | Blender | modeling | technical-artist |
| Moodboard | PureRef | concept-art | art-director |
| Teren | patrz `studio-terenowe.md` | — | level-designer |

## 6. Sign-off
- [ ] Drzewo z sekcji 1 kompletne lub „nie dotyczy” z potwierdzeniem
- [ ] Greybox zgodny z 4.1, przejście trasy głównej zmierzone
- [ ] Spawny A/B przetestowane pod kątem równowagi (czas dojścia do strefy neutralnej)
- [ ] WP/Data Layers/HLOD zbudowane lokalnie bez błędów
- [ ] Sprawdzone w UE 5.7.4 i 5.8.4
- [ ] Recenzja: level-designer, game-designer, technical-director (wydajność)

## 7. Przepis: mapa terenowa

*Cel: UE 5.7.4 i 5.8.4. Każdy krok kończy się wpisem `[potwierdzone: ]`; wartości liczbowe potwierdza level-designer/technical-director, nie zgaduj.*

**Wykluczone (płatne/chmurowe, nie rekomendujemy):** World Machine, Houdini, Adobe Firefly, Polycam, Substance.

1. **Heightmapa** — min. 4K (np. 4033 × 4033), 16-bit `.raw` lub `.png`. Źródło: UE Landscape (sculpt), Gaea w edycji darmowej (licencja do sprawdzenia przed użyciem komercyjnym) lub Blender (displace/sculpt + eksport 16-bit). Skala Z wyliczona z zakresu wysokości. — [potwierdzone: ]
2. **Automatyczny Landscape Material** — warstwy mieszane wg nachylenia i wysokości (skała na stokach, trawa na płaskim, śnieg/żwir wg wysokości); PBR: albedo, normal, roughness (ORM). Tekstury: Material Maker, Krita, lokalny ComfyUI + Flux (tylko 127.0.0.1). — [potwierdzone: ]
3. **Roślinność PCG** — rozrzut wg nachylenia i wysokości, reguły gęstości per biom, wykluczenia na ścieżkach gracza (spline/maska trasy_główna i trasa_alternatywna), zapisany seed. — [potwierdzone: ]
4. **Nanite** — dla skał i roślin; LOD-y obsługuje Nanite. Uwaga: Nanite foliage i World Position Offset (wiatr) mają koszt i ograniczenia zależne od wersji — sprawdź w 5.7.4 i 5.8.4, mierz koszt WPO, ustaw dystans wyłączenia WPO. — [potwierdzone: ]
5. **Światło** — Lumen GI, Sky Atmosphere, Volumetric Clouds, cykl dnia (kierunkowe światło + Sky Light real-time capture). — [potwierdzone: ]
6. **Nawigacja** — NavMesh na całym obszarze grywalnym, dynamiczne przebudowy wokół obiektów niszczalnych (Runtime Generation: Dynamic Modifiers Only lub Dynamic — decyzja wydajnościowa), Nav Modifier Volumes dla stref zakazanych (głęboka woda), testy AI w trudnym terenie (strome stoki, gęsta roślinność). — [potwierdzone: ]
7. **Spawny** — reguły spawnu wrogów i lootu powiązane z poziomem trudności strefy (`studio-map.md` 2.3); zakaz spawnu w geometrii (EQS + line/shape trace + test NavMesh); unikalne surowce per biom — lista tylko z GDD. — [potwierdzone: ]
8. **Audio i efekty** — Audio Volumes z reverbem per strefa, ambient w MetaSounds zsynchronizowany z porą dnia, Niagara: kurz, liście, mgła pogodowa. — [potwierdzone: ]
9. **Profilowanie automatyczne** — `stat unit`, `stat gpu`, Unreal Insights (zapis lokalny), przebiegi bota szukające niewidzialnych ścian i pułapek kolizji, budżet VRAM. **Uruchomienie UE/buildów wyłącznie za zgodą właściciela projektu** — agent przygotowuje polecenia, nie startuje ich sam. — [potwierdzone: ]
10. **Post Process Volume** — color grading (LUT), white balance, bloom, DoF; spójność stylu z art-bible we wszystkich biomach i porach dnia. — [potwierdzone: ]

### 7.1 Sign-off: mapa terenowa
- [ ] Heightmapa ≥ 4K, 16-bit, źródło i licencja w rejestrze (`studio-grip.md`)
- [ ] Materiał auto działa na stokach/wysokościach, PBR kompletny
- [ ] PCG deterministyczny, ścieżki gracza wolne od roślinności
- [ ] Nanite/WPO zmierzone w obu wersjach UE
- [ ] Cykl dnia, Lumen, chmury bez artefaktów
- [ ] NavMesh bez dziur, strefy zakazane oznaczone, AI przechodzi trudny teren
- [ ] Brak spawnów w geometrii; tabela trudności stref potwierdzona
- [ ] Audio/Niagara zgodne z porą dnia i strefą
- [ ] Profilowanie wykonane za zgodą właściciela; budżety dotrzymane
- [ ] Post process spójny; recenzja: level-designer, technical-artist, technical-director

## 8. Przepis: miasto kamieniczne (generator idealnych kamienic)

*Referencja stylu: XIX-wieczne dzielnice kamienic typu wrocławskiego (np. Przedmieście Oławskie, Ołbin) — **tylko styl architektoniczny, NIE lokacja kanoniczna**. Prywatne wspomnienia właściciela projektu nie są wykorzystywane. Zasady kanonu projektu: wyłącznie przez odsyłacze do dokumentów projektu (`world-location-sheet.md`, `art-bible.md`, `.claude/rules/`), bez kopiowania lore.*

**Wykluczone (płatne/chmurowe, nie rekomendujemy):** CityEngine, Houdini, Substance Sampler, chmurowe ML do symulacji.

1. **Graf dróg** — splajny PCG w UE: gęste, nieregularne kwartały, wąskie ulice, bruk, torowiska tramwajowe, wysokie krawężniki, linie zabudowy wyprowadzone ze splajnów. — [potwierdzone: ]
2. **Modułowe kamienice** — PCG + moduły z Blendera: wysoki parter usługowy, 3–4 piętra mieszkalne, gzymsy, wertykalne okna; logiczne losowanie modułów (ściany, okna, balkony, portale) wg reguł sąsiedztwa; ciągła pierzeja, ścisłe przyleganie budynków. — [potwierdzone: ]
3. **Podwórka-studnie** — zamknięte i półotwarte; komórki lokatorskie, śmietniki, trzepaki, pojedyncze drzewa; przejazdy bramne ulica → podwórko. — [potwierdzone: ]
4. **Zużycie** — tekstury cegły i tynku z Material Maker, Krity, lokalnego ComfyUI + Flux; warstwowanie materiałów: wilgoć przy cokole, zacieki pod oknami, graffiti na parterze; decale pęknięć rozmieszczane przez PCG. — [potwierdzone: ]
5. **Mała architektura (PCG)** — bruk, słupki, studzienki, latarnie gazowe/elektryczne, kosze; mech i trawa w szczelinach bruku w strefach o małym ruchu. — [potwierdzone: ]
6. **Światło** — głębokie cienie Lumen, Volumetric Fog rozpraszający światło latarni nocą; paleta: szarości, brudne żółcie, ochra, zimne niebo. — [potwierdzone: ]
7. **Wnętrza** — kluczowe budynki: pełne wnętrza z drewnianymi klatkami schodowymi; pozostałe: Interior Cubemaps / parallax interior mapping; zróżnicowane światła okien (ciepłe/zimne), firanki, kwiaty. — [potwierdzone: ]
8. **Tłum i ruch (Mass Entity)** — ludzie w bramach, pośpiech na tramwaj, auta zaparkowane ciasno na chodnikach; tkaniny przez Chaos Cloth lokalnie. — [potwierdzone: ]
9. **Dźwięk** — Audio Volumes z pogłosem „kanionu ulicy”, ambient MetaSounds: odległy tramwaj, psy, przytłumione rozmowy, deszcz o blaszane parapety. — [potwierdzone: ]
10. **Wydajność** — Nanite dla wszystkich kamienic; profilowanie problemów z occlusion w podwórkach (za zgodą właściciela projektu); ISM/HISM dla powtarzalnych modułów okien, współdzielone tekstury/atlasy. — [potwierdzone: ]

### 8.1 Sign-off: miasto kamieniczne
- [ ] Graf dróg i linie zabudowy ze splajnów, bez nakładania się kwartałów
- [ ] Pierzeje ciągłe, moduły bez szczelin i powtórzeń rażących oko
- [ ] Podwórka i przejazdy bramne przechodnie dla gracza i NavMesh
- [ ] Zużycie materiałów zgodne z art-bible; źródła tekstur w rejestrze licencji
- [ ] Mała architektura nie blokuje tras; mech tylko w strefach małego ruchu
- [ ] Noc: mgła wolumetryczna i latarnie w budżecie
- [ ] Wnętrza/cubemapy bez błędów paralaksy
- [ ] Mass Entity i Chaos Cloth w budżecie CPU
- [ ] Audio Volumes pokrywają ulice i podwórka
- [ ] Nanite/ISM/HISM zweryfikowane w UE 5.7.4 i 5.8.4; recenzja: level-designer, technical-artist, technical-director
- [ ] Brak treści fabularnych i lokacji kanonicznych wprowadzonych przez agenta

## Otwarte pytania
- —

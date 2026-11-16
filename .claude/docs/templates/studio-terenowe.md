# Studio Terenowe — workflow terenu: [Nazwa terenu]

*Właściciel: level-designer (z technical-artist, art-director, unreal-specialist)*
*Status: [Szkic / Blockout / Detal / Wdrożone w UE]*
*Powiązane: `studio-map.md`, `art-bible.md`, `studio-grip.md` (rejestr licencji)*

> **Zasada wypełniania (obowiązkowa):**
> - Każde pole startuje PUSTE (`—`). Tekst *kursywą* to tylko instrukcja; zamień `—` na wartość, niczego nie usuwaj.
> - Puste pole = PYTANIE do autora: `python tools/ask.py find "<słowa>"`; brak odpowiedzi → `python tools/ask.py ask --section <sekcja> --question "..." --by <agent> --why "..."` i pole zostaje puste do odpowiedzi. Zakaz wymyślania fabuły, lore, postaci i danych spoza projektu.
> - Każde wypełnione pole ma potwierdzenie: `[potwierdzone: <autor|agent> RRRR-MM-DD, Q-<ID>]`. Wartość bez potwierdzenia liczy się jako pusta.
> - Przed pracą na zasobie: `python tools/toolchain.py require --agent <agent> --category <kategoria>`; kod 3 = nie zaczynaj, zapisz GAP (`python tools/team.py gap add`) i zgłoś producentowi.
> - Wersje silnika: dokument musi być ważny dla **UE 5.7.4 i UE 5.8.4**; różnice między wersjami wpisuj w polu „Uwagi wersji”, nie zgaduj.

**Zasada narzędzi:** tylko programy bez subskrypcji i bez chmury. Wykluczone: World Creator, World Machine (płatne), SpeedTree (zastąpione PCG/Foliage), Substance (zastąpione Material Maker + Krita), Miro (chmura).

## 1. Zestaw narzędzi
| Etap | Narzędzie | Licencja / flaga | Kategoria toolchain | Agent |
|---|---|---|---|---|
| Moodboard | PureRef | darmowy (wersja „pay what you want”), lokalny — do pobrania przez właściciela | concept-art | art-director |
| Referencje wysokości | OpenTopography, Terrain.Party | **licencja danych do sprawdzenia per zbiór** — tylko jako referencja | other | level-designer |
| Generowanie heightmapy | Gaea (edycja darmowa) | **licencja do sprawdzenia przed użyciem komercyjnym**; limity rozdzielczości edycji darmowej | other | level-designer |
| Teren w silniku | UE Landscape + Landmass + Water | w pakiecie z UE | other | level-designer, unreal-specialist |
| Roślinność | UE PCG + Foliage Mode | w pakiecie z UE | other | level-designer, technical-artist |
| Modele (skały, rekwizyty) | Blender | darmowy (GPL) | modeling | technical-artist |
| Tekstury proceduralne | Material Maker | darmowy (MIT) — do pobrania przez właściciela, jeśli brak | texturing | technical-artist |
| Malowanie / maski | Krita | darmowy (GPL) — do pobrania przez właściciela, jeśli brak | texturing | technical-artist |
| Skany | Quixel Megascans przez Fab | **darmowy tylko do użycia w Unrealu, konto Epic właściciela projektu** | texturing | technical-artist |

## 2. Workflow krok po kroku
1. **Brief i moodboard** — PureRef, plik w projekcie: — [potwierdzone: ]
2. **Referencja wysokości** — źródło (OpenTopography/Terrain.Party), zbiór, licencja zbioru: — [potwierdzone: ]. Dane rzeczywiste służą jako odniesienie; przed użyciem w produkcie sprawdź licencję zbioru i wpisz ją do rejestru licencji.
3. **Heightmapa** — Gaea (darmowa) lub ręcznie w UE Landscape Sculpt; eksport 16-bit PNG/RAW: — [potwierdzone: ]
4. **Import do UE** — rozmiar zgodny z zalecanymi wymiarami Landscape (np. 1009, 2017, 4033 px), skala Z wyliczona z zakresu wysokości: — [potwierdzone: ]
5. **Landmass / Water** — rzeki, jeziora, ocean, drogi jako brushe: — [potwierdzone: ]
6. **Greybox i testy chodzenia** — patrz sekcja 4.
7. **Materiał terenu** — warstwy (np. trawa, ziemia, skała, nachylenie auto), Runtime Virtual Texture jeśli potrzebne: — [potwierdzone: ]
8. **Roślinność i skały** — PCG (reguły nachylenia, wysokości, wykluczenia ścieżek) + Foliage do ręcznych poprawek: — [potwierdzone: ]
9. **Optymalizacja** — Nanite dla skał, HLOD, gęstość PCG, odległości cull: — [potwierdzone: ]
10. **Sign-off** — sekcja 6.

## 3. Parametry terenu
- **Rozmiar terenu (m)**: — [potwierdzone: ]
- **Zakres wysokości (min–max m)**: — [potwierdzone: ]
- **Rozdzielczość Landscape / komponenty**: — [potwierdzone: ]
- **Biomy i ich udział %**: — [potwierdzone: ]
- **Uwagi wersji 5.7.4 vs 5.8.4**: — [potwierdzone: ]

## 4. Greybox — assety skali i limity nachylenia
| Asset skali | Wymiar (do potwierdzenia) | Cel |
|---|---|---|
| Człowiek | 180 cm | czytelność skali terenu |
| Drzwi | 100 × 210 cm | skala zabudowy |
| Samochód | 450 × 180 × 150 cm | skala dróg i przejazdów |

| Limit dla gracza | Wartość domyślna | Potwierdzone |
|---|---|---|
| Nachylenie swobodnego chodzenia | ≤ 30° (komfort) | |
| Maks. nachylenie wejścia (Walkable Floor Angle) | 44° | |
| Strefa ślizgu/blokady | > 44° (oznacz kolorem w materiale debug) | |
| Step Height | 45 cm | |

*Wartości domyślne CharacterMovement UE; projekt potwierdza je w GDD przed sculptem.*

## 5. Rejestr narzędzi (toolchain)
Wpisy dodaje wyłącznie producent (`/toolchain-setup`); logowanie potwierdza tylko właściciel. Proponowane polecenia:
```
python tools/toolchain.py assign --category concept-art --program "PureRef" --license free --add art-director --notes "do pobrania przez właściciela; lokalny, bez chmury"
python tools/toolchain.py assign --category other --program "Gaea (edycja darmowa)" --license unknown --id gaea --add level-designer --notes "do pobrania przez właściciela; licencja do sprawdzenia przed użyciem komercyjnym"
python tools/toolchain.py assign --category texturing --program "Material Maker" --license free --id material-maker --add technical-artist --notes "do pobrania przez właściciela"
python tools/toolchain.py assign --category texturing --program "Krita" --license free --id krita --add technical-artist --notes "do pobrania przez właściciela, jeśli brak"
python tools/toolchain.py assign --category texturing --program "Quixel Megascans (Fab)" --license free --id megascans --add technical-artist --notes "darmowy tylko do użycia w Unrealu, konto Epic właściciela projektu"
python tools/toolchain.py validate
```

## 6. Sign-off
- [ ] Każde źródło danych i asset ma licencję w rejestrze (`studio-grip.md`)
- [ ] Teren przechodzi testy nachylenia z sekcji 4 (debug slope)
- [ ] PCG deterministyczny (zapisany seed), wykluczenia ścieżek i stref działają
- [ ] Wydajność w budżecie technical-director
- [ ] Sprawdzone w UE 5.7.4 i 5.8.4
- [ ] Recenzja: level-designer, technical-artist, art-director

## Otwarte pytania
- —

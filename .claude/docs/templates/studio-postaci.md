# Studio Postaci — przewodnik stylu postaci: [Imię postaci]

*Właściciel: art-director (z technical-artist, narrative-director, writer, unreal-specialist)*
*Status: [Szkic / Potwierdzone przez autora / Wdrożone w UE]*
*Powiązane: `narrative-character-sheet.md` (fabuła postaci — tylko od autora), `art-bible.md`, `studio-grip.md` (rejestr licencji)*

Szablon do wypełniania pole po polu. Studio Postaci opisuje WYGLĄD i WDROŻENIE postaci; biografię i fabułę przepisuje się wyłącznie z materiałów autora.

> **Zasada wypełniania (obowiązkowa):**
> - Każde pole startuje PUSTE (`—`). Tekst *kursywą* to tylko instrukcja; zamień `—` na wartość, niczego nie usuwaj.
> - Puste pole = PYTANIE do autora: `python tools/ask.py find "<słowa>"`; brak odpowiedzi → `python tools/ask.py ask --section <sekcja> --question "..." --by <agent> --why "..."` i pole zostaje puste do odpowiedzi. Zakaz wymyślania fabuły, lore, postaci i danych spoza projektu.
> - Każde wypełnione pole ma potwierdzenie: `[potwierdzone: <autor|agent> RRRR-MM-DD, Q-<ID>]`. Wartość bez potwierdzenia liczy się jako pusta.
> - Przed pracą na zasobie: `python tools/toolchain.py require --agent <agent> --category <kategoria>`; kod 3 = nie zaczynaj, zapisz GAP (`python tools/team.py gap add`) i zgłoś producentowi.
> - Wersje silnika: dokument musi być ważny dla **UE 5.7.4 i UE 5.8.4**; różnice między wersjami wpisuj w polu „Uwagi wersji”, nie zgaduj.

## 1. Wprowadzenie i koncept

### 1.1 Metryczka
- **Imię**: — *(oficjalne imię/pseudonim)* [potwierdzone: ]
- **Wiek**: — *(lata lub przedział; wiek pozorny jeśli inny)* [potwierdzone: ]
- **Wzrost**: — *(cm; podstawa skali w UE: 1 uu = 1 cm)* [potwierdzone: ]
- **Rola**: — *(grywalna / NPC / przeciwnik / boss / tło)* [potwierdzone: ]

### 1.2 Archetyp, osobowość, biografia
- **Archetyp**: — *(np. mentor, buntownik — tylko jeśli autor go nazwał)* [potwierdzone: ]
- **Osobowość (3–5 cech)**: — [potwierdzone: ]
- **Biografia (streszczenie)**: — *(cytat/odsyłacz do materiału autora; zakaz dopisywania)* [potwierdzone: ]

### 1.3 Motyw przewodni
- **Słowa kluczowe designu (3–7)**: — *(np. „surowy”, „asymetria”, „zużyty metal”)* [potwierdzone: ]
- **Sylwetka w jednym zdaniu**: — *(czytelność w czerni na odległość)* [potwierdzone: ]
- **Moodboard (PureRef)**: — *(ścieżka w projekcie do pliku .pur)* [potwierdzone: ]

## 2. Model wizualny

### 2.1 Turnaround
| Widok | Plik (ścieżka w projekcie) | Poza (T/A) | Potwierdzone |
|---|---|---|---|
| Przód | — | — | |
| Profil | — | — | |
| 3/4 | — | — | |
| Tył | — | — | |

*Zasada: jedna poza dla całego turnaroundu; A-pose zalecana dla rigu UE (Manny/Quinn, MetaHuman), T-pose tylko gdy wymaga tego rig źródłowy.*

### 2.2 Proporcje i skala
- **Wysokość w głowach**: — *(np. 7,5 głowy)* [potwierdzone: ]
- **Porównanie wzrostu z innymi postaciami**: — *(arkusz line-up; ścieżka)* [potwierdzone: ]
- **Skala referencyjna w UE**: — *(porównanie z manekinem 180 cm, drzwiami 210 cm)* [potwierdzone: ]

### 2.3 Arkusze detali
- **Dłonie / twarz / oczy / włosy / akcesoria**: — *(ścieżki do arkuszy zbliżeń)* [potwierdzone: ]

## 3. Anatomia i geometria
- **Bryły podstawowe**: — *(dominujące kształty: koło/kwadrat/trójkąt i co komunikują)* [potwierdzone: ]
- **Nakazy (DO)**: — *(lista reguł, które zawsze obowiązują)* [potwierdzone: ]
- **Zakazy (DON'T)**: — *(błędy, których nie wolno popełnić — np. zmiana proporcji, symetryzacja blizny)* [potwierdzone: ]
- **Topologia pod animację**: — *(pętle krawędzi wokół oczu, ust, stawów; deformacja łokci/kolan)* [potwierdzone: ]

## 4. Ekspresja

### 4.1 Mimika podstawowa
| Emocja | Arkusz | Opis kluczowych cech | Potwierdzone |
|---|---|---|---|
| Radość | — | — | |
| Smutek | — | — | |
| Gniew | — | — | |
| Strach | — | — | |
| Zaskoczenie | — | — | |

- **Skrajne miny (granice deformacji)**: — [potwierdzone: ]

### 4.2 Visemy lip-sync
| Visem | Kształt ust | Morph/curve w UE | Potwierdzone |
|---|---|---|---|
| A | — | — | |
| E | — | — | |
| I | — | — | |
| O | — | — | |
| U | — | — | |
| M/P/B | — | — | |
| F/V | — | — | |
| L/Th | — | — | |
| Spoczynek | — | — | |

*Mapowanie na ARKit (52 blendshape'y) — patrz 8.4. Dialogi pisze autor; Studio Postaci dostarcza tylko kształty ust.*

## 5. Pozy i ruch
- **Key poses — stanie**: — [potwierdzone: ]
- **Key poses — chód**: — [potwierdzone: ]
- **Key poses — bieg**: — [potwierdzone: ]
- **Linia akcji (charakterystyczna)**: — *(szkic; jak postać „się nosi”)* [potwierdzone: ]
- **Interakcja z rekwizytami**: — *(chwyt broni/narzędzia, sockety dłoni `hand_r`/`hand_l`)* [potwierdzone: ]

## 6. Kolor

### 6.1 Oficjalna paleta
| Element | HEX | RGB (sRGB) | Uwagi | Potwierdzone |
|---|---|---|---|---|
| Skóra (baza) | — | — | | |
| Skóra (cień) | — | — | | |
| Włosy | — | — | | |
| Oczy (tęczówka) | — | — | | |
| Ubranie 1 | — | — | | |
| Ubranie 2 | — | — | | |
| Akcent | — | — | | |

*Wartości HEX/RGB to sRGB; w materiałach UE Base Color jako tekstura sRGB, parametry wektorowe liczone liniowo — technical-artist sprawdza konwersję.*

### 6.2 Cieniowanie i oświetlenie
- **Styl cieniowania**: — *(PBR realistyczny / stylizowany / cel-shading)* [potwierdzone: ]
- **Dzień**: — *(referencja w UE: scena testowa Lumen, kierunkowe + sky)* [potwierdzone: ]
- **Noc**: — *(jak postać ma się czytać w ciemności; emisja?)* [potwierdzone: ]

## 7. Stroje i warianty
| Wariant | Typ (podstawowy/alternatywny/wiekowy/stanowy) | Arkusz | Slot materiału/mesh | Potwierdzone |
|---|---|---|---|---|
| Strój podstawowy | podstawowy | — | — | |
| — | alternatywny | — | — | |
| — | wiekowy (np. młodość) | — | — | |
| — | stanowy (ranny) | — | — | |
| — | stanowy (retrospekcja) | — | — | |

*Warianty tylko te, które autor wymienił. Brak wariantu = brak wiersza, nie wymyślaj.*

## 8. Wdrożenie w Unreal Engine (5.7.4 / 5.8.4)

### 8.1 Ścieżka produkcji
- **Źródło**: — *(MetaHuman Creator / MetaHuman z mesha / własny Skeletal Mesh z Blendera / asset Daz)* [potwierdzone: ]
- **Szkielet**: — *(UE5 Manny/Quinn / MetaHuman body / własny + IK Retargeter)* [potwierdzone: ]
- **Eksport**: — *(FBX z Blendera: skala 1.0, Z-up→UE, Apply Transform; nazwa `SK_<Postać>`)* [potwierdzone: ]
- **Uwagi wersji 5.7.4 vs 5.8.4**: — *(np. zmiany MetaHuman/Mutable; sprawdzić w release notes, nie zgadywać)* [potwierdzone: ]

### 8.2 LOD i budżety
| LOD | Trójkąty (max) | Tekstury (max) | Ekran (screen size) | Potwierdzone |
|---|---|---|---|---|
| LOD0 (hero/cutscenka) | — | — | — | |
| LOD1 | — | — | — | |
| LOD2 | — | — | — | |
| LOD3 | — | — | — | |

*Budżety ustala technical-director z performance-analyst dla platformy docelowej; puste = pytanie. Nanite dla skeletal mesh tylko po decyzji technical-director (sprawdzić wsparcie w danej wersji).*

### 8.3 Sloty materiałów
| Slot | Materiał/Instancja | Tekstury (BC/N/ORM) | Potwierdzone |
|---|---|---|---|
| Skóra | `MI_<Postać>_Skin` | — | |
| Oczy | — | — | |
| Włosy (groom/karty) | — | — | |
| Ubranie | — | — | |

### 8.4 Twarz: ARKit / visemy
- **Standard**: — *(ARKit 52 blendshape'y / MetaHuman Face rig / własne morph targety)* [potwierdzone: ]
- **Mapowanie visemów → curves**: — *(tabela 4.2 + Pose Asset)* [potwierdzone: ]
- **Źródło animacji twarzy**: — *(Live Link Face lokalnie / MetaHuman Animator / ręcznie; bez chmury)* [potwierdzone: ]

### 8.5 Licencje assetów (wymagane per asset)
| Asset | Źródło | Licencja | Daz Interactive License wymagana? | Posiadana? | Wpis w rejestrze licencji (`studio-grip.md`) |
|---|---|---|---|---|---|
| — | — | — | — *(TAK dla każdego assetu Daz użytego w grze)* | — | — |

*Assety Daz 3D w grze wymagają Interactive License per produkt. Brak licencji = asset NIE trafia do builda; GAP do producenta.*

### 8.6 Lista sign-off
- [ ] Sekcje 1–7 wypełnione i potwierdzone przez autora
- [ ] Turnaround w jednej pozie, skala zgodna z 2.2 (test obok manekina w UE)
- [ ] Topologia i deformacja sprawdzone w pozach z sekcji 5
- [ ] Mimika i visemy działają (Pose Asset / ARKit curves)
- [ ] Paleta zgodna z 6.1 w oświetleniu dzień/noc
- [ ] LOD-y i budżety z 8.2 dotrzymane (stat, profiler)
- [ ] Sloty materiałów zgodne z 8.3, nazewnictwo `SK_/MI_/T_`
- [ ] Każdy asset ma licencję w rejestrze; Daz Interactive License potwierdzona
- [ ] Sprawdzone w UE 5.7.4 i 5.8.4
- [ ] Recenzja: art-director (wygląd), technical-artist (technika), producent (licencje)

## 9. Narzędzia i agenci
| Zadanie | Narzędzie | Kategoria toolchain | Agent |
|---|---|---|---|
| Moodboard | PureRef | concept-art | art-director |
| Concept/turnaround | ComfyUI + Flux (lokalnie) | concept-art | art-director |
| Model, rig, retopologia | Blender | modeling, animation | technical-artist |
| Tekstury | Material Maker, Krita | texturing | technical-artist |
| Postać cyfrowa | MetaHuman (UE) | modeling | technical-artist, unreal-specialist |
| Wdrożenie | Unreal Engine | other | unreal-specialist |

## Otwarte pytania
- — *(Q-ID, pytanie, do kogo)*

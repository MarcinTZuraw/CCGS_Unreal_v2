# Studio Grip — proces produkcji: [Nazwa projektu]

*Właściciel: producer (z game-designer, creative-director, technical-director, release-manager)*
*Status: [Szkic / Potwierdzone / Obowiązuje]*
*Powiązane: `game-design-document.md`, `milestone-definition.md`, `risk-register-entry.md`*

> **Zasada wypełniania (obowiązkowa):**
> - Każde pole startuje PUSTE (`—`). Tekst *kursywą* to tylko instrukcja; zamień `—` na wartość, niczego nie usuwaj.
> - Puste pole = PYTANIE do autora: `python tools/ask.py find "<słowa>"`; brak odpowiedzi → `python tools/ask.py ask --section <sekcja> --question "..." --by <agent> --why "..."` i pole zostaje puste do odpowiedzi. Zakaz wymyślania fabuły, lore, postaci i danych spoza projektu.
> - Każde wypełnione pole ma potwierdzenie: `[potwierdzone: <autor|agent> RRRR-MM-DD, Q-<ID>]`. Wartość bez potwierdzenia liczy się jako pusta.
> - Przed pracą na zasobie: `python tools/toolchain.py require --agent <agent> --category <kategoria>`; kod 3 = nie zaczynaj, zapisz GAP (`python tools/team.py gap add`) i zgłoś producentowi.
> - Wersje silnika: dokument musi być ważny dla **UE 5.7.4 i UE 5.8.4**; różnice między wersjami wpisuj w polu „Uwagi wersji”, nie zgaduj.

## 1. GDD — rdzeń (skrót; pełny dokument w `game-design-document.md`)
- **Core loop**: — *(3–5 kroków pętli, np. eksploruj → walcz → zdobądź → ulepsz)* [potwierdzone: ]
- **Mechanika główna**: — [potwierdzone: ]
- **Mechaniki wspierające**: — [potwierdzone: ]
- **Sterowanie**: — *(klawiatura+mysz / pad; mapowanie w Enhanced Input)* [potwierdzone: ]
- **Styl (wizualny/tonalny)**: — *(odsyłacz do art-bible)* [potwierdzone: ]

## 2. IP i prawa
- **Poufność właściciela**: dane właściciela projektu NIE trafiają do produktu, buildów, metadanych ani publicznych dokumentów. W dokumentach używaj określenia „właściciel projektu”.
- **NDA**: — *(czy współpracownicy podpisują NDA; kto przechowuje kopie — poza repozytorium)* [potwierdzone: ]
- **Prawa do treści autorskich (fabuła, dialogi)**: należą do autora; agenci nie tworzą fabuły.

### 2.1 Rejestr licencji (per asset)
| ID | Asset / dane | Źródło | Licencja | Ograniczenia (np. tylko UE, Daz Interactive) | Dowód (ścieżka/numer zamówienia bez danych osobowych) | Status | Sprawdził |
|---|---|---|---|---|---|---|---|
| L-001 | — | — | — | — | — | do sprawdzenia | |

*Status: do sprawdzenia / dozwolony / zabroniony. Asset bez statusu „dozwolony” nie trafia do builda. Sprawdzenie zewnętrznych pakietów: `python tools/third_party_check.py` (jeśli dotyczy).*

## 3. Technologia
- **Silnik**: Unreal Engine — wspierane wersje **5.7.4 i 5.8.4**; różnice wersji: — [potwierdzone: ]
- **Kontrola wersji**: wyłącznie **lokalny Git** (+ Git LFS dla `.uasset/.umap`, One File Per Actor). Bez Perforce w chmurze, bez GitHub i innych zdalnych hostingów.
- **Kopie zapasowe**: lokalne, na dysk wskazany przez właściciela: — [potwierdzone: ]
- **Narzędzia contentu**: Blender, Material Maker, Krita, PureRef, ComfyUI + Flux (lokalnie), MetaSounds (UE) — status w `production/toolchain.json` (`python tools/toolchain.py status`).

## 4. Kamienie milowe
| Kamień | Cel | Zakres | Data | Definition of Done | Potwierdzone |
|---|---|---|---|---|---|
| Koncept | — | — | — | GDD rdzeń + pillars potwierdzone | |
| Prototyp | — | — | — | core loop grywalny w greyboxie | |
| Vertical slice | — | — | — | jeden fragment w jakości docelowej | |
| Alpha | — | — | — | wszystkie funkcje, content zastępczy | |
| Beta | — | — | — | content kompletny, tylko poprawki | |
| Release | — | — | — | patrz `release-checklist-template.md` | |

### 4.1 Definition of Done (każde zadanie)
- [ ] Zgodne z kartą zadania i GDD; brak wymyślonych treści
- [ ] Działa w UE 5.7.4 i 5.8.4 (lub odnotowana różnica)
- [ ] Brak błędów/ostrzeżeń w Output Log dla zmienionych assetów
- [ ] Każdy nowy asset ma wpis w rejestrze licencji (2.1)
- [ ] Nazewnictwo i ścieżki zgodne z konwencją projektu
- [ ] Commit w lokalnym Git z opisem; testy przechodzą
- [ ] Recenzja przez wskazanego recenzenta (nie przez autora zmiany)

## Otwarte pytania
- —

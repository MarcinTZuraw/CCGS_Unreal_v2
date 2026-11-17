---
licence: wlasny_PP
---

# Indeks promptów agentów CCGS

Dwa zestawy po 100 promptów (po 5 na każdego z 40 agentów), w formacie z `docs/PROMPTY.md`: miejsce, kontekst, zasada, jeden czasownik, zakres, wejście, kryterium oraz duże zadanie z kryterium każdego punktu. Każdy prompt wskazuje jeden skill z `.claude/skills/`; wszystkie skille z tej tabeli istnieją w katalogu (sprawdzone przy scaleniu).

Piny: Unreal Engine 5.7.4 i 5.8.4. Licencja tych plików: `wlasny_PP`. Podobieństwo każdej pary promptów (razem z blokami z `docs/PROMPTY.md`) jest poniżej 0,85.

Prompty: 200. Agenci: 40.

| ID | Agent | Skill | Czasownik | Tytuł | Zestaw | Plik |
|---|---|---|---|---|---|---|
| `P-accessibility-specialist-01` | `accessibility-specialist` | `ue-enhanced-input` | Sprawdź | Sprawdzenie ponownego przypisania jednej akcji Enhanced Input | A (projekt, treść, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-02` | `accessibility-specialist` | `ux-review` | Oceń | Przegląd dostępności jednej specyfikacji UX albo jednego HUD-u | A (projekt, treść, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-03` | `accessibility-specialist` | `ue-ui-accessibility-hud` | Zweryfikuj | Dowód dostępności HUD-u: podgląd widzenia barw, napisy, ekran przypisań | A (projekt, treść, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-04` | `accessibility-specialist` | `ue-ui-accessibility-screen-reader` | Wskaż | Sprawdzenie obsługi czytnika ekranu w jednym widżecie Slate albo UMG | A (projekt, treść, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-accessibility-specialist-05` | `accessibility-specialist` | `ue-designops-motor-cognitive` | Sprawdź | Kontrola etykiet, fokusu i potwierdzeń jednej planszy menu | A (projekt, treść, UX) | [accessibility-specialist.md](accessibility-specialist.md) |
| `P-art-director-01` | `art-director` | `art-bible` | Spisz | Spisanie albo sprawdzenie jednego rozdziału biblii wizualnej | A (projekt, treść, UX) | [art-director.md](art-director.md) |
| `P-art-director-02` | `art-director` | `asset-audit` | Przejrzyj | Audyt jednej kategorii istniejących zasobów | A (projekt, treść, UX) | [art-director.md](art-director.md) |
| `P-art-director-03` | `art-director` | `asset-spec` | Doprecyzuj | Specyfikacja jednego typu zasobu przed wykonaniem | A (projekt, treść, UX) | [art-director.md](art-director.md) |
| `P-art-director-04` | `art-director` | `ue-master-material-authoring` | Oceń | Przegląd architektury jednego materiału nadrzędnego | A (projekt, treść, UX) | [art-director.md](art-director.md) |
| `P-art-director-05` | `art-director` | `ue-substrate` | Ustal | Ocena wejścia w Substrate dla istniejącego projektu | A (projekt, treść, UX) | [art-director.md](art-director.md) |
| `P-audio-director-01` | `audio-director` | `disc-audio-design` | Oceń | Przegląd układu szyn i głośności jednej mieszanki | A (projekt, treść, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-02` | `audio-director` | `ue-audio-insights` | Zweryfikuj | Diagnoza jednego problemu mieszanki w Audio Insights | A (projekt, treść, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-03` | `audio-director` | `ue-metasounds` | Sprawdź | Kontrola struktury submiksu i współbieżności w MetaSounds | A (projekt, treść, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-04` | `audio-director` | `ue-audio-subtitles` | Spisz | Sprawdzenie kierunku napisów i audiodeskrypcji zamkniętej | A (projekt, treść, UX) | [audio-director.md](audio-director.md) |
| `P-audio-director-05` | `audio-director` | `ue-audio-perf-budgets` | Zestaw | Weryfikacja budżetu głosów i czasu miksera | A (projekt, treść, UX) | [audio-director.md](audio-director.md) |
| `P-community-manager-01` | `community-manager` | `patch-notes` | Spisz | Napiszanie noty poprawki dla wskazanego wydania | A (projekt, treść, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-02` | `community-manager` | `team-live-ops` | Ułóż | Ułożenie przekazania zespołu live-ops dla jednego wydarzenia | A (projekt, treść, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-03` | `community-manager` | `changelog` | Oddziel | Przygotowanie wersji changelogu dla gracza | A (projekt, treść, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-04` | `community-manager` | `ue-designops-feedback-triage` | Wydziel | Trasowanie opinii z istniejących notatek na community, błąd albo projekt | A (projekt, treść, UX) | [community-manager.md](community-manager.md) |
| `P-community-manager-05` | `community-manager` | `launch-checklist` | Oznacz | Sprawdzenie punktów społeczności i marketingu na liście startu | A (projekt, treść, UX) | [community-manager.md](community-manager.md) |
| `P-creative-director-01` | `creative-director` | `brainstorm` | Zbadaj | Zbadanie jednego pomysłu przed powstaniem GDD | A (projekt, treść, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-02` | `creative-director` | `design-review` | Przejrzyj | Przegląd jednego dokumentu projektowego przed przekazaniem | A (projekt, treść, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-03` | `creative-director` | `review-all-gdds` | Porównaj | Poszukiwanie sprzeczności między dwoma wskazanymi GDD | A (projekt, treść, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-04` | `creative-director` | `scope-check` | Wskaż | Ocena rozrostu zakresu wobec pierwotnego planu | A (projekt, treść, UX) | [creative-director.md](creative-director.md) |
| `P-creative-director-05` | `creative-director` | `vertical-slice` | Ustal | Ustalenie kryteriów jednego plasterka pionowego | A (projekt, treść, UX) | [creative-director.md](creative-director.md) |
| `P-economy-designer-01` | `economy-designer` | `balance-check` | Wskaż | Poszukiwanie odchyleń w istniejących wzorach ekonomii | A (projekt, treść, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-02` | `economy-designer` | `team-live-ops` | Zestaw | Ustalenie zmian ekonomii dla jednego wydarzenia na żywo | A (projekt, treść, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-03` | `economy-designer` | `ue-designops-source-sink` | Spisz | Sprawdzenie źródeł i ujść jednej istniejącej waluty | A (projekt, treść, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-04` | `economy-designer` | `ue-designops-loot-datatables` | Sprawdź | Sprawdzenie tabeli łupów w DataTable albo CurveTable | A (projekt, treść, UX) | [economy-designer.md](economy-designer.md) |
| `P-economy-designer-05` | `economy-designer` | `review-all-gdds` | Porównaj | Porównanie ekonomii w dwóch wskazanych dokumentach | A (projekt, treść, UX) | [economy-designer.md](economy-designer.md) |
| `P-game-designer-01` | `game-designer` | `design-system` | Doprecyzuj | Doprecyzowanie jednego systemu w GDD sekcja po sekcji | A (projekt, treść, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-02` | `game-designer` | `consistency-check` | Porównaj | Porównanie dokumentów z rejestrem encji | A (projekt, treść, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-03` | `game-designer` | `playtest-report` | Spisz | Sporządzenie raportu z jednego playtestu | A (projekt, treść, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-04` | `game-designer` | `map-systems` | Zmapuj | Rozbicie jednego koncepcu na systemy i zależności | A (projekt, treść, UX) | [game-designer.md](game-designer.md) |
| `P-game-designer-05` | `game-designer` | `quick-design` | Opisz | Lekka specyfikacja jednej małej zmiany mechaniki | A (projekt, treść, UX) | [game-designer.md](game-designer.md) |
| `P-level-designer-01` | `level-designer` | `ue-world-partition` | Sprawdź | Sprawdzenie konfiguracji World Partition na jednej mapie | A (projekt, treść, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-02` | `level-designer` | `ue-landscape-and-foliage` | Przejrzyj | Przegląd terenu i listowia na jednej niszy mapy | A (projekt, treść, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-03` | `level-designer` | `disc-level-design` | Oceń | Ocena tempa i bramek jednej istniejącej trasy | A (projekt, treść, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-04` | `level-designer` | `ue-pcg-graph-authoring` | Zweryfikuj | Sprawdzenie jednego grafu PCG na wskazanej mapie | A (projekt, treść, UX) | [level-designer.md](level-designer.md) |
| `P-level-designer-05` | `level-designer` | `ue-smart-objects` | Spisz | Inwentaryzacja Smart Objects na jednej niszy | A (projekt, treść, UX) | [level-designer.md](level-designer.md) |
| `P-live-ops-designer-01` | `live-ops-designer` | `team-live-ops` | Ułóż | Ułożenie koordynacji zespołu dla jednego sezonu albo wydarzenia | A (projekt, treść, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-02` | `live-ops-designer` | `patch-notes` | Spisz | Sporządzenie noty poprawki dla wskazanej zmiany na żywo | A (projekt, treść, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-03` | `live-ops-designer` | `hotfix` | Oceń | Ocena nagłej poprawki na żywo wobec normalnego sprintu | A (projekt, treść, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-04` | `live-ops-designer` | `ue-designops-live-event-gdd` | Wskaż | Sprawdzenie nagród w GDD jednego wydarzenia na żywo | A (projekt, treść, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-live-ops-designer-05` | `live-ops-designer` | `ue-designops-season-cadence` | Spisz | Spisanie kalendarza i rytmu dropów jednego sezonu | A (projekt, treść, UX) | [live-ops-designer.md](live-ops-designer.md) |
| `P-localization-lead-01` | `localization-lead` | `localize` | Wydziel | Wydzielenie twardo zapisanych tekstów i stanu zamrożenia | A (projekt, treść, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-02` | `localization-lead` | `ue-ui-localization-gather` | Zweryfikuj | Sprawdzenie jednego przebiegu zbierania tekstu UI | A (projekt, treść, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-03` | `localization-lead` | `ue-ui-string-tables` | Sprawdź | Kontrola tekstów UI w FText i tabelach stringów | A (projekt, treść, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-04` | `localization-lead` | `ue-cine-dialogue-subtitles` | Spisz | Sprawdzenie tekstu dialogu na osi jednego sekwensera | A (projekt, treść, UX) | [localization-lead.md](localization-lead.md) |
| `P-localization-lead-05` | `localization-lead` | `ue-audio-subtitles` | Porównaj | Porównanie napisów dźwięku z przygotowaniem locale | A (projekt, treść, UX) | [localization-lead.md](localization-lead.md) |
| `P-narrative-director-01` | `narrative-director` | `lore-guard` | Sprawdź | Straż wiedzy dla jednego istniejącego zapisu | A (projekt, treść, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-02` | `narrative-director` | `consistency-check` | Porównaj | Porównanie dwóch dokumentów pod kątem sprzeczności opowieści | A (projekt, treść, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-03` | `narrative-director` | `disc-dialogue-systems` | Oceń | Ocena architektury jednego istniejącego drzewa dialogu | A (projekt, treść, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-04` | `narrative-director` | `team-narrative` | Ułóż | Ułożenie koordynacji zespołu narracji dla jednej sceny | A (projekt, treść, UX) | [narrative-director.md](narrative-director.md) |
| `P-narrative-director-05` | `narrative-director` | `ue-cine-sequencer-authoring` | Sprawdź | Sprawdzenie struktury jednej sekwencji fabularnej | A (projekt, treść, UX) | [narrative-director.md](narrative-director.md) |
| `P-producer-01` | `producer` | `sprint-plan` | Ułóż | Ułożenie planu sprintu z istniejącego kamienia milowego | A (projekt, treść, UX) | [producer.md](producer.md) |
| `P-producer-02` | `producer` | `scope-check` | Wskaż | Wskazanie rozrostu zakresu we wskazanym wycinku | A (projekt, treść, UX) | [producer.md](producer.md) |
| `P-producer-03` | `producer` | `estimate` | Oszacuj | Oszacowanie wysiłku jednego wskazanego zadania | A (projekt, treść, UX) | [producer.md](producer.md) |
| `P-producer-04` | `producer` | `milestone-review` | Oceń | Przegląd postępu jednego kamienia milowego | A (projekt, treść, UX) | [producer.md](producer.md) |
| `P-producer-05` | `producer` | `gate-check` | Zweryfikuj | Sprawdzenie gotowości przejścia jednej fazy | A (projekt, treść, UX) | [producer.md](producer.md) |
| `P-release-manager-01` | `release-manager` | `release-checklist` | Oznacz | Przegląd listy przed wydaniem jednego kandydata | A (projekt, treść, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-02` | `release-manager` | `changelog` | Spisz | Sporządzenie changelogu jednego wydania z istniejących źródeł | A (projekt, treść, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-03` | `release-manager` | `patch-notes` | Przełóż | Przygotowanie noty dla gracza z changelogu wydania | A (projekt, treść, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-04` | `release-manager` | `ue-build-package` | Zweryfikuj | Sprawdzenie istniejącego przebiegu budowy, cooka albo pakietu | A (projekt, treść, UX) | [release-manager.md](release-manager.md) |
| `P-release-manager-05` | `release-manager` | `ue-platform-targets` | Sprawdź | Sprawdzenie ustawień jednej platformy docelowej | A (projekt, treść, UX) | [release-manager.md](release-manager.md) |
| `P-sound-designer-01` | `sound-designer` | `ue-audio-metasound-assets` | Oznacz | Klasyfikacja jednego istniejącego assetu MetaSound | A (projekt, treść, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-02` | `sound-designer` | `ue-audio-import-wav` | Zweryfikuj | Sprawdzenie importu jednego pliku WAV do SoundWave | A (projekt, treść, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-03` | `sound-designer` | `ue-audio-submix-spatial` | Sprawdź | Sprawdzenie submiksu, przestrzenności i tłumienia jednego dźwięku | A (projekt, treść, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-04` | `sound-designer` | `ue-audio-concurrency-voices` | Porównaj | Kontrola limitu współbieżności jednego eventy dźwięku | A (projekt, treść, UX) | [sound-designer.md](sound-designer.md) |
| `P-sound-designer-05` | `sound-designer` | `ue-weather-audio-and-gameplay-hooks` | Spisz | Spisanie haków pogody do jednego zestawu dźwięków | A (projekt, treść, UX) | [sound-designer.md](sound-designer.md) |
| `P-systems-designer-01` | `systems-designer` | `design-system` | Doprecyzuj | Doprecyzowanie wzorów jednego podsystemu w GDD | A (projekt, treść, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-02` | `systems-designer` | `balance-check` | Wskaż | Poszukiwanie złamanych progresji w istniejących wzorach | A (projekt, treść, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-03` | `systems-designer` | `map-systems` | Zmapuj | Zmapowanie zależności jednego wycinka systemów | A (projekt, treść, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-04` | `systems-designer` | `disc-save-systems` | Ustal | Ustalenie, co jeden system ma zapisywać w zapisie gry | A (projekt, treść, UX) | [systems-designer.md](systems-designer.md) |
| `P-systems-designer-05` | `systems-designer` | `ue-learning-agents-rewards-completions` | Sprawdź | Sprawdzenie nagród i zakończeń epizodu Learning Agents | A (projekt, treść, UX) | [systems-designer.md](systems-designer.md) |
| `P-ue-umg-specialist-01` | `ue-umg-specialist` | `ue-umg-commonui` | Przejrzyj | Przegląd stosu aktywowalnych widżetów CommonUI | A (projekt, treść, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-02` | `ue-umg-specialist` | `ue-ui-commonui-actions` | Zweryfikuj | Dowód wiązania akcji CommonUI w jednym widżecie | A (projekt, treść, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-03` | `ue-umg-specialist` | `ue-ui-mvvm` | Sprawdź | Sprawdzenie wiązania MVVM jednego widżetu UMG | A (projekt, treść, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-04` | `ue-umg-specialist` | `ue-ui-widget-invalidation` | Oceń | Kontrola invalidacji jednego widżetu | A (projekt, treść, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ue-umg-specialist-05` | `ue-umg-specialist` | `disc-game-ui-ux` | Sprawdź | Sprawdzenie kotwic i bezpiecznego obszaru jednego HUD-u | A (projekt, treść, UX) | [ue-umg-specialist.md](ue-umg-specialist.md) |
| `P-ui-programmer-01` | `ui-programmer` | `ue-enhanced-input` | Sprawdź | Sprawdzenie współdziałania Enhanced Input z jednym ekranem UI | A (projekt, treść, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-02` | `ui-programmer` | `ue-ui-mvvm` | Zweryfikuj | Kontrola widoku-modelu C++ albo Blueprint jednego ekranu | A (projekt, treść, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-03` | `ui-programmer` | `ue-ui-string-tables` | Wydziel | Wydzielenie twardych napisów z jednego ekranu do FText | A (projekt, treść, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-04` | `ui-programmer` | `ue-ui-perf-budgets` | Porównaj | Porównanie jednego ekranu z zapisanym budżetem UI | A (projekt, treść, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ui-programmer-05` | `ui-programmer` | `ue-core-types-and-containers` | Oznacz | Kontrola wyboru FText, FString i FName w jednym pliku UI | A (projekt, treść, UX) | [ui-programmer.md](ui-programmer.md) |
| `P-ux-designer-01` | `ux-designer` | `ux-design` | Doprecyzuj | Doprecyzowanie specyfikacji UX jednego ekranu albo przepływu | A (projekt, treść, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-02` | `ux-designer` | `ux-review` | Oceń | Ocena gotowości jednej specyfikacji UX albo HUD-u | A (projekt, treść, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-03` | `ux-designer` | `disc-input-systems` | Przejrzyj | Przegląd mapy akcji i ponownego przypisania jednego schematu | A (projekt, treść, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-04` | `ux-designer` | `playtest-report` | Wydziel | Wydzielenie wniosków UX z jednego playtestu | A (projekt, treść, UX) | [ux-designer.md](ux-designer.md) |
| `P-ux-designer-05` | `ux-designer` | `ue-ui-accessibility-hud` | Sprawdź | Sprawdzenie czytelności jednego HUD-u pod kątem widzenia barw i napisów | A (projekt, treść, UX) | [ux-designer.md](ux-designer.md) |
| `P-world-builder-01` | `world-builder` | `lore-guard` | Sprawdź | Straż wiedzy dla jednego zapisu geografii albo frakcji | A (projekt, treść, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-02` | `world-builder` | `ue-landscape-and-foliage` | Zmierz | Granice niszy terenu względem siatki World Partition | A (projekt, treść, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-03` | `world-builder` | `ue-pcg-density-biomes` | Oceń | Ocena gęstości i filtrów jednego grafu biomu PCG | A (projekt, treść, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-04` | `world-builder` | `ue-sky-time-of-day` | Sprawdź | Sprawdzenie natywnego cyklu dnia na istniejącej mapie | A (projekt, treść, UX) | [world-builder.md](world-builder.md) |
| `P-world-builder-05` | `world-builder` | `ue-mesh-terrain` | Ustal | Ocena, czy wskazany teren może użyć Mesh Terrain | A (projekt, treść, UX) | [world-builder.md](world-builder.md) |
| `P-writer-01` | `writer` | `lore-guard` | Sprawdź | Straż wiedzy dla jednego istniejącego tekstu dla gracza | A (projekt, treść, UX) | [writer.md](writer.md) |
| `P-writer-02` | `writer` | `disc-dialogue-systems` | Przejrzyj | Przegląd jednej istniejącej rozmowy i jej identyfikatorów | A (projekt, treść, UX) | [writer.md](writer.md) |
| `P-writer-03` | `writer` | `ue-ui-string-tables` | Spisz | Spisanie opisów z jednej tabeli stringów albo widżetu | A (projekt, treść, UX) | [writer.md](writer.md) |
| `P-writer-04` | `writer` | `localize` | Wydziel | Wydzielenie tekstów pisarza do zamrożenia stringów | A (projekt, treść, UX) | [writer.md](writer.md) |
| `P-writer-05` | `writer` | `ue-cine-dialogue-subtitles` | Spisz | Spisanie kwestii z osi jednej sekwencji dialogowej | A (projekt, treść, UX) | [writer.md](writer.md) |
| `ai-programmer-01` | `ai-programmer` | `ue-behavior-trees` | Zweryfikuj |  | B (programowanie, technika) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-02` | `ai-programmer` | `ue-cpp-state-trees` | Porównaj |  | B (programowanie, technika) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-03` | `ai-programmer` | `ue-smart-objects` | Wypisz |  | B (programowanie, technika) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-04` | `ai-programmer` | `npc-ai-engineer` | Potwierdź |  | B (programowanie, technika) | [ai-programmer.md](ai-programmer.md) |
| `ai-programmer-05` | `ai-programmer` | `ue-mass-ai` | Oznacz |  | B (programowanie, technika) | [ai-programmer.md](ai-programmer.md) |
| `analytics-engineer-01` | `analytics-engineer` | `playtest-report` | Ułóż |  | B (programowanie, technika) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-02` | `analytics-engineer` | `playtest-report` | Oznacz |  | B (programowanie, technika) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-03` | `analytics-engineer` | `team-live-ops` | Wypisz |  | B (programowanie, technika) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-04` | `analytics-engineer` | `team-live-ops` | Rozdziel |  | B (programowanie, technika) | [analytics-engineer.md](analytics-engineer.md) |
| `analytics-engineer-05` | `analytics-engineer` | `playtest-report` | Zestaw |  | B (programowanie, technika) | [analytics-engineer.md](analytics-engineer.md) |
| `devops-engineer-01` | `devops-engineer` | `ue-headless-tests` | Zweryfikuj |  | B (programowanie, technika) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-02` | `devops-engineer` | `toolchain-check` | Sporządź |  | B (programowanie, technika) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-03` | `devops-engineer` | `ue-build-package` | Wypisz |  | B (programowanie, technika) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-04` | `devops-engineer` | `safe-delete` | Potwierdź |  | B (programowanie, technika) | [devops-engineer.md](devops-engineer.md) |
| `devops-engineer-05` | `devops-engineer` | `ue-source-control` | Sprawdź |  | B (programowanie, technika) | [devops-engineer.md](devops-engineer.md) |
| `engine-programmer-01` | `engine-programmer` | `ue-cpp-module-build-system` | Zweryfikuj |  | B (programowanie, technika) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-02` | `engine-programmer` | `ue-logging-and-assertions` | Zestaw |  | B (programowanie, technika) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-03` | `engine-programmer` | `ue-physics-chaos` | Porównaj |  | B (programowanie, technika) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-04` | `engine-programmer` | `ue-navigating-engine-source` | Wypisz |  | B (programowanie, technika) | [engine-programmer.md](engine-programmer.md) |
| `engine-programmer-05` | `engine-programmer` | `ue-cpp-async-threading` | Oznacz |  | B (programowanie, technika) | [engine-programmer.md](engine-programmer.md) |
| `gameplay-programmer-01` | `gameplay-programmer` | `ue-enhanced-input` | Zweryfikuj |  | B (programowanie, technika) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-02` | `gameplay-programmer` | `ue-cpp-gameplay-tags-messaging` | Potwierdź |  | B (programowanie, technika) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-03` | `gameplay-programmer` | `ue-subsystems` | Wypisz |  | B (programowanie, technika) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-04` | `gameplay-programmer` | `ue-debugging-techniques` | Zestaw |  | B (programowanie, technika) | [gameplay-programmer.md](gameplay-programmer.md) |
| `gameplay-programmer-05` | `gameplay-programmer` | `ue-cpp-savegames` | Oznacz |  | B (programowanie, technika) | [gameplay-programmer.md](gameplay-programmer.md) |
| `lead-programmer-01` | `lead-programmer` | `story-done` | Zweryfikuj |  | B (programowanie, technika) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-02` | `lead-programmer` | `code-review` | Ułóż |  | B (programowanie, technika) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-03` | `lead-programmer` | `ue-cpp-conventions` | Porównaj |  | B (programowanie, technika) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-04` | `lead-programmer` | `tech-debt` | Wypisz |  | B (programowanie, technika) | [lead-programmer.md](lead-programmer.md) |
| `lead-programmer-05` | `lead-programmer` | `ue5-cpp-programmer` | Potwierdź |  | B (programowanie, technika) | [lead-programmer.md](lead-programmer.md) |
| `network-programmer-01` | `network-programmer` | `ue-iris-replication` | Zweryfikuj |  | B (programowanie, technika) | [network-programmer.md](network-programmer.md) |
| `network-programmer-02` | `network-programmer` | `ue-replication-audit` | Ułóż |  | B (programowanie, technika) | [network-programmer.md](network-programmer.md) |
| `network-programmer-03` | `network-programmer` | `ue-mover` | Oznacz |  | B (programowanie, technika) | [network-programmer.md](network-programmer.md) |
| `network-programmer-04` | `network-programmer` | `ue-debugging-techniques` | Wypisz |  | B (programowanie, technika) | [network-programmer.md](network-programmer.md) |
| `network-programmer-05` | `network-programmer` | `security-audit` | Zestaw |  | B (programowanie, technika) | [network-programmer.md](network-programmer.md) |
| `performance-analyst-01` | `performance-analyst` | `perf-profile` | Potwierdź |  | B (programowanie, technika) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-02` | `performance-analyst` | `ue-insights-profile` | Wypisz |  | B (programowanie, technika) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-03` | `performance-analyst` | `world-optimization` | Oznacz |  | B (programowanie, technika) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-04` | `performance-analyst` | `disc-performance-optimization` | Porównaj |  | B (programowanie, technika) | [performance-analyst.md](performance-analyst.md) |
| `performance-analyst-05` | `performance-analyst` | `ue-sky-weather-performance` | Zestaw |  | B (programowanie, technika) | [performance-analyst.md](performance-analyst.md) |
| `prototyper-01` | `prototyper` | `prototype` | Ułóż |  | B (programowanie, technika) | [prototyper.md](prototyper.md) |
| `prototyper-02` | `prototyper` | `wf-prototype-fast` | Wypisz |  | B (programowanie, technika) | [prototyper.md](prototyper.md) |
| `prototyper-03` | `prototyper` | `vertical-slice` | Oznacz |  | B (programowanie, technika) | [prototyper.md](prototyper.md) |
| `prototyper-04` | `prototyper` | `wf-game-jam` | Porównaj |  | B (programowanie, technika) | [prototyper.md](prototyper.md) |
| `prototyper-05` | `prototyper` | `prototype` | Potwierdź |  | B (programowanie, technika) | [prototyper.md](prototyper.md) |
| `qa-lead-01` | `qa-lead` | `ue-headless-tests` | Zestaw |  | B (programowanie, technika) | [qa-lead.md](qa-lead.md) |
| `qa-lead-02` | `qa-lead` | `ue-automation-tests` | Wypisz |  | B (programowanie, technika) | [qa-lead.md](qa-lead.md) |
| `qa-lead-03` | `qa-lead` | `test-flakiness` | Ułóż |  | B (programowanie, technika) | [qa-lead.md](qa-lead.md) |
| `qa-lead-04` | `qa-lead` | `soak-test` | Oznacz |  | B (programowanie, technika) | [qa-lead.md](qa-lead.md) |
| `qa-lead-05` | `qa-lead` | `qa-plan` | Sporządź |  | B (programowanie, technika) | [qa-lead.md](qa-lead.md) |
| `qa-tester-01` | `qa-tester` | `smoke-check` | Wypisz |  | B (programowanie, technika) | [qa-tester.md](qa-tester.md) |
| `qa-tester-02` | `qa-tester` | `bug-report` | Ułóż |  | B (programowanie, technika) | [qa-tester.md](qa-tester.md) |
| `qa-tester-03` | `qa-tester` | `ue-headless-tests` | Potwierdź |  | B (programowanie, technika) | [qa-tester.md](qa-tester.md) |
| `qa-tester-04` | `qa-tester` | `test-helpers` | Zestaw |  | B (programowanie, technika) | [qa-tester.md](qa-tester.md) |
| `qa-tester-05` | `qa-tester` | `regression-suite` | Oznacz |  | B (programowanie, technika) | [qa-tester.md](qa-tester.md) |
| `security-engineer-01` | `security-engineer` | `security-audit` | Przeszukaj |  | B (programowanie, technika) | [security-engineer.md](security-engineer.md) |
| `security-engineer-02` | `security-engineer` | `security-audit` | Oznacz |  | B (programowanie, technika) | [security-engineer.md](security-engineer.md) |
| `security-engineer-03` | `security-engineer` | `security-audit` | Zweryfikuj |  | B (programowanie, technika) | [security-engineer.md](security-engineer.md) |
| `security-engineer-04` | `security-engineer` | `security-audit` | Wypisz |  | B (programowanie, technika) | [security-engineer.md](security-engineer.md) |
| `security-engineer-05` | `security-engineer` | `security-audit` | Porównaj |  | B (programowanie, technika) | [security-engineer.md](security-engineer.md) |
| `technical-artist-01` | `technical-artist` | `ue-movie-render-graph` | Zweryfikuj |  | B (programowanie, technika) | [technical-artist.md](technical-artist.md) |
| `technical-artist-02` | `technical-artist` | `ue-master-material-authoring` | Wypisz |  | B (programowanie, technika) | [technical-artist.md](technical-artist.md) |
| `technical-artist-03` | `technical-artist` | `ue-import-interchange` | Porównaj |  | B (programowanie, technika) | [technical-artist.md](technical-artist.md) |
| `technical-artist-04` | `technical-artist` | `asset-audit` | Ułóż |  | B (programowanie, technika) | [technical-artist.md](technical-artist.md) |
| `technical-artist-05` | `technical-artist` | `ue-niagara-vfx` | Oznacz |  | B (programowanie, technika) | [technical-artist.md](technical-artist.md) |
| `technical-director-01` | `technical-director` | `setup-engine` | Zweryfikuj |  | B (programowanie, technika) | [technical-director.md](technical-director.md) |
| `technical-director-02` | `technical-director` | `architecture-review` | Sporządź |  | B (programowanie, technika) | [technical-director.md](technical-director.md) |
| `technical-director-03` | `technical-director` | `architecture-decision` | Wypisz |  | B (programowanie, technika) | [technical-director.md](technical-director.md) |
| `technical-director-04` | `technical-director` | `create-architecture` | Oznacz |  | B (programowanie, technika) | [technical-director.md](technical-director.md) |
| `technical-director-05` | `technical-director` | `ue-platform-targets` | Porównaj |  | B (programowanie, technika) | [technical-director.md](technical-director.md) |
| `tools-programmer-01` | `tools-programmer` | `ue-editor-bridge-574` | Potwierdź |  | B (programowanie, technika) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-02` | `tools-programmer` | `ue-unreal-mcp` | Oznacz |  | B (programowanie, technika) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-03` | `tools-programmer` | `ue-pie-python` | Wypisz |  | B (programowanie, technika) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-04` | `tools-programmer` | `ue-plugin-dev` | Zestaw |  | B (programowanie, technika) | [tools-programmer.md](tools-programmer.md) |
| `tools-programmer-05` | `tools-programmer` | `skill-improve` | Ułóż |  | B (programowanie, technika) | [tools-programmer.md](tools-programmer.md) |
| `ue-blueprint-specialist-01` | `ue-blueprint-specialist` | `ue5-blueprint-specialist` | Zweryfikuj |  | B (programowanie, technika) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-02` | `ue-blueprint-specialist` | `ue5-blueprint-specialist` | Oznacz |  | B (programowanie, technika) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-03` | `ue-blueprint-specialist` | `ue-bp-cpp-boundary` | Rozdziel |  | B (programowanie, technika) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-04` | `ue-blueprint-specialist` | `ue-bp-cpp-boundary` | Wypisz |  | B (programowanie, technika) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-blueprint-specialist-05` | `ue-blueprint-specialist` | `ue5-blueprint-specialist` | Potwierdź |  | B (programowanie, technika) | [ue-blueprint-specialist.md](ue-blueprint-specialist.md) |
| `ue-gas-specialist-01` | `ue-gas-specialist` | `ue-gas-setup` | Zweryfikuj |  | B (programowanie, technika) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-02` | `ue-gas-specialist` | `ue-gas-setup` | Oznacz |  | B (programowanie, technika) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-03` | `ue-gas-specialist` | `ue-gas-setup` | Porównaj |  | B (programowanie, technika) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-04` | `ue-gas-specialist` | `ue-behavior-trees` | Rozdziel |  | B (programowanie, technika) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-gas-specialist-05` | `ue-gas-specialist` | `ue-gas-setup` | Potwierdź |  | B (programowanie, technika) | [ue-gas-specialist.md](ue-gas-specialist.md) |
| `ue-replication-specialist-01` | `ue-replication-specialist` | `ue-replication-audit` | Sporządź |  | B (programowanie, technika) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-02` | `ue-replication-specialist` | `ue-replication-audit` | Oznacz |  | B (programowanie, technika) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-03` | `ue-replication-specialist` | `ue-iris-replication` | Porównaj |  | B (programowanie, technika) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-04` | `ue-replication-specialist` | `ue-iris-replication` | Zweryfikuj |  | B (programowanie, technika) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `ue-replication-specialist-05` | `ue-replication-specialist` | `ue-replication-audit` | Wypisz |  | B (programowanie, technika) | [ue-replication-specialist.md](ue-replication-specialist.md) |
| `unreal-specialist-01` | `unreal-specialist` | `ue-cpp-project-context` | Ułóż |  | B (programowanie, technika) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-02` | `unreal-specialist` | `ue5-cpp-programmer` | Zweryfikuj |  | B (programowanie, technika) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-03` | `unreal-specialist` | `setup-engine` | Potwierdź |  | B (programowanie, technika) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-04` | `unreal-specialist` | `ue-build-package` | Oznacz |  | B (programowanie, technika) | [unreal-specialist.md](unreal-specialist.md) |
| `unreal-specialist-05` | `unreal-specialist` | `ue-navigating-engine-source` | Zlokalizuj |  | B (programowanie, technika) | [unreal-specialist.md](unreal-specialist.md) |
| `wugiel-01` | `wugiel` | `wugiel-testing-protocol` | Sporządź |  | B (programowanie, technika) | [wugiel.md](wugiel.md) |
| `wugiel-02` | `wugiel` | `wugiel-testing-protocol` | Wypisz |  | B (programowanie, technika) | [wugiel.md](wugiel.md) |
| `wugiel-03` | `wugiel` | `wugiel-testing-protocol` | Potwierdź |  | B (programowanie, technika) | [wugiel.md](wugiel.md) |
| `wugiel-04` | `wugiel` | `wugiel-testing-protocol` | Oznacz |  | B (programowanie, technika) | [wugiel.md](wugiel.md) |
| `wugiel-05` | `wugiel` | `wugiel-testing-protocol` | Zestaw |  | B (programowanie, technika) | [wugiel.md](wugiel.md) |

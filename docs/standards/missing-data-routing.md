# Obsługa braków danych: kierowanie przez producenta — standard PRO

Zasada: **brak danych nigdy nie jest zgadywany.** Agent, który napotka brak, zapisuje lukę (`/gap-fill` → `production/gaps/GAP-NNN-*`), a `producer` kieruje ją do właściciela i wskazuje następny krok. Mechanika: `docs/TEAM-SYSTEM-SPEC.md` (gaps, sekcja 11; toolchain, sekcja 17). Decyzja o uzupełnieniu należy do użytkownika; niczego nie generuj „z powietrza”.

## Brak programu do tworzenia zasobu → toolchain
Jeśli brakuje **programu** (Blender, Substance, Maya, Reaper, Krita...) albo logowania w nim, agent uruchamia `python tools/toolchain.py require --agent <agent> --category <kategoria> --notify`: kod 3 = nie podejmuje pracy, GAP + wpis w inboxie producenta. Producent wykonuje `/toolchain-setup` (wybór programu — płatny czy darmowy bez znaczenia — przypisanie agentów, zalogowanie i potwierdzenie `login-confirm`). Reguła: `.claude/rules/toolchain-protocol.md`.

## Tabela kierowania
| Czego brakuje | Właściciel | Następny krok (producent wskazuje użytkownikowi) |
|---|---|---|
| Program/logowanie do tworzenia zasobów | `producer` | `/toolchain-setup`, `toolchain.py report` |
| Model/animacja 3D, tekstura, ikona | `art-director` → `technical-artist` | `toolchain.py require` → specyfikacja (`/asset-spec`) → użytkownik dostarcza źródło → eksport z DCC wg sekcji poniżej → `/ue-asset-pipeline` → `/asset-audit` |
| Dźwięk / muzyka | `audio-director` → `sound-designer` | `toolchain.py require` (audio/music); `/asset-spec` dla audio; `/ue-metasounds`; źródło i licencja od użytkownika |
| Tekst, dialog, lokalizacja | `writer` / `localization-lead` | źródło tekstu od użytkownika; `/localize` |
| Wartości balansu, ekonomia | `economy-designer` / `systems-designer` | `/balance-check`; dane z playtestów (`/playtest-report`) |
| Budżety wydajności | `technical-director` | `/setup-engine` (ustawienie `performance.*`), `docs/standards/performance-budgets.md` |
| Specyfikacja systemu (GDD) | `game-designer` | `/design-system` lub `/quick-design` |
| Licencja pluginu/zasobu nieznana | `security-engineer` | nie używać; ustalić licencję; wpis w `docs/THIRD_PARTY_INVENTORY.md` |
| Konfiguracja pakowania, certyfikaty, klucze platform | `release-manager` / `devops-engineer` | użytkownik ustawia Project Settings → Packaging i konta platform; sekretów nie commitujemy; `/ue-build-package` |
| Dane telemetryczne / live-ops | `analytics-engineer` | definicja zdarzeń w `design/`; zgoda i prywatność przed wdrożeniem |

## Blender / Maya → Unreal (kroki, gdy brakuje poprawnego zasobu 3D)
Weryfikacja: opcje importu i formaty sprawdź w dokumentacji UE 5.7 i w edytorze (Interchange / FBX import dialog); poniższa lista to kolejność kroków, nie wartości liczbowe. Producent przekazuje ją autorowi zasobu.
1. Eksportuj z programu DCC do **FBX** (najbardziej rozpowszechniony format dla UE) albo **glTF 2.0** (import przez Interchange — potwierdź dostępność formatu w edytorze 5.7).
2. Ustal z `technical-artist` jednostki i skalę (UE: centymetry), oś w górę i konwencję nazw (prefiksy `SM_`, `SK_`, `T_`, `M_` itd. wg `/asset-spec`).
3. Szkielet i animacje: jeden szkielet na rodzinę postaci; animacje jako osobne klipy.
4. Tekstury: rozdzielczość potęgi dwójki, kanały PBR wg przyjętej konwencji (np. ORM) — z `/asset-spec`.
5. Importuj do `Content/` w katalogu przewidzianym w specyfikacji (kopia robocza w `SourceArt/`, źródła nie nadpisuj), sprawdź skalę, kolizje, LOD/Nanite, materiały; potem `/asset-audit`.
6. Zapisz proweniencję (źródło, narzędzie, wersja, licencja) i blokadę VCS dla `.uasset` (`/ue-source-control`).

Narzędzia DCC/generatory/MCP używaj wyłącznie po jawnej zgodzie użytkownika i po `toolchain.py require` = 0.

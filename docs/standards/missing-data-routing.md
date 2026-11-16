# Obsługa braków danych: kierowanie przez producenta — standard PRO

Zasada: **brak danych nigdy nie jest zgadywany.** Agent, który napotka brak, zapisuje lukę (`/gap-fill` → `production/gaps/GAP-NNN-*`), a `producer` kieruje ją do właściciela i wskazuje następny krok. Mechanika luk: `docs/TEAM-SYSTEM-SPEC.md` (§ gaps). Decyzja o uzupełnieniu należy do użytkownika; niczego nie generuj „z powietrza”.

## Tabela kierowania
| Czego brakuje | Właściciel | Następny krok (producent wskazuje użytkownikowi) |
|---|---|---|
| Model/animacja 3D, tekstura, ikona | `art-director` → `technical-artist` → `godot-asset-pipeline-specialist` | specyfikacja (`/asset-spec`) → użytkownik dostarcza źródło → eksport z DCC wg sekcji „Blender → Godot” poniżej → `/asset-audit` |
| Dźwięk / muzyka | `audio-director` → `sound-designer` | `/asset-spec` dla audio; źródło i licencja od użytkownika |
| Tekst, dialog, lokalizacja | `writer` / `localization-lead` | źródło tekstu od użytkownika; `/localize` |
| Wartości balansu, ekonomia | `economy-designer` / `systems-designer` | `/balance-check`; dane z playtestów (`/playtest-report`) |
| Budżety wydajności | `technical-director` | `/setup-engine` (ustawienie `performance.*`), `docs/standards/performance-budgets.md` |
| Specyfikacja systemu (GDD) | `game-designer` | `/design-system` lub `/quick-design` |
| Licencja dodatku/zasobu nieznana | `security-engineer` | nie używać; ustalić licencję; wpis w `docs/THIRD_PARTY_INVENTORY.md` |
| Preset eksportu, certyfikaty, klucze | `godot-build-export-engineer` | użytkownik tworzy preset w edytorze (Project → Export); sekretów nie commitujemy |
| Dane telemetryczne / live-ops | `analytics-engineer` | definicja zdarzeń w `design/`; zgoda i prywatność przed wdrożeniem |

## Blender → Godot (kroki, gdy brakuje poprawnego zasobu 3D)
Źródło: dokumentacja Godot 4.6 „Available 3D formats” — https://docs.godotengine.org/en/4.6/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html (sprawdzone dla wersji 4.6, 2026-10-18). Producent przekazuje autorowi zasobu tę listę; wymagane wartości (skala, osie, nazwy) potwierdź w dokumentacji i ustawieniach projektu.
1. Eksportuj z Blendera do **glTF 2.0** (format zalecany przez dokumentację Godot). Wariant `.glb` (binarny, mniejszy, tekstury w środku) wystarcza, chyba że potrzebne są osobne tekstury albo tekstowy opis sceny do przeglądu w VCS (`.gltf` + `.bin` + tekstury).
2. Gdy model ma blend shapes (shape keys / morph targets): w eksporcie glTF ustaw `Data > Armature > Export Deformation Bones Only` na **Enabled** (ostrzeżenie w dokumentacji).
3. Respektuj konwencje kierunków osi 3D i uwagi „Model export considerations” (osobna sekcja tej strony).
4. Typy węzłów można wymusić sufiksami nazw w DCC (np. `-col`, `-convcol`, `-colonly` dla kolizji, `-navmesh`, `-loop`/`-cycle` dla animacji, `-noimp` do pominięcia) — lista w sekcji „Node type customization using name suffixes”.
5. Wrzuć plik do `assets/` (kopia robocza, nie nadpisuj źródła), otwórz Import dock / Advanced Import Settings, zweryfikuj skalę, materiały, kolizje; potem `/asset-audit`.
6. Zapisz proweniencję (źródło, narzędzie, wersja, licencja) — `.claude/rules/toolchain-protocol.md`.

Narzędzia DCC/generatory/MCP: tylko programy podpięte przez producenta w rejestrze (`production/toolchain.json`, `/toolchain-setup`); agent bez statusu `ready` nie zaczyna pracy, zapisuje lukę i woła producenta (`.claude/rules/toolchain-protocol.md`). W tabeli powyżej „następny krok” dla zasobów 2D/3D/audio zaczyna się od `python tools/toolchain.py require`.

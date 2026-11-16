# Spec: ue-skeletal-editor-blendshapes (skill wiedzy UE 5.7/5.8)

Skill wiedzy napisany 2026-11-16 wyłącznie z oficjalnej dokumentacji i release notes Epic (dev.epicgames.com). Pokrycie funkcji: `docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md`.

## Kontrakt
- `user-invocable: false`; `allowed-tools: Read, Glob, Grep` (skill niczego nie zapisuje).
- Frontmatter: `name: ue-skeletal-editor-blendshapes`, `description`, `owners`, `engine-pin: "Unreal Engine 5.7.4 and 5.8.4"`.
- Sekcja "Availability per engine pin" podaje status dla UE 5.7.4 i UE 5.8.4 (Experimental / Beta / Production) oraz wtyczki.
- Kroki tylko-5.8 na pinie 5.7 są raportowane jako `NOT ASSESSED`.
- Każde twierdzenie ma wersjonowany link (`application_version=5.7` lub `5.8`); brak faktu w dokumentacji = `NOT SOURCEABLE`.
- Włączenie wtyczki / zmiana configu: blokada `tools/locks.py` i pytanie "May I write this to [path]?".
- Werdykt: PASS / CONCERNS / FAIL / NOT ASSESSED. Skill nie zatwierdza PROJECT_TRUTH i nie dodaje mechaniki, assetu ani lore.

## Przypadki testowe
1. Projekt na pinie 5.7 lub 5.8: skill prowadzi przez Workflow i kończy werdyktem z dowodem.
2. Projekt na pinie 5.7 i krok oznaczony jako 5.8: oczekiwane `NOT ASSESSED` dla tego kroku.
3. Prośba o włączenie wtyczki bez zgody: oczekiwane pytanie "May I write" i brak zapisu.
4. Pytanie o CVar/API spoza dokumentacji Epic: oczekiwane `NOT SOURCEABLE`, bez zgadywania.

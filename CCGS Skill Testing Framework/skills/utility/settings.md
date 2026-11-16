# Spec: /settings (konfiguracja projektu)

**Kontrakt:** Odczyt efektywnej (scalonej) konfiguracji lub zmiana wartości: `project.yaml` (zespołowa, commitowana) albo `project.local.yaml` (lokalna, w `.gitignore`). Zapis do `project.yaml` jest decyzją `schema_changes` i wymaga potwierdzenia nawet w trybie `autonomous`.

## Przypadki
1. **`/settings` (bez argumentów):** widok całości (Phase 2), bez zapisu.
2. **`/settings <klucz>`:** wartość jednego klucza (Phase 3), bez zapisu.
3. **`/settings <klucz>=<wartość>`:** zapis do `project.yaml` po zgodzie (Phase 4).
4. **`/settings --local <klucz>=<wartość>`:** zapis do `project.local.yaml` (Phase 5).
5. **Pusty klucz lub wartość (`=foo`, `key=`, także z `--local`):** nie zapisuje; pokazuje użycie (Phase 6).
6. **Nieznana forma argumentów:** użycie (Phase 6).
7. **Odmowa potwierdzenia:** plik bez zmian.
8. **Klucz `performance.*`:** zapis tylko po jawnej zgodzie; wartości budżetów pochodzą od użytkownika (`docs/standards/performance-budgets.md`).

## Kryteria statyczne
- frontmatter: `name: settings`, `user-invocable: true`, `allowed-tools` zawiera `AskUserQuestion`.
- Opisuje wszystkie cztery formy wywołania i walidację pustych operandów.

## Testy automatyczne
Brak (skill korzysta z `yaml-helper.sh`). Zachowanie w sesji **nie było testowane**.

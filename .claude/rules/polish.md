---
paths:
  - "**/*"
---

# Język i kodowanie (PL)

- **Rozmowa z użytkownikiem:** po polsku (chyba że użytkownik poprosi inaczej). Dokumenty projektu — w języku ustawionym w `project.yaml` (`language`), domyślnie angielski dla dokumentów upstream, polski dla dokumentów nakładki (`docs/`, README_GODOT_EDITION.md, dziennik).
- **Kod:** identyfikatory, nazwy plików i komentarze techniczne po angielsku. Nazwy plików i katalogów w ASCII, bez spacji w ścieżkach, które trafiają do Godota (`res://`).
- **Kodowanie:** UTF-8 (bez BOM) dla `.md`, `.gd`, `.json`, `.yaml`, `.tscn`, `.tres`. Skrypty PowerShell 5.1 zapisuj jako UTF-8 **z** BOM; w sesjach PowerShell ustaw `[Console]::OutputEncoding=[Text.UTF8Encoding]::new()`.
- **Teksty gry (PL/EN):** przez system lokalizacji Godota (`tr()`, pliki `.po`/`.csv`), nigdy na sztywno w skryptach; `/localize` obsługuje oba języki.

---
from: engine-programmer
to: technical-director,narrative-director
subject: Granica forbid design/narrative/x.md
kind: boundary
ref: IM-0001
created: 2026-11-16 19:37
status: unread
---

Werdykt: forbid
Ścieżka: design/narrative/x.md
Zadanie: -
Reguła: cpp-no-story-docs

Agent od C++ nie zmienia samodzielnie dokumentacji fabuły. Sens fabuły zostaje u narrative-director. Zmiana w kodzie, która rusza ten sens, idzie jako luka, nie jako edycja dokumentu.

Skutek dla całego projektu:
Dokument fabuły pozostaje nietknięty, więc dialog, lore i systemy, które go czytają, nie zmieniają się tym zapisem. Kod C++ może mimo to zmienić zachowanie, którego fabuła nie opisuje — rozjazd widzi kierownik techniczny, a lukę uzupełnia narrative-director, nie agent C++.

Tablica: production/impacts/_BOARD.md

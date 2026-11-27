# Pochodzenie treści / Provenance

`fx_provenance.csv` - jedna linia na zasób: ścieżka w projekcie, rodzaj (vfx/sfx), znacznik licencji, źródło,
producent, sha256, gniazdo efektu (`<zdarzenie>[.<powierzchnia>].sfx|vfx`), data skopiowania (UTC).

| Znacznik | Znaczenie | Shipping | Repozytorium CCGS |
|---|---|---|---|
| `wlasny_PP` | stworzone przez projekt (szkielet CCGS: dźwięki syntezowane, efekt `FxBurst`) | tak | tak (LFS) |
| `cc0`, `mit` | jawna licencja pozwalająca na redystrybucję | tak | tak (LFS) |
| `producent_1_1` | kopia 1:1 od producenta z licencją na użycie w grze | tak | **nie** |
| `pochodny_od_producenta` | zmieniona kopia zasobu producenta | tak | **nie** |
| `licencja_nieznana` | licencja niepotwierdzona | **nie** (blokada) | **nie** |

Zasoby spoza szkieletu trafiają tu wyłącznie przez `ue_run fx-import` (`tools/fx_import.py` w CCGS), który
czyta manifest zasobów efektów, kopiuje (nigdy nie przenosi) pliki do `SourceArt/External/` (dźwięki, importowane do
`/Game/External/Audio`; tekstury powierzchni do `SourceArt/External/surfaces/<powierzchnia>/`) lub
`Content/External/<wtyczka>/` (pliki .uasset, np. Niagara, tylko z silnika nie nowszego niż projekt) i dopisuje linię
do tego pliku. Wiersze `do_oceny` bez jawnego zdarzenia (i powierzchni) są pomijane i wypisane w
`Saved/CCGS/fx_import_report.json`; `licencja_nieznana` nie jest kopiowana. `Scripts/ccgs_licence_check.py --config Shipping` blokuje paczkę Shipping, gdy cokolwiek ma
`licencja_nieznana`.

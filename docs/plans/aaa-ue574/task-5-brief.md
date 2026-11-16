# Etap 5 — Powtarzalny import z walidacją (Interchange)
> Część planu `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (katalog główny CCGS). Obowiązują reguły R1–R8 i izolacja z pkt 1 planu: pracuj w `D:\_SCRATCH_AI\CCGS_AAA_20261107\work\`, synchronizuj na pulpit tylko przy zgodnym SHA z `BASELINE_MANIFEST.json`, bez git add/commit/reset/stash, bez `tools/wgl.py`, bez E:/I:/P.P./local bridge/ProPostacie. Werdykty i kody wyjścia: 0 PASS, 1 FAIL, 2 błąd użycia, 3 NOT ASSESSED. Każdy brak danych = BLOKADA konkretnego testu, nigdy PASS.

## Granica odpowiedzialności
Import (Interchange FBX/glTF) zachowuje i weryfikuje dane, które już są w pliku źródłowym: szkielet, wagi, LOD, sloty materiałów. NIE tworzy riga, animacji ani ABP. Braki robotów (brak ABP, KampfDog bez animacji, Combat_Robot jako ~140 siatek statycznych bez szkieletu) to praca animacyjna i riggingowa, poza tym etapem. Narzędzie ma je tylko WYKRYWAĆ i raportować.

## Źródła
Interchange Framework, UE 5.7: https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine (pipeline konfigurowalny przez BP i Python). Konkretne klasy i funkcje Pythona `unreal.*` do importu sprawdź w instalacji 5.7.4 (dokumentacja Python API lub `dir(unreal)` w edytorze fixture'u). Bez tego: BLOKADA kroku 4.

## Pliki
- Utwórz: `tools/ue_import_manifest.py`, `tools/test_ue_import_manifest.py`, `.claude/skills/ue-import-interchange/SKILL.md` (nagłówek frontmatter w stylu istniejących `ue-*`), fixtures `tools/fixtures/aaa_ue574/import_*.json`.
- Ewentualnie później: skrypt edytorowy `tools/ue_editor/import_run.py`, uruchamiany tylko w edytorze fixture'u, gdy krok 4 ustali API.

## Kontrakt manifestu importu (JSON)
`{"version":1,"items":[{"source":"<ścieżka pliku źródłowego>","sha256":"<hex>","dest":"/Game/<...>","kind":"skeletal|static|animation|texture","skeleton":"/Game/<...>|null","expect_lods":<int|null>,"nanite":"on|off|null"}]}`

## Interfejs
- `validate --manifest m.json`: schemat, istnienie źródeł, zgodność sha256, `dest` zaczyna się od `/Game/`, brak duplikatów `dest`, `kind=animation` wymaga `skeleton`. Kody 0/1/2.
- `plan --manifest m.json --state state.json` (dry-run): dla każdej pozycji `new|unchanged|changed` po sha256 względem stanu z poprzedniego importu. Niczego nie importuje.
- `diff --before listing1.json --after listing2.json`: porównanie listingów zasobów (ścieżka, rozmiar, sha256 pliku .uasset). Służy do dowodu idempotencji.

## Testy
RED/GREEN: zły sha daje 1; duplikat `dest` daje 1; animation bez skeleton daje 1; plan przy identycznym stanie daje same `unchanged`; zmiana sha daje `changed`; diff dwóch identycznych listingów daje 0 zmian.
Integracyjnie (wymaga UE, tylko fixture): import tego samego manifestu dwa razy. Po drugim imporcie diff = 0 nowych zasobów, 0 duplikatów (dopuszczalne różnice bajtów .uasset po resave zapisz jako obserwację, nie PASS). Bez UE: BLOKADA.

## Akceptacja
Testy jednostkowe zielone. Skill jasno mówi, że import nie naprawia riga ani ABP. Integracyjna idempotencja potwierdzona na fixture albo oznaczona jako BLOKADA.

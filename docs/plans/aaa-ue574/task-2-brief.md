# Etap 2 — Osobny raport kompilacji Blueprintów / ABP
> Część planu `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (katalog główny CCGS). Obowiązują reguły R1–R8 i izolacja z pkt 1 planu: pracuj w `D:\_SCRATCH_AI\CCGS_AAA_20261107\work\`, synchronizuj na pulpit tylko przy zgodnym SHA z `BASELINE_MANIFEST.json`, bez git add/commit/reset/stash, bez `tools/wgl.py`, bez E:/I:/P.P./local bridge/ProPostacie. Werdykty i kody wyjścia: 0 PASS, 1 FAIL, 2 błąd użycia, 3 NOT ASSESSED. Każdy brak danych = BLOKADA konkretnego testu, nigdy PASS.

## Cel
Czytelny raport „które Blueprinty/ABP się nie kompilują i dlaczego”, niezależny od pakowania. BuildCookRun kompiluje BP przy cooku, ale nie daje takiego raportu (luka G2). Przykład z życia: `ABP_ExampleHero` (brak szkieletu, nieistniejące funkcje Mover). Tego zasobu NIE używamy jako fixture.

## Blokada wstępna
Nazwa i flagi commandletu kompilacji BP nie są potwierdzone w żadnym źródle tej sesji. Krok 1 musi to ustalić z instalacji: `Select-String` w `<UE_ROOT>\Engine\Source\Editor\UnrealEd\` pod `Commandlet` i `CompileAllBlueprints`. Jeśli nic nie ma, etap kończy się BLOKADĄ, a skill opisuje tylko ręczną procedurę w edytorze.

## Pliki
- Utwórz: `tools/ue_bp_compile_report.py`, `tools/test_ue_bp_compile_report.py`, `tools/fixtures/aaa_ue574/bp_*.log`.
- Zmień: `.claude/skills/ue-build-package/SKILL.md` (nowy krok „1b. Blueprint compile report” przed Package).

## Interfejs
`python tools/ue_bp_compile_report.py run --uproject <p> [--ue-root] [--dry-run] [--allow-project]` oraz `parse --log <plik> [--json]`.
Wyjście parse: lista {asset, severity, message} oraz werdykt. Te same zasady silnika, ochrony i kodów co w etapie 1. Wspólną logikę (rozwiązanie silnika, ochrona ścieżki) wydziel do `tools/ue_cmd_common.py` z testem `tools/test_ue_cmd_common.py`, a etap 1 przepnij na nią z zachowaniem jego testów.

## Kroki
1. Ustal commandlet i flagi w instalacji. Wynik zapisz w rejestrze z dokładną ścieżką pliku źródłowego.
2. RED/GREEN: CLI dry-run, brak silnika, ochrona ścieżki.
3. Kalibracja na fixture: kopia fixture z etapu 1 plus JEDEN testowy BP z celowym błędem (np. wywołanie usuniętej funkcji). Logi: `bp_pass.log` i `bp_fail.log`.
4. RED/GREEN parse: lista zawiera testowy BP z severity Error; czysty log daje PASS; ucięty daje NOT ASSESSED.
5. Skill + review + synchronizacja.

## Akceptacja
Fixture z wadliwym BP = FAIL z nazwą zasobu; czysty = PASS. Uruchomienie na projekcie P.P. tylko na osobne zlecenie użytkownika, z `--allow-project`, przy zamkniętym edytorze. Pamiętaj: `-NullRHI` może mimo to zapisywać do DDC i `Saved/`.

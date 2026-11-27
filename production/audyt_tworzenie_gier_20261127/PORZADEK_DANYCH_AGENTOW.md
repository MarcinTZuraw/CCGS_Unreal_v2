# Porządek danych agentów — audyt i egzekwowanie techniczne (2026-11-27)

Cel (polecenia autora gry): agenci mają mieć poukładane dane tak, żeby nie pogmatwali sobie pracy, tylko pracowali
sukcesywnie, zgodnie ze scenariuszem podanym przez autora gry. Uzupełnienie: scenariusz jako pierwszy — bez całości
scenariusza praca nie rusza; agenci pracują w systemie, nie chaotycznie.

Podział: strona projektowa (game-designer) dostarczyła dane projektowe — `.claude/docs/scenario/scenario-pipeline.yaml`
(33 etapy w kolejności, 84 artefakty z jednym właścicielem, format `scenario_version`, szablon przekazania, specyfikacja
egzekwowania), regułę `.claude/rules/author-scenario.md` i test statyczny `tools/test_scenario_pipeline.py`.
Strona techniczna (ten dokument) dostarczyła egzekwowanie w czasie pracy: `tools/data_order.py` oraz wpięcie w
`tools/team.py`, `tools/locks.py`, `tools/step.py`, hook `.claude/hooks/data-order-brief.sh`.

## 1. Audyt — stan przed zmianą

### 1.1 Źródła prawdy

| Dane | Plik | Kto zatwierdza | Uwagi |
|---|---|---|---|
| Prawda projektu | `PROJECT_TRUTH.md` + `production/truth/approval.json` (sha256) | autor; `governance.can_approve` dopuszcza też agentów dyrekcji | obecnie niezatwierdzona (hash się nie zgadza) |
| Scenariusz autora | brak przed zmianą; teraz `design/scenario/scenario.md` + `production/truth/scenario-approval.json` | autor | pliku scenariusza jeszcze nie ma |
| Kolejność etapów | `production/stage.txt`, `set-stage.sh`, `/gate-check` | — | tylko doradczo („nothing stops the user working”) |
| Własność ścieżek | `production/team/hierarchy.json` → `owns` | — | używane tylko do wyświetlania tablicy, bez blokady zapisu |
| Granice działów | `production/team/boundaries.json` (`boundaries.py`) | — | egzekwowane w `locks.py` dla działów, nie dla pojedynczych plików |
| Przekazania | `production/handoffs/HO-*.md` (`team.py handoff`) | odbiorca | niepowiązane z etapem ani wersją scenariusza |

### 1.2 Najważniejsze ustalenia

1. **Nakładająca się własność.** 13 identycznych wzorców w `owns` miało po dwóch lub trzech właścicieli:
   `design/gdd/` (×3), `design/narrative/` (×3), `Source/`, `Source/*/Net/`, `Content/UI/`, `SourceArt/`, `design/art/`,
   `design/audio/`, `design/balance/`, `docs/architecture/`, `production/qa/`, `tests/`, `Source/*/Private/Tests/`.
   Dwóch agentów mogło legalnie pisać ten sam plik.
2. **Brak egzekwowania własności.** `owns` służyło tylko do tablicy (`board`) i README zespołu; blokady (`locks.py`)
   sprawdzały konflikt blokad i granice działów, ale nie to, czy agent jest właścicielem pliku.
3. **Etapy tylko doradcze.** `set-stage.sh` i `/gate-check` niczego nie blokowały; `step.py begin` sprawdzał STOP,
   narzędzia i blokady, ale nie kolejność etapów. Agent mógł zacząć etap, zanim powstało jego wejście.
4. **Bramki dyrektorów tylko w poleceniach.** Zatwierdzenia dyrekcji istniały jako tekst w promptach agentów.
5. **Przekazania bez etapu i wersji.** Karta przekazania nie mówiła, jaki etap zamyka, na jakiej wersji scenariusza
   powstała ani jakie artefakty przekazuje; po zmianie scenariusza nic nie wskazywało nieaktualnych kart.
6. **Brak scenariusza i znaczników wersji.** Nie było pliku scenariusza, wersji, historii zmian ani znaczników w
   artefaktach. Zmiana scenariusza nie miała jak dotrzeć do agentów.
7. **Agenci nie czytają scenariusza najpierw.** Tylko jeden plik agenta wspominał `PROJECT_TRUTH.md`; żaden z 40 nie
   kazał czytać scenariusza przed pracą.
8. **Prawda projektu zatwierdzalna przez agentów dyrekcji.** `governance.can_approve` dopuszcza dyrekcję — to stoi w
   sprzeczności z zasadą „agenci nigdy nie zatwierdzają prawdy projektu”. Nie zmieniono (decyzja autora, p. 4).
9. **Propagacja zmian tylko opisowa.** `coordination-rules.md`: „producer koordynuje” — bez mechanizmu.
10. **`production/**` w całości u producenta** w nowej mapie (łącznie z folderami audytu). Zespołowe rejestry
    (`production/team`, `handoffs`, `journal`, `locks` itd.) są pisane narzędziami kitu i są wyłączone ze sprawdzania.

## 2. Co jest teraz egzekwowane i jak

Źródło: `.claude/docs/scenario/scenario-pipeline.yaml` (tylko odczyt; właściciel — strona projektowa).
Gdy plik i `owns` z `hierarchy.json` się różnią, wygrywa plik projektowy; pozostałe różnice wypisuje
`python tools/team.py owner reconcile` i `team.py validate` (WARN).

| Sprawdzenie | Gdzie | Odmowa |
|---|---|---|
| Zapis do ścieżki danych gry tylko przez właściciela artefaktu | `locks.py acquire`, `guard`, `guard-bash` (hook `lock-guard.sh`) | `OWNERSHIP not-owner` / `unowned-path` / `ownership-conflict` |
| Żaden agent nie pisze `design/scenario/**` ani `production/truth/scenario-approval.json` | j.w. | `OWNERSHIP scenario-author-only` |
| Scenariusz jako pierwszy: żaden zapis danych gry przez agenta przed zatwierdzeniem całego scenariusza (poza własnym folderem i propozycjami; żaden tryb tego nie wyłącza) | j.w. | `OWNERSHIP scenario-first` |
| Zapis do artefaktu etapu, który jest zamknięty | j.w. | `OWNERSHIP stage-gate` |
| Każdy krok przed zatwierdzeniem całego scenariusza — każdy agent, każdy etap po `author.scenario`; przechodzą tylko kroki z `--paths` wyłącznie poza danymi gry (utrzymanie kitu) | `step.py begin` | exit 1, `stage_scenario_*` |
| Krok zamkniętego etapu (`--stage S` lub etap wynikający z `--paths`) | `step.py begin` | exit 1, `stage_<powód>` |
| Etap kolejnego kamienia milowego przed spełnieniem i podpisaniem kryteriów wyjścia poprzednich | `step.py begin`, guard | `milestone_exit` |
| Plik w dwóch artefaktach, plik danych gry bez właściciela, nieznany właściciel, etap bez jednego właściciela, wejście z późniejszego etapu, autor jako agent | `team.py validate` | ERROR |
| Przekazanie etapu na starszej wersji scenariusza, której id się zmieniły | `team.py handoff set … accepted/done` | exit 2 |
| Nieczytelny plik projektowy | wszystkie powyższe | odmowa (fail-closed) |

Etap jest otwarty, gdy: wywołujący jest właścicielem etapu (lub jego artefaktu wyjściowego); scenariusz zgadza się z
rekordem zatwierdzenia autora (sha256, `scenario_version` w formacie `SV-RRRRMMDD-NN`, zatwierdził autor, nigdy agent);
prawda projektu jest zatwierdzona; każde wejście z wcześniejszego etapu ma kartę przekazania w stanie `done`, z czterema
polami (`Stage`, `Scenario version`, `Scenario ids`, `Artifacts`) na zatwierdzonej wersji — albo na starszej, jeśli
żadna późniejsza zmiana nie dotknęła jej id (`A01` obejmuje `A01.C02.S03`, `whole` obejmuje wszystko).

Całość scenariusza (`team.py scenario check`): kontrole SCN-01..SCN-11 z bloku `scenario_completeness` pliku
projektowego (tekst znormalizowany do LF; te same werdykty co implementacja referencyjna strony projektowej — pilnuje
tego test zgodności), SCN-12 = zatwierdzenie (sha256 znormalizowanego tekstu, wersja = znacznik, zatwierdził autor).
Jedna nieudana kontrola = blokada; nie ma startu od pojedynczej sceny ani aktu. `scenario approve` odmawia przy
niekompletnym scenariuszu, wpisuje nową wersję do znacznika i do `SC-META`, sprawdza całość ponownie i dopiero liczy
sha256. Brak przełącznika: `CCGS_STAGE_MODE` usunięto, a `CCGS_OWNERSHIP_MODE` nie zdejmuje reguły scenariusza.
Zmiana scenariusza po zatwierdzeniu zamyka wszystkie etapy do ponownego zatwierdzenia; `changed_ids` oznaczają
nieaktualne artefakty i karty, a etapy zależne czekają na świeże przekazanie.

Kamienie milowe (koncepcja, preprodukcja, vertical slice, alfa, beta, release candidate, gold) i dziewięć działów z
pliku projektowego: etap kamienia N rusza dopiero, gdy spełnione są kryteria wejścia N i wszystkie kryteria wyjścia
kamienia poprzedniego. Sprawdzane typy: `stage_done`, `scenario_gate`, `exit_review` (plik przeglądu + zatwierdzenia
po kolei według `approval_chain`, najpierw szef działu), `author_signoff` (zapis tylko na polecenie autora),
`file_glob`, `glob_none_with`, `milestone_exit`. Polecenia: `team.py milestone list|check|approve|skip|signoff`.
Zatwierdzenia i podpisy są związane z wersją scenariusza — po zmianie scenariusza trzeba je powtórzyć.

Wersja scenariusza i zmiany: `team.py scenario approve --by <autor> --changed-ids …` dopisuje historię
(`production/truth/scenario-history.jsonl`), a właściciele nieaktualnych artefaktów i kart dostają wiadomość w skrzynce.
`team.py scenario stamp` zapisuje znacznik (komentarz w pierwszej linii `.md`, klucz `scenario_version` w YAML/JSON,
plik `<plik>.scenario.json` dla reszty); `team.py scenario stale [--strict]` pokazuje, co jest nieaktualne.

Na starcie każdego agenta hook `data-order-brief.sh` (SubagentStart) podaje: co czytać najpierw (scenariusz i jego
wersja, prawda projektu), własne ścieżki i stan własnych etapów. Nigdy nie blokuje.

Wyłączenia: wywołania bez tożsamości agenta (brak `agent_type`/`CCGS_AGENT`) i autor przechodzą; ścieżki kitu
(`tools/`, `.claude/`, `docs/` poza `docs/architecture/`) są sprawdzane tylko tam, gdzie mapuje je artefakt.
Brak `tools/data_order.py` w skopiowanym kicie: bez pliku projektowego narzędzia działają jak dawniej, z plikiem —
zapisy agentów są odrzucane; `team-init.py` kopiuje już `data_order.py`.
Tryby: `CCGS_OWNERSHIP_MODE=enforce|warn|off`, `CCGS_STAGE_MODE=off`, `CCGS_PIPELINE_FILE=<ścieżka>`.
Ścieżki porównywane bez rozróżniania wielkości liter (Windows), te same reguły globów co w teście projektowym
(test zgodności to pilnuje).

### 2.1 Symulacje konfliktów (testy `tools/test_data_order.py`)

| Symulacja | Wynik |
|---|---|
| Dwóch agentów na jednym artefakcie | `validate` ERROR; zapis drugiego agenta odrzucony |
| Ścieżka bez właściciela | `validate` ERROR; zapis odrzucony (`unowned-path`) |
| Etap przed swoim wejściem | `step.py begin`, `guard` i `stage check` odmawiają |
| Agent piszący scenariusz lub rekord zatwierdzenia | odmowa w `acquire`, `guard`, `guard-bash` |
| Ręcznie zmieniony rekord zatwierdzenia | `approval_invalid`, wszystkie etapy zamknięte |
| Zmiana scenariusza | nieaktualne tylko artefakty/karty z dotkniętymi id; starej karty nie da się oznaczyć `done` |

## 3. Pozostałe różnice `hierarchy.json` ↔ plik projektowy (15, WARN)

creative-director: `design/gdd/**`, `design/narrative/**`, `design/art/**`; game-designer: `design/balance/**`;
gameplay-programmer: `Source/*/Private/Tests/**`; lead-programmer: `docs/architecture/**`; qa-tester: `production/qa/**`,
`tests/**`; sound-designer: `design/audio/**`; systems-designer: `design/gdd/**`; technical-artist: `SourceArt/**`;
ue-replication-specialist: `Source/*/Net/**`; ui-programmer: `Content/UI/**`; unreal-specialist: `Source/**`;
writer: `design/narrative/**`. Wygrywa plik projektowy; poprawienie `owns` lub mapy należy do strony projektowej
i autora.

## 3a. Braki w danych projektowych (do uzupełnienia przez stronę projektową, nie wymyślane technicznie)

1. `story_status` (kryteria MS-VERTICAL_SLICE-EX-04, MS-ALPHA-EX-02, MS-BETA-EX-03): zakres opisany prozą — potrzebny
   zakres maszynowy (glob historyjek albo lista id scen). Do tego czasu kryterium nigdy nie jest spełnione.
2. `coverage` (MS-PRE_PRODUCTION-EX-23, MS-ALPHA-EX-03): reguła prozą — potrzebne wskazanie, które pole którego pliku
   niesie id scen.
3. `command` (MS-VERTICAL_SLICE-EX-05, MS-RELEASE_CANDIDATE-EX-02, -EX-03): brak formatu pliku dowodu (ścieżka, kod
   wyjścia, liczniki); bramka sama nie uruchamia buildów.
4. `exit_review`: definicja mówi o zapisie przez `team.py review`, ale przegląd w kicie ma jednego recenzenta z
   hierarchii; łańcuch zatwierdzeń zapisuje `team.py milestone approve` (production/milestones/approvals.jsonl).
   Do potwierdzenia przez stronę projektową.
5. Pominięcie kryterium opcjonalnego: „rekord producenta” zapisuje `team.py milestone skip … --by producer`.

## 4. Decyzje autora gry (nie podjęte przez agentów)


1. Zatwierdzenie prawdy projektu: `python tools/team.py truth approve --by user` (do tego czasu wszystkie etapy są zamknięte).
2. Utworzenie `design/scenario/scenario.md` z szablonu (`.claude/docs/scenario/example/scenario.example.md`) i zatwierdzenie:
   `python tools/team.py scenario approve --by user`; kolejne zmiany: `… --changed-ids A01.C02,A03 --proposals SP-0001`.
3. Rola autora pozostaje `user` (pole `scenario_spec.owner`).
4. Czy agenci dyrekcji mogą zatwierdzać prawdę projektu (`governance.can_approve`) — obecnie tak.
5. Otwarte decyzje z pliku projektowego (`open_decisions_for_author`, teraz sześć): działy w `departments.json` vs
   dziewięć działów studia; WuGieL w QA czy jako dziesiąty dział; podpis autora przy koncepcji i gold czy tylko gold;
   właściciel i etap `project.yaml`; własność historyjek; rekord zatwierdzenia scenariusza jako osobny plik czy sekcja
   prawdy projektu.
6. Folder audytu jest w `production/**`, czyli u producenta; ten raport zapisano pod blokadą z zadania technicznego
   wziętą przed wpięciem nowych reguł — kolejna zmiana raportu wymaga producenta albo autora.
7. Do zatwierdzenia scenariusza także producent nie zapisze nic w `production/**` poza rejestrami zespołu
   (`production/team`, `handoffs`, `journal` itd.) — tak działa reguła „scenariusz jako pierwszy”; czy tak ma zostać.
8. `CCGS_OWNERSHIP_MODE=warn|off` i `CCGS_LOCK_MODE=off` nadal łagodzą reguły własności i blokad (nie scenariusza);
   czy agenci mają mieć ten przełącznik.

## 5. Brakujące wpięcie agentów (poza zakresem technicznym)

Pliki `.claude/agents/*` nie były zmieniane. Potrzebna jedna linia „czytaj najpierw”: `python tools/team.py owner brief
<id>` i `.claude/rules/author-scenario.md` — do wykonania przez stronę projektową.

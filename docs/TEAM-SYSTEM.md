# System zarządzania zespołem agentów (dziennik prac, blokady plików, hierarchia)

Dokument dla użytkownika. Pełna, techniczna specyfikacja (EN): `docs/TEAM-SYSTEM-SPEC.md`. Reguły dla agentów: `.claude/rules/team-protocol.md`.
Ten sam system (identyczne ścieżki i formaty) jest w wersji Godot i w wersji Unreal.

## Szybki start
1. Otwórz Claude Code w folderze projektu. Hook startowy wypisze krótki baner i odświeży pamięć dnia poprzedniego.
2. Wpisz `/day-start` – agent czyta wczorajszą pamięć, skrzynkę, blokady, luki i zapisuje plan dnia w dzienniku.
3. Pracuj. Przed edycją pliku: `python tools/locks.py acquire <plik> --owner <agent> --task <id>`; po edycji `release`.
4. Na koniec `/day-end` – dziennik, zwolnienie blokad, nowa pamięć „poprzedniego dnia”.
5. Do nowego projektu dodasz cały system jednym poleceniem: `python tools/team-init.py --target <folder> --patch-agents`.

## Mapa: Twoje 7 wymagań -> mechanizm

| # | Wymaganie | Co to realizuje (pliki / skille) |
|---|-----------|----------------------------------|
| 1 | Agent ma własne miejsce pracy zgodne z hierarchią | `production/team/<agent>/` (README: rola, uprawnienia, komu raportuje, eskalacja; `inbox/`, `outbox/`, `notes.md`) dla **każdego** pliku z `.claude/agents/`. Hierarchia w `production/team/hierarchy.json` (dyrektorzy -> liderzy -> specjaliści) i widok `production/team/_HIERARCHY.md`. Pole `owns` = ścieżki, które agent może edytować bez przekazania zadania. |
| 2 | Pamięć dnia poprzedniego | Dziennik `production/journal/RRRR-MM-DD.md` (sekcja `## <agent>`, wpisy `done/decision/blocker/next`) -> `tools/team.py memory` generuje angielski skrót `production/memory/previous-day.md`. Raport na kolejny dzień to trzy poziomy: `python tools/team.py briefing <agent>` zapisuje `production/memory/briefing/<agent>.md`. Uruchamiają to `/day-start` i `/day-end`. Hook startowy odświeża tylko skrót angielski, bo nie zna agenta sesji. |
| 3 | Praca zespołowa i szczegółowa wymiana danych na każdym szczeblu i między szczeblami | Wiadomości `team.py msg --from A --to B` (adresaci: nazwa, `@reports`, `@leads`, `@directors`, `@all`) do `inbox/` + kopia w `outbox/`; wspólny dziennik z sekcją każdego agenta; widoczny rejestr blokad; reguły delegowania pionowego i konsultacji poziomej (`.claude/docs/coordination-rules.md`). |
| 4 | Przekazywanie sobie pełnych zadań | `/handoff` -> `production/handoffs/HO-*.md` z obowiązkowymi sekcjami: cel, kontekst, pliki, trzymane blokady, kryteria akceptacji, otwarte pytania, następny właściciel. Odbiorca dostaje wiadomość i akceptuje (`accepted/done/rejected`); blokady przechodzą przez `release` + `acquire`. |
| 5 | Wzajemny nadzór nad pracami | `/peer-review` -> `production/reviews/RV-*.md`: recenzent z hierarchii (komu agent raportuje) **plus** recenzent boczny (`peer_reviewer`) z checklistą z dowodami; zakaz samo-akceptacji. `/team-status` pokazuje przeterminowane przeglądy, cichych agentów, stare handoffy. |
| 6 | Wspólna dbałość o poprawność projektu | Blokady chronią przed nadpisywaniem; przeglądy + checklista (kryteria, uprawnienia, blokady, konwencje silnika, dowody testów, polityka assetów projektu); `/gap-fill` + `/smoke-check` i `gd-testing`; werdykt `NOT ASSESSED` zamiast cichego „OK”; reguła `team-protocol.md` obowiązuje wszystkich. |
| 7 | Uzupełnianie brakujących danych na każdym poziomie | `/gap-fill` skanuje poziomy (dyrektorzy: koncept/ADR/wersja silnika; liderzy: ich katalogi `owns`; specjaliści: puste workspace'y; system: agenci bez workspace'u, hierarchia „inferred”) i zapisuje luki w `production/gaps/GAP-*.md` z właścicielem i statusem (`open/assigned/filled/wontfill`). Zasada: luki uzupełnia się ze źródeł, nigdy wymyślaniem. |

## Struktura folderów
```
production/team/<agent>/{README.md,notes.md,inbox/,outbox/}    hierarchy.json  _HIERARCHY.md
production/journal/RRRR-MM-DD.md   _INDEX.md   _TEMPLATE.md
production/locks/<sciezka>~<hash>.lock          (JSON: owner, task, purpose, started, expires, state, queue, change_id)
production/locks/changes/CH-NNNN.json          (rejestr zmian, gitignore)
production/handoffs/   production/reviews/   production/gaps/
production/memory/previous-day.md   production/memory/briefing/<agent>.md   production/memory/notes/
tools/locks.py  tools/boundaries.py  tools/memory_levels.py  tools/governance.py  tools/team.py  tools/team-init.py
tools/test_locks.py  tools/test_boundaries.py  tools/test_memory_levels.py  tools/test_governance.py  tools/test_team.py
```

## Granice odpowiedzialności

`owns` mówi, co agent prowadzi. Nie powstrzymuje agenta C++ przed poprawianiem fabuły „przy okazji” ani agenta AI NPC przed ruszaniem audio. To robi `production/team/boundaries.json`.

| Kto | Czego nie rusza sam | Co zamiast tego |
|---|---|---|
| Agent od C++ (dyscyplina `cpp`: `unreal-specialist`, `lead-programmer`, `gameplay-programmer`, `engine-programmer`, `network-programmer`, `tools-programmer`, `ui-programmer`, `ue-gas-specialist`, `ue-replication-specialist`) | `design/narrative/` | Luka dla `narrative-director`. Dokument fabuły zostaje u narracji. |
| Agent AI NPC (`ai-programmer`) | `design/audio/`, `assets/audio/`, `Content/Audio/`, `Source/Audio/`, `src/audio/` | Uzgodnienie z `audio-director` (ważne 72 h, tylko na wskazaną ścieżkę). |

`ue-blueprint-specialist` nie jest w dyscyplinie `cpp`. Dokumentacja fabuły i tak leży poza jego `owns`.

Kierownik techniczny (`technical-director`) nie przepisuje tych plików za innych. Widzi skutek dla całego projektu — także próby, które nie przeszły — w `production/impacts/_BOARD.md` i przez `python tools/team.py boundary impacts`. Wiersz na tablicy nie jest zgodą na ponowny zapis.

```bash
python tools/team.py boundary check gameplay-programmer design/narrative/akt.md
python tools/team.py boundary request --from ai-programmer --with audio-director --path design/audio/sfx/bark.md --task STORY-4 --summary "NPC potrzebuje cue"
python tools/team.py boundary grant AG-0001 --by audio-director
python tools/locks.py acquire design/audio/sfx/bark.md --owner ai-programmer --task STORY-4
```

`locks.py acquire` na zakazanej ścieżce kończy się kodem 1 i nie zakłada blokady. Hook edycji blokuje znanego wywołującego (także przy `CCGS_LOCK_MODE=off`). Nieznany wywołujący nie jest tym hamulcem zatrzymany — tak samo jak przy blokadach plików. Wyłączenie samego hamulca: `CCGS_BOUNDARY_MODE=off`.

## Działy, WuGieL i pięć systemów

`reports_to` zostaje jedno. Dział jest drugą mapą: kto za co odpowiada. Plik: `production/team/departments.json`.

| Dział | Zakres |
|---|---|
| Dyrekcja projektu | Nadzór, priorytety, decyzje, zgodność z wizją. `creative-director`, `technical-director`, `producer`. |
| Techniczny | C++, architektura, wydajność. Pin silnika bierze się z `PROJECT_TRUTH.md`. |
| Świata | Blender, mapa, lokacje. Osiem sektorów jest zakresem, nie zatwierdzoną listą. |
| Rozgrywki | Crafting, NPC, AI, ekonomia. Programista rozgrywki zostaje w tym dziale, a nadal raportuje do `lead-programmer`. |
| Narracji | Fabuła, dialogi, lore, kanon. `world-builder` zostaje tutaj. |
| Audio | Dźwięk i muzyka. Zostaje z dotychczasowej hierarchii, obok działów, których podział nie wymieniał. |
| Produkcji | Zadania, harmonogram, dokumentacja operacyjna. |
| Jakości | Testy, błędy, regresja, stabilność. |
| WuGieL | Niezależny zespół testowy. Nie jest pod programistami, pod działem rozgrywki ani pod `qa-lead`. |

WuGieL sprawdza scenariusz, opisuje defekt i podaje dokładnie cztery propozycje naprawy. Każdy taki raport dostają wszyscy trzej członkowie dyrekcji. W hierarchii pole `reports_to` wskazuje `producer`, bo musi wskazywać jedną osobę. WuGieL nie edytuje `Source/`, `src/`, `Content/`, `design/`, `Config/` ani `docs/architecture/`.

```bash
python tools/team.py wugiel report --scenario "..." --defect "..." --proposal "..." --proposal "..." --proposal "..." --proposal "..."
```

Pięć systemów jest sprawdzeniem w `tools/governance.py`, nie tylko zdaniem w instrukcji.

1. **Rejestr wiedzy.** Jedyna zatwierdzona wersja to `PROJECT_TRUTH.md`. Skrót leży w `production/truth/approval.json`. `python tools/team.py truth check` kończy się kodem 1, gdy plik i skrót się rozjeżdżają. Zatwierdza członek dyrekcji albo `user`.
2. **Zależności.** `python tools/team.py task finish` odmawia, gdy własne `depends_on` nie są `done`. Zamknięcie odblokowuje zadania, które czekały właśnie na to. Nie trzeba czekać, aż tamte też się skończą.
3. **Odpowiedzialność.** `task new` wymaga właściciela, recenzenta innego niż właściciel i co najmniej jednego kryterium odbioru. Zamknięcie wymaga wcześniejszego `task accept` przez recenzenta.
4. **Brakujące informacje.** `python tools/team.py gap propose` dopisuje propozycję i nie zmienia statusu. `gap set filled` wymaga `--source user` albo istniejącej ścieżki. Zdanie bez źródła nie zamyka luki.
5. **Zgodność.** `locks.py acquire` i hook edycji odmawiają zapisu `PROJECT_TRUTH.md` oraz `production/truth/` komuś spoza dyrekcji. Odmawiają też WuGieL zapisu plików produktu. Brak `departments.json` oznacza zgodę, tak jak brak pliku granic. Sam hamulec wyłącza `CCGS_TRUTH_MODE=off`.

UE 5.7.4 nie jest faktem. Zatwierdzony pin to Unreal Engine 5.8. Różnica jest otwartą luką `production/gaps/GAP-001-pin-silnika.md`.

## Katalogi sprawdzone pod pin 5.8

Zapisy z kolejnych dokumentów siedzą w jednym miejscu: [KATALOGI.md](KATALOGI.md). Każdy wiersz mówi, co zostaje, co idzie do kubła i kto jest właścicielem. Zdanie, które z tego wynika, jest w `PROJECT_TRUTH.md`. Sposób pisania promptu jest w [PROMPTY.md](PROMPTY.md). the private game leży na komputerze użytkownika, nie w tym zestawie. Pliki z tego komputera są rozdzielone w [PLIKI-PC.md](PLIKI-PC.md): nazwa modułu zostaje, mapa, skrypty i gold nie wchodzą. Fabuła, dialogi, imiona i rejestr frakcji zostają w [design/narrative/REMOVED.md](../design/narrative/REMOVED.md).

## Trzy poziomy pamięci

Agent, który siada do pracy następnego dnia, nie odtwarza czatu. Dostaje jeden raport: swój, zespołu i projektu.

| Poziom | Co niesie | Skąd |
|---|---|---|
| 1. Osobista | Kompetencje, zadania, decyzje, błędy, doświadczenie | Rola i skille z hierarchii, dziennik tego agenta (ostatnie 7 dni), notatki `note personal` |
| 2. Zespołowa | Wiedza działu, ustalenia, zależności, przekazane zadania | Dział: specjalista dzieli id przełożonego (`reports_to`); lider i dyrektor używają własnego id. Notatki `note team` widać u kolegów z tego działu |
| 3. Centralna | Stan projektu, architektura, dokumentacja, decyzje, problemy | `project.yaml` (silnik, jeśli jest), katalog `docs/architecture` (same nazwy plików, jeśli katalog jest), luki, decyzje dyrektorów, notatki `note project` |

Pusty poziom zostaje pusty. Raport nie dopisuje architektury, plików ani decyzji, których nie ma na dysku. Każdą nazwę trzeba sprawdzić, zanim agent na niej poleży.

```bash
python tools/team.py note personal --agent ai-programmer --kind mistake --text "Zły próg słyszalności przy barku NPC."
python tools/team.py note team --agent ai-programmer --kind agreement --text "Audio NPC tylko po grant od audio-director."
python tools/team.py note project --agent technical-director --kind problem --text "Brak wpisu o stanie sektora w dzienniku."
python tools/team.py briefing ai-programmer
```

Plik raportu: `production/memory/briefing/ai-programmer.md` (odtwarzany, nie trafia do gita). Trwałe notatki: `production/memory/notes/`. Angielski skrót `production/memory/previous-day.md` zostaje osobno.

## Blokady plików

Git worktree izoluje drzewo robocze. To nie jest blokada pliku i ten zestaw jej nie zakłada. Blokada to rejestr w `production/locks`, sprawdzany przez `acquire` i hook edycji.

- Plik blokady to JSON: `path`, `owner` (id agenta), `task`, `purpose`, `started`, `expires` (UTC), `state` (`editing` albo `locked`), `queue` (kto czeka), `change_id`. Domyślny TTL 120 min (maks. 1440). Wygasłe blokady są ignorowane i sprzątane przez `gc`. `gc` nie przekazuje kolejki dalej — czekający biorą plik ponownie przez `acquire`.
- Konflikt nadal wypisuje `LOCKED` i kończy się kodem 1. Dodatkowo dopisuje agenta do kolejki (`QUEUED`). Ten sam agent nie wchodzi do kolejki drugi raz.
- `release` przy pustej kolejce kasuje blokadę. Przy niepustej oddaje ją pierwszemu czekającemu (`PASSED`) i zostawia resztę kolejki. `--force` kogoś innego niż właściciel zdejmuje blokadę razem z kolejką.
- Komendy: `acquire`, `release`, `status`, `list`, `board`, `pre-merge`, `changes`, `rollback`, `gc` (+ `guard` i `guard-bash` dla hooków). Blokada katalogu: ścieżka zakończona `/`.
- **Tablica** (`python tools/locks.py board [ścieżki]`): kolumny Plik, Właściciel, Stan, Kolejka. Stan: `Edycja` (ktoś pracuje, nikt nie czeka), `Zablokowany` (`--state locked` albo ktoś czeka), `Wolny` (podana ścieżka bez żywej blokady; właściciel z najdłuższego prefiksu `owns`). Przykład, którego narzędzie nie tworzy jako plików gry:

  | Plik | Właściciel | Stan |
  |---|---|---|
  | NPC_Controller.cpp | AI Programmer | Edycja |
  | WorldManager.cpp | Lead Programmer | Zablokowany |
  | Sector_01.json | Level Designer | Edycja |
  | design/narrative/Proteus_Lore.md | Narrative Director | Wolny |

  Ścieżka fabuły leży pod `design/narrative/`, bo to `owns` agenta `narrative-director`. Samo `Proteus_Lore.md` w korzeniu nie ma właściciela w hierarchii.
- **Przed scaleniem:** `python tools/locks.py pre-merge <ścieżki> --owner <agent>`. Kod 1, gdy ścieżka nachodzi na żywą blokadę albo otwarty wpis zmian kogoś innego. Własna blokada nie przeszkadza.
- **Rejestr zmian i wycofanie:** przy założeniu blokady powstaje `production/locks/changes/CH-NNNN.json` (gitignore). Plik tekstowy do 1 MiB dostaje kopię `CH-NNNN.before`. Brak pliku, katalog, plik binarny i plik większy niż 1 MiB nie dostają kopii — wycofanie wtedy odmawia i nic nie rusza. `python tools/locks.py rollback CH-NNNN --owner <agent>` przywraca kopię, dopóki wpis jest `open`. Jeśli pliku nie było w chwili `acquire`, wycofanie usuwa tylko ten plik. Po `release` wpis jest zamknięty i wycofanie odmawia, żeby nie nadpisać następnego właściciela. To cofnięcie w drzewie roboczym na czas blokady. Historia commitów zostaje w gicie.
- Tworzenie blokady jest atomowe (`O_EXCL`); przejęcie wygasłej też. Przetestowane równoległym wyścigiem 12 procesów – wygrywa dokładnie jeden.
- **Hook PreToolUse (`.claude/hooks/lock-guard.sh`)**: istniejący framework hooków w tym repo już obsługuje PreToolUse (Bash) i PostToolUse (Write|Edit), a dokumentacja hooków opisuje exit 2 jako blokadę – dlatego dodano bezpieczny hook dla `Write|Edit|MultiEdit`.
  Jest *fail-open* (każdy błąd = brak blokady), blokuje tylko gdy plik ma **żywą** blokadę innego agenta i wywołujący jest rozpoznany (`agent_type`/`CCGS_AGENT`); w pozostałych przypadkach tylko przypomina. Nie wymusza samego `acquire` (hook nie wie, jakiego agenta reprezentuje sesja) – obowiązek `acquire` zapisano jako regułę obowiązkową + skille. Tryby: `CCGS_LOCK_MODE=block|warn|require|off`.
- Pliki binarne (modele, tekstury, audio, zasoby silnika) nie dają się scalać: oprócz rejestru potrzebna jest blokada VCS (`git lfs lock` / Perforce `+l`). Szczegóły: `.claude/rules/team-protocol-godot.md`.

## Hooki: co potwierdzono, a co nie (źródła: dokumentacja Claude Code)
- `agent_type` jest w danych wejściowych hooka **tylko** w subagentach oraz gdy sesję uruchomiono z `--agent <nazwa>` (hooks docs, „Common input fields"). W zwykłej sesji głównej go **nie ma** – wtedy ustaw `CCGS_AGENT=<agent>` albo podawaj `--owner` przy `locks.py acquire`. Guard bez rozpoznanego wywołującego tylko ostrzega (nie blokuje).
- Domyślnie guard jest **cichy**, gdy plik nie ma blokady (komunikaty przy każdej edycji zalewałyby kontekst, por. Donchitos/Claude-Code-Game-Studios#133). Przypomnienia włączysz: `CCGS_LOCK_MODE=warn`; wymuszanie: `require`.
- `guard-bash` (matcher `Bash|PowerShell`) blokuje tylko masowe usuwanie: `find ... -delete`, `find ... -exec rm`, `xargs rm`. Nie blokuje `git branch -d`, treści commita ze słowem `del`, ani `except ... as e:`.
- Hooki mają odciski: `team.py status` pokazuje „Lock-guard hook last ran" (plik `production/locks/.guard-heartbeat`). „never" = hook nie jest podpięty albo Claude Code go nie uruchamia – wtedy blokady działają tylko kooperacyjnie (znany błąd: anthropics/claude-code#88896 – PreToolUse nie odpala na części wersji Windows).
- Windows: hooki są skryptami bash, więc wymagany jest Git for Windows (Git Bash) albo zmienna `CLAUDE_CODE_GIT_BASH_PATH`; bez Git Bash nieudany hook powłokowy może zablokować wywołanie narzędzia. `python3` w Git Bash bywa atrapą ze Sklepu (exit 49, hook po cichu pomijany; anthropics/claude-code#57946) – skrypty hooków próbują `python`, `py`, potem `python3`. Zmienna `$CLAUDE_PROJECT_DIR` bywa pusta (#33815), dlatego komendy hooków używają `"${CLAUDE_PROJECT_DIR:-.}"`. Ścieżki w komendach hooków: slashe, nie backslashe (#54640).
- `"onFailure": "block"` (Claude Code >= 2.1.295) istnieje w dokumentacji, ale **nie jest włączone** dla lock-guard: błąd hooka zablokowałby wszystkie edycje. Włączaj tylko świadomie.

## Limity listy skilli i reguły uprawnień
- Lista opisów skilli ma budżet (domyślnie 1% okna kontekstu, `skillListingBudgetFraction`; opis każdego skilla max 1536 znaków, `skillListingMaxDescChars`). Mamy 141 skilli, opisy razem 18 916 znaków (zmierzone: średnio 134, max 238) – przy domyślnym 1% część opisów byłaby ucięta, dlatego w `.claude/settings.json` ustawiono `skillListingBudgetFraction: 0.03`. Sprawdzisz przez `/doctor`.
- Składnia reguł uprawnień na Windows: ścieżki są normalizowane do postaci POSIX, więc dysk C: to `//c/**` (nie `C:/**`); `permissions.blockReadsOutsideWorkingDirectories: true` blokuje odczyt poza katalogiem projektu (opcjonalne). Ten projekt nie zawiera żadnych reguł ani ścieżek do konkretnych dysków.

## Pary nadzoru (hierarchy.json, sprawdzane przez `python tools/team.py validate`)
Każdy agent: dokładnie jeden `reports_to`, `reviewer` ≠ on sam, `peer_reviewer` ≠ on sam, ≠ `reviewer`, ≠ bezpośredni podwładny autora. `consults` = dodatkowe konsultacje poziome (nie raportowanie).

| Agent | Tier | Raportuje do | Recenzent (hierarchia) | Recenzent boczny | Konsultuje |
|---|---|---|---|---|---|
| creative-director | 1 | user | user | technical-director | - |
| producer | 1 | user | user | technical-director | - |
| technical-director | 1 | user | user | creative-director | - |
| art-director | 2 | creative-director | creative-director | game-designer | - |
| audio-director | 2 | creative-director | creative-director | narrative-director | - |
| game-designer | 2 | creative-director | creative-director | art-director | - |
| lead-programmer | 2 | technical-director | technical-director | qa-lead | - |
| localization-lead | 2 | producer | producer | narrative-director | - |
| narrative-director | 2 | creative-director | creative-director | audio-director | - |
| qa-lead | 2 | producer | producer | lead-programmer | - |
| release-manager | 2 | producer | producer | devops-engineer | - |
| accessibility-specialist | 3 | ux-designer | ux-designer | ui-programmer | - |
| ai-programmer | 3 | lead-programmer | lead-programmer | gameplay-programmer | - |
| analytics-engineer | 3 | technical-director | technical-director | performance-analyst | - |
| community-manager | 3 | producer | producer | writer | - |
| devops-engineer | 3 | technical-director | technical-director | security-engineer | - |
| economy-designer | 3 | game-designer | game-designer | systems-designer | - |
| engine-programmer | 3 | lead-programmer | lead-programmer | network-programmer | - |
| gameplay-programmer | 3 | lead-programmer | lead-programmer | ai-programmer | - |
| godot-asset-pipeline-specialist | 3 | godot-specialist | godot-specialist | technical-artist | - |
| godot-build-export-engineer | 3 | godot-specialist | godot-specialist | devops-engineer | - |
| godot-csharp-specialist | 3 | godot-specialist | godot-specialist | godot-gdscript-specialist | - |
| godot-gdextension-specialist | 3 | godot-specialist | godot-specialist | engine-programmer | - |
| godot-gdscript-specialist | 3 | godot-specialist | godot-specialist | godot-csharp-specialist | - |
| godot-multiplayer-specialist | 3 | godot-specialist | godot-specialist | network-programmer | - |
| godot-performance-specialist | 3 | godot-specialist | godot-specialist | performance-analyst | - |
| godot-shader-specialist | 3 | godot-specialist | godot-specialist | technical-artist | - |
| godot-specialist | 3 | lead-programmer | lead-programmer | engine-programmer | - |
| godot-ui-specialist | 3 | godot-specialist | godot-specialist | ui-programmer | - |
| level-designer | 3 | game-designer | game-designer | systems-designer | - |
| live-ops-designer | 3 | producer | producer | economy-designer | - |
| network-programmer | 3 | lead-programmer | lead-programmer | engine-programmer | - |
| performance-analyst | 3 | technical-director | technical-director | devops-engineer | - |
| prototyper | 3 | lead-programmer | lead-programmer | gameplay-programmer | - |
| qa-tester | 3 | qa-lead | qa-lead | gameplay-programmer | - |
| security-engineer | 3 | technical-director | technical-director | devops-engineer | - |
| sound-designer | 3 | audio-director | audio-director | writer | - |
| systems-designer | 3 | game-designer | game-designer | economy-designer | - |
| technical-artist | 3 | art-director | art-director | ux-designer | - |
| tools-programmer | 3 | lead-programmer | lead-programmer | ui-programmer | - |
| ui-programmer | 3 | lead-programmer | lead-programmer | tools-programmer | - |
| ux-designer | 3 | art-director | art-director | technical-artist | - |
| world-builder | 3 | narrative-director | narrative-director | writer | - |
| writer | 3 | narrative-director | narrative-director | sound-designer | - |

## Testy
`python tools/test_locks.py` (blokady, kolejka, wycofanie, tablica, guard, guard-bash, wyścigi), `python tools/test_boundaries.py` (zakaz fabuły dla C++, audio NPC tylko po uzgodnieniu, tablica skutków), `python tools/test_memory_levels.py` (trzy poziomy pamięci), `python tools/test_governance.py` (działy, zadania, luki, WuGieL, PROJECT_TRUTH), `python tools/test_agent_skills.py` (siedem pakietów procedur) i `python tools/test_team.py` (dziennik/GAP/handoff równolegle, walidacja nazw i dat, team-init, hooki, hierarchia). Wszystkie działają w katalogu tymczasowym i go usuwają.

## Skille systemu
`/day-start`, `/day-end`, `/handoff`, `/peer-review`, `/gap-fill`, `/lock-status`, `/team-status`.
Skille wiedzy Godot (57) i ich właściciele: `docs/THIRD_PARTY_SKILLS.md`.

Siedem pakietów procedur (Agent Skills): [AGENT-SKILLS.md](AGENT-SKILLS.md). Bramki: `python tools/test_agent_skills.py`.

## Ograniczenia / do wiedzy
- Skille i hierarchia to instrukcje dla modelu: system jest tak dobry, jak przestrzeganie `team-protocol.md`; hook blokuje tylko konflikty blokad.
- Dziennik i pamięć są generowane z wpisów agentów (`team.py journal`); brak wpisów = pusta pamięć („none recorded”).
- Treść `previous-day.md` i raportu trzech poziomów to wskazówka, nie dowód – agent ma weryfikować ścieżki i stany. Brak wpisu w raporcie oznacza brak zapisu, nie fakt o projekcie.

## Rejestr narzędzi do zasobów (v1.2)
Producent podpina programy do tworzenia zasobów (`/toolchain-setup`) i potwierdza logowanie; agent bez statusu `ready` nie podejmuje pracy, zapisuje lukę i pisze do producenta (kod wyjścia 3 z `python tools/toolchain.py require`). Rejestr: `production/toolchain.json`; reguła: `.claude/rules/toolchain-protocol.md`; format: `docs/TEAM-SYSTEM-SPEC.md` §17. Podgląd: `/toolchain-check`, linia `Toolchain:` w `team.py status`.

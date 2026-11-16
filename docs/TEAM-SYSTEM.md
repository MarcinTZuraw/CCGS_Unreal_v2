# System zarządzania zespołem agentów (dziennik prac, blokady plików, hierarchia)

> **Owner decision - local only:** no GitHub, no cloud, no remote. Use local Git only (`git init`, `git add`, `git commit`, branches, tags); never `git remote add`, `git push`, `gh`, pull requests, the GitHub API or GitHub Actions. Run tests locally: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

Dokument dla właściciela produktu. Pełna, techniczna specyfikacja (EN): `docs/TEAM-SYSTEM-SPEC.md`. Reguły dla agentów: `.claude/rules/team-protocol.md`.
Ten sam system (identyczne ścieżki i formaty) jest w wersji Godot i w wersji Unreal (`CCGS_Unreal_v2`).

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
| 2 | Pamięć dnia poprzedniego | Dziennik `production/journal/RRRR-MM-DD.md` (sekcja `## <agent>`, wpisy `done/decision/blocker/next`) -> `tools/team.py memory` generuje `production/memory/previous-day.md`. Uruchamiane przez `/day-end`, a także automatycznie przez hook startowy, gdy plik jest nieaktualny. Czyta je `/day-start`. |
| 3 | Praca zespołowa i szczegółowa wymiana danych na każdym szczeblu i między szczeblami | Wiadomości `team.py msg --from A --to B` (adresaci: nazwa, `@reports`, `@leads`, `@directors`, `@all`) do `inbox/` + kopia w `outbox/`; wspólny dziennik z sekcją każdego agenta; widoczny rejestr blokad; reguły delegowania pionowego i konsultacji poziomej (`.claude/docs/coordination-rules.md`). |
| 4 | Przekazywanie sobie pełnych zadań | `/handoff` -> `production/handoffs/HO-*.md` z obowiązkowymi sekcjami: cel, kontekst, pliki, trzymane blokady, kryteria akceptacji, otwarte pytania, następny właściciel. Odbiorca dostaje wiadomość i akceptuje (`accepted/done/rejected`); blokady przechodzą przez `release` + `acquire`. |
| 5 | Wzajemny nadzór nad pracami | `/peer-review` -> `production/reviews/RV-*.md`: recenzent z hierarchii (komu agent raportuje) **plus** recenzent boczny (`peer_reviewer`) z checklistą z dowodami; zakaz samo-akceptacji. `/team-status` pokazuje przeterminowane przeglądy, cichych agentów, stare handoffy. |
| 6 | Wspólna dbałość o poprawność projektu | Blokady chronią przed nadpisywaniem; przeglądy + checklista (kryteria, uprawnienia, blokady, konwencje silnika, dowody testów, polityka assetów projektu); `/gap-fill` + `/ue-automation-tests`; werdykt `NOT ASSESSED` zamiast cichego „OK”; reguła `team-protocol.md` obowiązuje wszystkich. |
| 7 | Uzupełnianie brakujących danych na każdym poziomie | `/gap-fill` skanuje poziomy (dyrektorzy: koncept/ADR/wersja silnika; liderzy: ich katalogi `owns`; specjaliści: puste workspace'y; system: agenci bez workspace'u, hierarchia „inferred”) i zapisuje luki w `production/gaps/GAP-*.md` z właścicielem i statusem (`open/assigned/filled/wontfill`). Zasada: luki uzupełnia się ze źródeł, nigdy wymyślaniem. |

## Struktura folderów
```
production/team/<agent>/{README.md,notes.md,inbox/,outbox/}    hierarchy.json  _HIERARCHY.md
production/journal/RRRR-MM-DD.md   _INDEX.md   _TEMPLATE.md
production/locks/<sciezka>~<hash>.lock          (JSON: owner, task, purpose, started, expires)
production/handoffs/   production/reviews/   production/gaps/   production/memory/previous-day.md
tools/locks.py  tools/team.py  tools/team-init.py  tools/test_locks.py  tools/test_team.py
```

## Blokady plików
- Plik blokady to JSON: `path`, `owner`, `task`, `purpose`, `started`, `expires` (UTC). Domyślny TTL 120 min (maks. 1440). Wygasłe blokady są ignorowane i sprzątane przez `gc`.
- Komendy: `acquire`, `release`, `status`, `list`, `gc`, `protected` (+ `guard` i `guard-bash` dla hooków). Kod wyjścia 1 = zablokowane przez kogoś innego. Blokada katalogu: ścieżka zakończona `/`.
- Tworzenie blokady jest atomowe (`O_EXCL`); przejęcie wygasłej też. Przetestowane równoległym wyścigiem 12 procesów – wygrywa dokładnie jeden.
- **Hook PreToolUse (`.claude/hooks/lock-guard.sh`)**: istniejący framework hooków w tym repo już obsługuje PreToolUse (Bash) i PostToolUse (Write|Edit), a dokumentacja hooków opisuje exit 2 jako blokadę – dlatego dodano bezpieczny hook dla `Write|Edit|MultiEdit`.
  Od v1.3.0 (draft) jest *fail-closed*: brak Pythona, brak `tools/locks.py`, nieczytelne wejście albo błąd wewnętrzny = blokada (exit 2), a w `settings.json` hooki mają `"onFailure": "block"`; świadome wyłączenie: `CCGS_LOCK_MODE=off`. Na Windows bez Git Bash hooki nie wystartują i wtedy blokują wszystko - zainstaluj Git for Windows. Blokuje, gdy plik ma **żywą** blokadę innego agenta i wywołujący jest rozpoznany (`agent_type`/`CCGS_AGENT`); w pozostałych przypadkach tylko przypomina. Nie wymusza samego `acquire` (hook nie wie, jakiego agenta reprezentuje sesja) – obowiązek `acquire` zapisano jako regułę obowiązkową + skille. Tryby: `CCGS_LOCK_MODE=block|warn|require|off`.
- Pliki binarne UE (`.uasset`, `.umap`) nie dają się scalać: oprócz rejestru potrzebna jest blokada VCS (`git lfs lock` / Perforce `+l`), patrz `/ue-source-control`.

## Hooki: co potwierdzono, a co nie (źródła: dokumentacja Claude Code)
- `agent_type` jest w danych wejściowych hooka **tylko** w subagentach oraz gdy sesję uruchomiono z `--agent <nazwa>` (hooks docs, „Common input fields"). W zwykłej sesji głównej go **nie ma** – wtedy ustaw `CCGS_AGENT=<agent>` albo podawaj `--owner` przy `locks.py acquire`. Guard bez rozpoznanego wywołującego tylko ostrzega (nie blokuje).
- Domyślnie guard jest **cichy**, gdy plik nie ma blokady (komunikaty przy każdej edycji zalewałyby kontekst, por. Donchitos/Claude-Code-Game-Studios#133). Przypomnienia włączysz: `CCGS_LOCK_MODE=warn`; wymuszanie: `require`.
- `guard-bash` (matcher `Bash|PowerShell`) blokuje: (1) masowe usuwanie (`find ... -delete`, `find ... -exec rm`, `xargs rm`) oraz (od v1.2.1) (2) **zapisy przez powłokę** do pliku zablokowanego przez innego agenta lub chronionego: przekierowania `>` `>>`, `tee`, `sed -i`/`perl -i`, `cp`/`mv`/`install` na ten plik, `rm`, `dd of=`, `truncate`, PowerShell `Set-Content`/`Add-Content`/`Out-File`/`Copy-Item`/`Move-Item`/`Remove-Item`, `git mv|rm|restore`, `git checkout --`, także w `bash -c "..."`. Polecenie, które tylko *wspomina* taką ścieżkę (`cat`, `grep`, `git add`, treść commita, tekst w cudzysłowie, komentarz), przechodzi. Nie blokuje `git branch -d` ani `except ... as e:`.
  **Czego nie widzi (świadome luki):** podstawień `$(...)`, zmiennych i aliasów, skryptów/interpreterów piszących pliki (`python -c`, `node`, narzędzia budujące, edytory), `xargs`/`find -exec` innych niż `rm`, rozpakowywania archiwów, `git apply`/`merge`/`stash pop`. To siatka bezpieczeństwa przed przypadkowym nadpisaniem, nie piaskownica.
- **Uczciwe ograniczenie: guard blokuje tylko rozpoznanego agenta.** Gdy wywołującego nie da się zidentyfikować (zwykła sesja główna bez `CCGS_AGENT`, brak `agent_type`), guard jest **tylko doradczy** – nic nie blokuje, a komunikat i baner startowy mówią to wprost. Identyfikacja jest deklaratywna (agent może podać cudze imię), więc to nadzór kooperacyjny, nie zabezpieczenie. Aby guard egzekwował reguły: uruchom sesję z `CCGS_AGENT=<agent>` albo `claude --agent <agent>`; subagenci są rozpoznawani automatycznie.
- **Ścieżki chronione (v1.2.1)** – domyślna, neutralna lista w `tools/locks.py` (`python tools/locks.py protected`): `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa*`/`id_ed25519*`, `credentials.json`, `secrets/`, `.git/`, `.ssh/` oraz rekordy blokad (`production/locks/*.lock`) innych agentów. Wyjątki: `.env.example|sample|template`, `*.pub`. Edycja takiej ścieżki jest blokowana (dla rozpoznanego agenta), chyba że agent świadomie wziął na nią blokadę: `python tools/locks.py acquire .env --owner <agent> --task <id>`. Własne dopiski i wyjątki: plik `production/team/protected-paths.txt` (jedna reguła na linię; `!reguła` usuwa domyślną lub dodaje wyjątek). Tryb: `CCGS_PROTECTED_MODE=block|warn|off`. To nie jest skaner sekretów: nie czyta zawartości i nie blokuje `git add`.
- Hooki mają odciski: `team.py status` pokazuje „Lock-guard hook last ran" (plik `production/locks/.guard-heartbeat`). „never" = hook nie jest podpięty albo Claude Code go nie uruchamia – wtedy blokady działają tylko kooperacyjnie (znany błąd: anthropics/claude-code#88896 – PreToolUse nie odpala na części wersji Windows).
- Windows: hooki są skryptami bash, więc wymagany jest Git for Windows (Git Bash) albo zmienna `CLAUDE_CODE_GIT_BASH_PATH`; bez Git Bash nieudany hook powłokowy może zablokować wywołanie narzędzia. `python3` w Git Bash bywa atrapą ze Sklepu (exit 49, hook po cichu pomijany; anthropics/claude-code#57946) – skrypty hooków próbują `python`, `py`, potem `python3`. Zmienna `$CLAUDE_PROJECT_DIR` bywa pusta (#33815), dlatego komendy hooków używają `"${CLAUDE_PROJECT_DIR:-.}"`. Ścieżki w komendach hooków: slashe, nie backslashe (#54640).
- `"onFailure": "block"` (Claude Code >= 2.1.295) istnieje w dokumentacji, ale **nie jest włączone** dla lock-guard: błąd hooka zablokowałby wszystkie edycje. Włączaj tylko świadomie.

## Limity listy skilli i reguły uprawnień
- Lista opisów skilli ma budżet (domyślnie 1% okna kontekstu, `skillListingBudgetFraction`; opis każdego skilla max 1536 znaków, `skillListingMaxDescChars`). Mamy 98 skilli, opisy razem ok. 13 200 znaków (średnio 134, max 198) – przy domyślnym 1% część opisów byłaby ucięta, dlatego w `.claude/settings.json` ustawiono `skillListingBudgetFraction: 0.03`. Sprawdzisz przez `/doctor`.
- Składnia reguł uprawnień na Windows: ścieżki są normalizowane do postaci POSIX, więc dysk C: to `//c/**` (nie `C:/**`); `permissions.blockReadsOutsideWorkingDirectories: true` blokuje odczyt poza katalogiem projektu (opcjonalne). Ten projekt nie zawiera żadnych reguł ani ścieżek do konkretnych dysków.

## Pary nadzoru (hierarchy.json, sprawdzane przez `python tools/team.py validate`)
Każdy agent: dokładnie jeden `reports_to`, `reviewer` ≠ on sam, `peer_reviewer` ≠ on sam, ≠ `reviewer`, ≠ bezpośredni podwładny autora. `consults` = dodatkowe konsultacje poziome (nie raportowanie).

| Agent | Tier | Raportuje do | Recenzent (hierarchia) | Recenzent boczny | Konsultuje |
|---|---|---|---|---|---|
| creative-director | 1 | user | user | technical-director | - |
| producer | 1 | user | user | technical-director | - |
| technical-director | 1 | user | user | creative-director | - |
| art-director | 2 | creative-director | creative-director | lead-programmer | - |
| audio-director | 2 | creative-director | creative-director | art-director | - |
| game-designer | 2 | creative-director | creative-director | lead-programmer | - |
| lead-programmer | 2 | technical-director | technical-director | qa-lead | - |
| localization-lead | 2 | producer | producer | narrative-director | - |
| narrative-director | 2 | creative-director | creative-director | game-designer | - |
| qa-lead | 2 | producer | producer | lead-programmer | technical-director |
| release-manager | 2 | producer | producer | qa-lead | - |
| accessibility-specialist | 3 | ux-designer | ux-designer | ui-programmer | - |
| ai-programmer | 3 | lead-programmer | lead-programmer | gameplay-programmer | - |
| analytics-engineer | 3 | technical-director | technical-director | live-ops-designer | producer |
| community-manager | 3 | producer | producer | live-ops-designer | - |
| devops-engineer | 3 | technical-director | technical-director | release-manager | - |
| economy-designer | 3 | game-designer | game-designer | systems-designer | - |
| engine-programmer | 3 | lead-programmer | lead-programmer | performance-analyst | technical-director |
| gameplay-programmer | 3 | lead-programmer | lead-programmer | ai-programmer | - |
| level-designer | 3 | game-designer | game-designer | world-builder | - |
| live-ops-designer | 3 | game-designer | game-designer | economy-designer | - |
| network-programmer | 3 | lead-programmer | lead-programmer | security-engineer | - |
| performance-analyst | 3 | technical-director | technical-director | engine-programmer | - |
| prototyper | 3 | creative-director | creative-director | lead-programmer | technical-director, lead-programmer |
| qa-tester | 3 | qa-lead | qa-lead | gameplay-programmer | - |
| security-engineer | 3 | technical-director | technical-director | network-programmer | - |
| sound-designer | 3 | audio-director | audio-director | level-designer | - |
| systems-designer | 3 | game-designer | game-designer | economy-designer | - |
| technical-artist | 3 | art-director | art-director | engine-programmer | lead-programmer |
| tools-programmer | 3 | lead-programmer | lead-programmer | devops-engineer | - |
| ue-blueprint-specialist | 3 | unreal-specialist | unreal-specialist | technical-artist | - |
| ue-gas-specialist | 3 | unreal-specialist | unreal-specialist | gameplay-programmer | - |
| ue-replication-specialist | 3 | unreal-specialist | unreal-specialist | network-programmer | - |
| ue-umg-specialist | 3 | unreal-specialist | unreal-specialist | ui-programmer | - |
| ui-programmer | 3 | lead-programmer | lead-programmer | ux-designer | - |
| unreal-specialist | 3 | lead-programmer | lead-programmer | engine-programmer | technical-director |
| ux-designer | 3 | art-director | art-director | ui-programmer | game-designer |
| world-builder | 3 | narrative-director | narrative-director | writer | - |
| writer | 3 | narrative-director | narrative-director | world-builder | - |

## Testy
`python tools/test_locks.py` (blokady, guard, guard-bash, wyścigi) `python tools/test_team.py` i `python tools/test_toolchain.py` (dziennik/GAP/handoff równolegle, walidacja nazw i dat, team-init, hooki, hierarchia). Wszystkie działają w katalogu tymczasowym i go usuwają.

## Skille systemu
`/day-start`, `/day-end`, `/handoff`, `/peer-review`, `/gap-fill`, `/lock-status`, `/team-status`, `/toolchain-setup`, `/toolchain-check`.
Skille Unreal (17) i ich właściciele: `docs/UNREAL-SKILLS.md`.

## Podpięcia programów do zasobów
Agenci tworzą zasoby gry (modele, tekstury, animacje, dźwięk, muzykę, VFX, grafikę UI, concept art, wideo) tylko przez program, który **Ty (producent) podpiąłeś i w którym się zalogowałeś**. Rejestr: `production/toolchain.json`, narzędzie: `python tools/toolchain.py`. Format jest identyczny dla Unreala i Godota.

**Polecenie właściciela produktu (zapisane w programie):** „Godot jest łatwiejszy i prostszy niż UE, ale oba programy wymagają tych samych standardów. Jeśli brakuje danych, program ma kierować producenta do wykonania kroków np. w Blenderze lub innych programach, których producent nie ustalił od razu (nie podpiął programów do tworzenia elementów gry). Każdy z dwóch programów musi wołać od producenta podpięcia agentów pod odpowiednie programy do tworzenia zasobów gry. Wybór płatnego czy darmowego programu nie jest dla agentów przeszkodą ani ograniczeniem; agent może co najwyżej przypomnieć o płatnościach w danym programie. Agent wymaga zalogowania się w odpowiednim programie, by móc z niego korzystać; inaczej nie podejmie pracy i nie wypełni zadania.”

### Jak to działa
1. `python tools/toolchain.py init` tworzy szablon (11 kategorii: `modeling`, `texturing`, `animation`, `audio`, `music`, `vfx`, `ui-art`, `concept-art`, `video`, `version-control`, `other`, wszystkie `unassigned`).
2. `/toolchain-setup` prowadzi Cię po kategoriach: jaki program, płatny czy darmowy, którzy agenci go używają, prosi o zalogowanie się w programie i dopiero po Twoim „zalogowałem się” zapisuje `login-confirm`. Gdy czegoś nie wiesz, skill podaje kroki do wykonania w Blenderze lub innym programie.
3. Przed zadaniem wymagającym zasobu agent uruchamia `python tools/toolchain.py require --agent <agent> --category <kategoria>`. Kod **0** = gotowe. Kod **3** = brak podpięcia/logowania: agent **nie podejmuje pracy**, zapisuje GAP, wysyła wpis do Twojego inboxa i prosi o podpięcie. Nie generuje zastępczo i nie obchodzi blokady.
4. Podgląd: `/toolchain-check` lub `python tools/toolchain.py report`; `/day-start` i `/team-status` pokazują braki, a hook startowy wypisuje jedną linię (cicho, gdy brak braków).

### Zasady
- **Płatny czy darmowy** program nie jest przeszkodą – agent najwyżej przypomni o licencji/płatności (np. Substance, Maya, FL Studio).
- **Hasła nigdy nie są zapisywane** (ani w rejestrze, ani w czacie). Jest tylko flaga `login_confirmed`, ustawiana wyłącznie przez producenta komendą `login-confirm`. Wygasłe logowanie: `login-reset`.
- `assign`, `login-confirm`, `login-reset`, `decline` wykonuje tylko producent (agent dostaje kod 2). Świadoma rezygnacja z kategorii: `decline` (agenci pozostają zablokowani w tej kategorii).
- Pole `tools` w `production/team/hierarchy.json` (opcjonalne) wskazuje, jakich kategorii potrzebuje dany agent; `report` pokazuje agentów, którzy nie mogą pracować.
- Kody wyjścia: 0 gotowe, 1 błędy `validate`, 2 błąd użycia/uprawnień, 3 niegotowe.

### Adnotacja wariantu Unreal
UE jest bardziej wymagające niż Godot: zwykle potrzebny jest Blender/Maya z eksportem FBX/glTF, Substance do materiałów PBR oraz Quixel/Fab (konto Epic) – ale **standard jest ten sam**. Podpowiedzi specyficzne dla UE są przykładami w `/toolchain-setup`, nie częścią formatu. Format i narzędzie można przenieść 1:1 do wariantu Godot (spec: `docs/TEAM-SYSTEM-SPEC.md`, sekcja 17).

### Testy
`python tools/test_toolchain.py` (require przy unassigned/login-required/ready, równoległe zapisy, walidacja, UTF-8, nazwy agentów, hook).

## Checkpointy, limit prób i STOP (v1.3.0, szkic)
Dwa narzędzia z tym samym interfejsem w wariancie Unreal i Godot (spec: `docs/TEAM-SYSTEM-SPEC.md`, sekcja 21). Są **kooperacyjne** (jak blokady): nic nie zmusza agenta do ich wywołania, a hook, który to sprawdza, jest dopiero propozycją.
- `python tools/step.py begin <id> --agent <agent> --step "<krok>" [--category <c>] [--paths a,b]` rozpoczyna mały krok (jedna zmiana sprawdzalna jednym poleceniem). Odmawia, gdy istnieje `production/STOP`, gdy kategoria programu nie jest gotowa (kod 3) albo gdy agent nie trzyma blokady na `--paths` (kod 1).
- `attempt` / `fail --note "..."` / `ok --files a,b`: **2 próby na krok**. Druga porażka (albo prośba o trzecią próbę) = **STOP**: plik `production/STOP`, jeden GAP dla producenta, wpis `blocker` w dzienniku i wiadomość do producenta. Agent nie zaczyna trzeciej próby, zwalnia lub przekazuje blokady i czeka. Blokady nie są zwalniane automatycznie (`data.locks_held` je wypisuje).
- `ok` zapisuje SHA-256 plików kroku (checkpoint) i zeruje licznik na następny krok; `verify <id>` pokazuje, czy pliki się zmieniły. W tym wariancie nie ma commitów git ani rollbacku.
- Producent odblokowuje: `python tools/step.py resume --id <id> --by producer` (STOP trafia do `production/checkpoints/_stop-history/`, nic nie jest kasowane; krok dostaje nowy limit 2 prób; GAP zamykasz sam: `team.py gap set <id> filled`).
- `python tools/gate_precheck.py phase <faza>` zbiera dowody dla `/gate-check` bez udziału modelu (pliki, sekcje GDD, ADR, werdykty smoke/QA, STOP, rejestr programów); `step --agent <a> --category <c> --paths ...` sprawdza przed krokiem. Statusy: PASS, FAIL, NOT_READY, NOT_ASSESSED, INFO - czego skrypt nie umie rozstrzygnąć, jest NOT_ASSESSED (nigdy PASS), a ocenę treści i poziomu rygoru wykonuje model.
- Każde polecenie przyjmuje `--json` (`{ok, code, message, data}`); kody wyjścia: 0 ok, 1 odmowa/limit/STOP/FAIL, 2 błąd argumentu lub danych, 3 niegotowe (program/logowanie albo brak możliwości oceny).
- Testy: `python tools/test_step.py`, `python tools/test_gate_precheck.py`.

## Bramka gotowości, definicja ukończenia, karta zadania (v1.3.0, szkic)
- Przed każdym zadaniem: `python tools/step.py status --strict`, `python tools/step.py validate`, `python tools/gate_precheck.py step --agent <ty>`. Niezerowy kod = stop i zgłoszenie braków.
- `step.py ok` wymaga dowodu: `--files`, `--evidence` albo `--verify "<polecenie>"` (musi zwrócić 0).
- Gdy istnieje `production/STOP`, hook blokuje pracę agentów (poza producentem) oprócz narzędzi zestawu i zapisów zespołu.
- Przekazanie zadania = karta zadania (`docs/TASK-CARD.md`, pola PL/EN). Niepełna karta jest odrzucana (exit 2).
- Zakaz wymyślania: agent tworzy tylko to, co określa karta i istniejące dokumenty/zasoby projektu; brak = luka + eskalacja.

## Rejestr pytań (v1.3.0, szkic; wspólny z zestawem Godot)
Zamiast zgadywać: `python tools/ask.py find "<słowa>"`, potem `python tools/ask.py ask --section <s> --question "..." --by <ty> --why "<co blokuje>"` (duplikat zwraca istniejący wpis). Producent: `python tools/ask.py answer <Q-ID> --answer "..."` (zmiana odpowiedzi: `--replace`). Pliki: `production/questions/<sekcja>.md`; sekcje: `python tools/ask.py sections`. Pola: id, section, question, asked_by, why, status, answer, date.

## Ograniczenia / do wiedzy
- Skille i hierarchia to instrukcje dla modelu: system jest tak dobry, jak przestrzeganie `team-protocol.md`; hook blokuje tylko konflikty blokad i ścieżki chronione, i tylko dla rozpoznanego wywołującego.
- **Handoff i review (v1.2.1):** `handoff set <id> accepted|done` wymaga wypełnionych wszystkich sekcji (pusta sekcja lub zostawiony szablon `( ... )` = kod 2; sprawdź `handoff check <id>`), a decydować może tylko odbiorca lub `user` (`--by <agent>` albo `CCGS_AGENT`; bez tożsamości kod 2). `review new` odrzuca autora = recenzent/peer, recenzenta będącego (pośrednim) podwładnym autora i peera będącego bezpośrednim podwładnym; ostrzega, gdy recenzent nie leży w łańcuchu `reports_to` autora. `review set approved` może ustawić tylko `reviewer` (lub `user`), wymaga niepustych Findings i Verdict oraz braku nieodhaczonych pozycji i `NOT ASSESSED`; `changes-requested` także `peer_reviewer`. Autor nigdy nie zatwierdza własnej pracy.
- `team.py journal` odrzuca nieznanego agenta (kod 2), jak `handoff`.
- `team-init.py` scala do `.claude/settings.json` bezpieczną listę `permissions.deny` (`rm -rf`, `git push --force`/`-f`/`+ref`, `git reset --hard`, `git clean -f`, `Remove-Item -Recurse`; Bash i PowerShell) – idempotentnie, bez usuwania Twoich reguł, z kopią `settings.json.bak-team-init`; `--no-deny` wyłącza. `validate-push.sh` tylko ostrzega przy pushu – blokadę force-pusha daje właśnie lista deny.
- Dziennik i pamięć są generowane z wpisów agentów (`team.py journal`); brak wpisów = pusta pamięć („none recorded”).
- Treść `previous-day.md` to wskazówka, nie dowód – agent ma weryfikować ścieżki i stany.

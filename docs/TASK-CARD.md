# Task card / Karta zadania (v1.3.0 draft)

Every handoff (`python tools/team.py handoff new`) is a task card. `team.py` writes it to `production/handoffs/HO-*.md`
and refuses (exit 2, nothing written) when a field is missing or breaks its rule. `handoff check <id>` and
`handoff set <id> accepted|done` apply the same rules again. The field set is the same as the Godot kit's proposal.

Każde przekazanie zadania jest kartą zadania. `team.py` odrzuca kartę (exit 2, nic nie zapisuje), gdy brakuje pola
albo pole łamie regułę.

| Field (EN) / Pole (PL) | Option | Rule / Reguła |
|---|---|---|
| Who / Kto | `--to` | exactly one agent from `.claude/agents/` / dokładnie jeden agent |
| Supervisor / Nadzorca | `--supervisor` | an agent above Who in `hierarchy.json` (or `user`); default: Who's `reports_to` / domyślnie przełożony z `hierarchy.json` |
| Level / Poziom | (automatic) | `tier 1 - director`, `tier 2 - lead`, `tier 3 - specialist` from `hierarchy.json` |
| Goal / Cel | `--goal` | one sentence: what exists when the task is finished / jedno zdanie |
| Inputs / Wejście | `--inputs` | repo-relative file paths that exist; no folders, no wildcards / istniejące pliki |
| Outputs / Wyjście | `--outputs` | repo-relative file paths the task creates or changes; no folders, no wildcards / konkretne pliki |
| Done when / Gotowe, gdy | `--done-when` | checkable: a command in backticks, `exit 0`, or one of the output paths / warunek sprawdzalny |
| Out of scope / Poza zakresem | `--out-of-scope` | what the receiver must not do / czego nie robić |
| Hand result to / Przekaż wynik do | `--hand-to` | one agent or `user` |
| Escalate to / Eskaluj do | `--escalate-to` | one agent or `user`; default: Supervisor |
| Attempt budget / Budżet prób | `--budget` | `1` or `2` (`tools/step.py` stops after 2 failed attempts) |

`python tools/step.py begin <id> --agent <Who> --step "..." --card <HO-id>` applies the card's Attempt budget to the checkpoint (1 = STOP after the first failed attempt). / `--card` przenosi Budżet prób karty na checkpoint.

Optional sections written by `team.py`: Context / Kontekst, Locks held / Blokady, Open questions / Otwarte pytania
(required with a reason when the receiver rejects the card).

Example / Przykład:

```
python tools/team.py handoff new --from lead-programmer --to gameplay-programmer --task T-12 --slug jump \
  --goal "Hero jump matches the GDD values." --inputs design/gdd/hero.md --outputs Source/Game/Hero.cpp \
  --done-when "`python tools/step.py verify T-12` exits 0" --out-of-scope "no new mechanics; only design/gdd/hero.md" \
  --hand-to qa-lead --budget 2
```

## Questions / Pytania
An unclear card is not guessed at: check `python tools/ask.py find "<words>"`, otherwise `python tools/ask.py ask` the producer
(register `production/questions/<section>.md`) and note the Q-ID in Open questions / Otwarte pytania.
Niejasnej karty nie zgaduj: sprawdź `ask.py find`, w przeciwnym razie `ask.py ask` do producenta i wpisz Q-ID w „Otwarte pytania”.

## No invention / Zakaz wymyślania

- **EN:** Create only what the task card and the project's existing design documents or assets define. Do not invent
  roles, mechanics, content, data or assets, and do not bring in material from outside the project. If something is
  missing, log a gap (`python tools/team.py gap add ...` or `/gap-fill`) and escalate to the card's "Escalate to";
  never make it up. Refuse a task card whose output is outside the project's scope
  (`python tools/team.py handoff set <id> rejected --by <you>` with the reason in Open questions).
- **PL:** Twórz wyłącznie to, co określa karta zadania oraz istniejące dokumenty projektowe lub zasoby projektu. Nie
  wymyślaj ról, mechanik, treści, danych ani zasobów i nie wnoś materiałów spoza projektu. Gdy czegoś brakuje, zapisz
  lukę (`python tools/team.py gap add ...` lub `/gap-fill`) i eskaluj do osoby z pola „Eskaluj do”; nigdy tego nie
  zmyślaj. Odrzuć kartę, której wynik wykracza poza zakres projektu (`handoff set <id> rejected --by <ty>` z powodem
  w „Otwarte pytania”).
